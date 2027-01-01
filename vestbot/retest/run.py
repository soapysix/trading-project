"""Backtest, matched random entries, daily paper update, frozen decision rule."""
from __future__ import annotations

import hashlib
import json
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

from ..config import ROOT, ConfigError
from ..platform import evaluate as ev
from ..platform import portfolio as pf
from ..platform.base import Frame, frame_of, params_for, signals, simulate
from ..platform.runner import CUTOFF, Markets
from ..storage import now_utc
from .strategy import SYSTEM, breakouts

MARKET = SYSTEM.config["filters"]["markets"][0]
FILE = ROOT / "config" / "retest_freeze.json"
NAMES = ["vestbot/retest/config.json", "vestbot/retest/strategy.py", "vestbot/retest/run.py", "docs/RETEST_TEST_PLAN.md", "vestbot/platform/base.py", "vestbot/platform/runner.py",
         "vestbot/platform/evaluate.py", "vestbot/platform/portfolio.py", "vestbot/core.py", "vestbot/data.py", "vestbot/backtest.py", "config/fees.json"]
CONFIRM_FROM = pd.Timestamp("2027-01-02", tz="UTC")                # first full day after the freeze
LOOK, ALPHA, MIN_TRADES, FUTILITY = pd.Timestamp("2028-12-01", tz="UTC"), 0.05, 50, -2.0
CONTROLS = 5


# ---------------------------------------------------------------- freeze
def fingerprint():
    return {n: hashlib.sha256((ROOT / n).read_bytes()).hexdigest() for n in NAMES}


def write_freeze():
    if FILE.exists():
        raise ConfigError("the retest system is already frozen: a changed rule needs a new version and newer data")
    FILE.write_text(json.dumps({"system": "RETEST_GOLD", "version": 1, "frozen_at": str(now_utc()), "files": fingerprint()}, indent=1) + "\n")


def changed():
    if not FILE.exists():
        return None
    a, b = json.loads(FILE.read_text())["files"], fingerprint()
    return sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))


def require_frozen():
    c = changed()
    if c is None:
        raise ConfigError("the retest test plan is not frozen: candles after 2026-11-30 may not be used yet")
    if c:
        raise ConfigError(f"frozen retest files changed: {c}")


# ---------------------------------------------------------------- trades
def random_entries(fr, sigs, rng):
    """Same side and same stop distance in ATR, 12 to 288 candles later. Later only, so none can profit from the move behind the signal."""
    out, used = [], set()
    for bar, d, stop, _, _ in sigs:
        b = fr.b[d]
        k = (b.c[bar] - stop) / b.atr[bar]
        i = bar + int(rng.integers(12, 289))
        if i < fr.n - 1 and (i, d) not in used:
            used.add((i, d))
            out.append((i, d, float(b.c[i] - k * b.atr[i]), None, "random"))
    return sorted(out, key=lambda x: (x[0], x[1].value))


def trades(mode):
    """(trades, random entries, funnel). Development stops at 2026-11-30; prospective keeps signals from 2026-12-01 on."""
    if mode == "prospective":
        require_frozen()
    m = Markets(mode)
    rows, ctl, fun = [], [], []
    keep = lambda R: R if mode == "development" else [r for r in R if r["signal_time"] >= CUTOFF]
    for tf in SYSTEM.config["timeframes"]:
        fr = Frame(MARKET, tf, m.get(MARKET, tf))
        since = 0 if mode == "development" else int(fr.df.index.searchsorted(CUTOFF))
        for v, e in SYSTEM.entries.items():
            s = signals(SYSTEM, e, fr)
            t = keep(simulate(SYSTEM, e, fr, m.costs[MARKET], s))
            rows += t
            fun.append(dict(version=v, tf=tf, candles=fr.n - since, breakouts=sum(i >= since for b in fr.b.values() for i, _ in breakouts(b, params_for(SYSTEM, e))),
                            signals=sum(x[0] >= since for x in s), trades=len(t)))
            for k in range(CONTROLS):
                rng = np.random.default_rng(zlib.crc32(f"{v}{tf}{k}".encode()))
                ctl += keep(simulate(SYSTEM, e, fr, m.costs[MARKET], random_entries(fr, s, rng)))
    return frame_of(rows), frame_of(ctl), pd.DataFrame(fun)


def table(tr, ctl) -> pd.DataFrame:
    rows = []
    for v in SYSTEM.entries:
        for tf in ["all"] + SYSTEM.config["timeframes"]:
            for kind, x in (("signal", tr), ("random", ctl)):
                y = x[(x.setup == v) & ((x.tf == tf) | (tf == "all"))]
                rows.append(dict(version=v, tf=tf, entry=kind, **ev.stats(y)))
    return pd.DataFrame(rows)


def account(tr, version):
    """A $500 account with the owner's limits. Equity changes at the exit."""
    return pf.replay(tr[tr.setup == version], pf.Limits.load())


def judge(tr, ctl, now) -> pd.DataFrame:
    """One test per version (its timeframes pooled), one look, Holm over the two. Before the look: WAIT or STOPPED only."""
    end = min(now.floor("D"), LOOK)
    c = lambda x: x[(x.status == "closed") & (x.entry_time >= CONFIRM_FROM) & (x.exit_time < end)]
    rows = []
    for v in SYSTEM.entries:
        a, r = c(tr[tr.setup == v]), c(ctl[ctl.setup == v])
        days = pd.date_range(CONFIRM_FROM, end - pd.Timedelta(days=1), freq="D")
        rows.append(dict(version=v, trades=len(a), net_r=a.net_r.mean() if len(a) else np.nan, random_net_r=r.net_r.mean() if len(r) else np.nan, **(ev.day_test(a, days) if len(days) else dict(t=np.nan, p=1.0, days=0))))
    cor = ev.holm({r["version"]: r["p"] if r["trades"] >= MIN_TRADES else 1.0 for r in rows}, ALPHA)
    for r in rows:
        enough = r["trades"] >= MIN_TRADES
        if enough and r["t"] <= FUTILITY:
            r["verdict"] = "STOPPED: futility"
        elif end < LOOK:
            r["verdict"] = "WAIT: no decision yet"
        elif not enough:
            r["verdict"] = "INSUFFICIENT DATA"
        else:
            r["verdict"] = "CONFIRMED" if cor[r["version"]]["passed"] and r["net_r"] > r["random_net_r"] else "NOT CONFIRMED"
    return pd.DataFrame(rows)


KEY = ["setup", "market", "tf", "side", "signal_time"]


def ledger(tr, f: Path) -> list[str]:
    """Append-only record. A recorded trade that no longer reproduces is reported, never overwritten."""
    new = tr[tr.status == "closed"].assign(recorded_at=str(now_utc().floor("s")))
    f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists():
        new.to_csv(f, index=False)
        return []
    old = pd.read_csv(f, parse_dates=["signal_time", "entry_time", "exit_time"])
    a, b = old.set_index(KEY).net_r, new.set_index(KEY).net_r
    both = a.index.intersection(b.index)
    gone, diff = len(a.index.difference(b.index)), int(((a.loc[both] - b.loc[both]).abs() > 1e-9).sum())
    add = new[~pd.MultiIndex.from_frame(new[KEY]).isin(a.index)]
    if len(add):
        add.to_csv(f, mode="a", header=False, index=False)
    return [f"{gone} recorded trades no longer appear and {diff} changed"] if gone or diff else []
