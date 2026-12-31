"""End-of-day paper trading: download the finished days, replay the frozen rules, extend each system's own ledger.

Binance publishes its archive once a day, so this paper trading runs one day behind. It is honest forward testing, not real-time operation."""
from __future__ import annotations

import io
import subprocess
import zipfile
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from .. import corporate
from ..importer import BINANCE_COLS, import_frame
from ..sources import BUCKET
from ..storage import now_utc
from . import flow
from .base import SYSTEMS, load_all
from .freeze import require_frozen
from .runner import CUTOFF, DATA, Markets, run

KEY = ["setup", "market", "tf", "side", "signal_time"]


def _day(sym, day, cache):
    f = cache / f"{sym}-5m-{day}.zip"
    if not f.exists():
        tmp = f.with_suffix(".part")
        r = subprocess.run(["curl", "-sf", "-m", "60", "--retry", "3", "-o", str(tmp), f"{BUCKET}/data/futures/um/daily/klines/{sym}/5m/{f.name}"])
        if r.returncode:
            tmp.unlink(missing_ok=True)
            return None
        tmp.rename(f)
    with zipfile.ZipFile(f) as z:
        raw = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), header=None, dtype=str)
    raw = raw if raw.iloc[0, 0].isdigit() else raw.iloc[1:]
    raw.columns = BINANCE_COLS
    return raw


def prepare(data=DATA):
    """Registered splits before the freeze are applied to the stored history (safe to repeat)."""
    for s in corporate.splits():
        f = data / f"{s['data_symbol']}_5m.csv"
        if pd.Timestamp(s["time"]) < CUTOFF and f.exists():
            corporate.adjust_file(f, s["data_symbol"])


def fetch(now=None, data=DATA, log=print) -> dict:
    """Downloads unseen candles and trades. Refused unless the rules are frozen."""
    require_frozen()
    last = (now or now_utc()).floor("D") - pd.Timedelta(days=1)
    days = [f"{d:%Y-%m-%d}" for d in pd.date_range(CUTOFF, last, freq="D")]
    out = data / "prospective"
    cache = out / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    missing, names = {}, Markets("development", data).names
    prepare(data)
    with ThreadPoolExecutor(16) as ex:
        got = {m: list(ex.map(lambda d, m=m: _day(m.replace("BINANCE-", ""), d, cache), days)) for m in names}
    for m, xs in got.items():
        miss = [d for d, x in zip(days, xs) if x is None]
        if miss:
            missing[m] = miss
        xs = [x for x in xs if x is not None]
        if xs:
            df, rep = import_frame(pd.concat(xs, ignore_index=True), "5m", source="binance-um-daily", symbol=m)
            if not rep.ok:
                missing[m] = [f"rejected: {rep.errors}"]
                continue
            df = corporate.adjust_new(df, m, CUTOFF)
            odd = corporate.suspected(df)
            if odd:
                log(f"WARNING {m}: possible split, check config/corporate_actions.json: {odd}")
                missing.setdefault("possible split", []).append(f"{m} {odd}")
            df.index.name = "time"
            df.to_csv(out / f"{m}_5m.csv", date_format="%Y-%m-%dT%H:%M:%SZ")
    fm = [m.replace("BINANCE-", "") for m in load_all()["order_flow"].config["filters"]["markets"]]
    with ThreadPoolExecutor(3) as ex:
        jobs = [(s, d) for s in fm for d in days]
        for (s, d), r in zip(jobs, ex.map(lambda a: flow.build(*a, out / "flow"), jobs)):
            if r is None:
                missing.setdefault("flow:" + s, []).append(d)
    log(f"candles {days[0]} to {days[-1]} for {len(names)} markets; gaps: {missing or 'none'}")
    return dict(first=days[0], last=days[-1], missing=missing)


def ledger(tr: pd.DataFrame, home) -> list[str]:
    """Append-only record per system. A closed trade that no longer reproduces exactly is reported, never overwritten."""
    problems, stamp = [], str(now_utc().floor("s"))
    for n in SYSTEMS:
        f = home / n / "trades.csv"
        f.parent.mkdir(parents=True, exist_ok=True)
        new = tr[(tr.system == n) & (tr.status == "closed")].assign(recorded_at=stamp)
        if f.exists():
            old = pd.read_csv(f, parse_dates=["signal_time", "entry_time", "exit_time"])
            a, b = old.set_index(KEY).net_r, new.set_index(KEY).net_r
            gone = a.index.difference(b.index)
            both = a.index.intersection(b.index)
            diff = int(((a.loc[both] - b.loc[both]).abs() > 1e-9).sum())
            if len(gone) or diff:
                problems.append(f"{n}: {len(gone)} recorded trades no longer appear and {diff} changed")
            add = new[~pd.MultiIndex.from_frame(new[KEY]).isin(a.index)]
            if len(add):
                add.to_csv(f, mode="a", header=False, index=False)
        else:
            new.to_csv(f, index=False)
    return problems


def update(home, fetch_new=True, log=print):
    info = fetch(log=log) if fetch_new else {}
    tr, errs, cov = run("prospective", log=log)
    return tr, errs, cov, ledger(tr, home), info
