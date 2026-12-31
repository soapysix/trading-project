"""Backtest over stored tick days: every exit version and delay, matched random controls, and the shared $500 account."""
from __future__ import annotations

import json
import math
import re
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from ..config import ROOT
from . import data, sim
from .account import Account
from .engine import CFG, signals

FEES = {x["symbol"]: x for x in json.loads((ROOT / "config" / "fees.json").read_text())["instruments"]}
PRIMARY = CFG["primary_delay_ms"]


def fees(sym):
    f = FEES[CFG["markets"][sym]["vest"]]
    return f["taker_bps"], f["funding_base_bps_per_8h"]


def session(t):
    h = t // 3_600_000 % 24
    return "Asia 00-07" if h < 7 else "London 07-13" if h < 13 else "New York 13-21" if h < 21 else "Late 21-24"


def files(mode, start, end, out=data.DIR):
    r = re.compile(r"(\w+)_(\d{4}-\d\d-\d\d)_" + mode + r"\.npz$")
    return sorted((m[1], m[2]) for f in out.glob("*.npz") if (m := r.match(f.name)) and start <= m[2] <= end)


def run_day(a):
    """One market-day. sample: 'filtered' uses the 0.15R cost limit; 'all' ignores it, to see whether the signal itself has any edge."""
    sym, date, mode, view = a
    d = data.load(sym, date, mode) if view != "trades of quote days" else data.trades_only(sym, date)
    b = sim.Book(d)
    tick = CFG["old_tick"].get(sym, CFG["markets"][sym]["tick"]) if date < "2025" else CFG["markets"][sym]["tick"]
    fee, fund = fees(sym)
    vol = pd.Series((d.c["h"] - d.c["l"]) / d.c["c"]).rolling(60, min_periods=1).mean().to_numpy()
    rej, good, alls = {}, [], []
    sig = signals(d.c)
    for s in sig:
        p, why = sim.plan_entry(b, s.time, s.side, s.swing, tick, fee)
        if why:
            rej[why] = rej.get(why, 0) + 1
        if p and why != "invalid stop distance":
            p |= dict(structure=s.structure, vol_high=s.vol_high, pullback=s.pullback)
            alls.append(p)
            if why is None:
                good.append(p)
    rows, tag = [], dict(symbol=sym, date=date, view=view)
    for sample, plans in (("filtered", good), ("all", alls)):
        rng = np.random.default_rng(zlib.crc32(f"{sym}{date}{sample}".encode()))
        ctl = [(c, k) for k, p in enumerate(plans) for c in sim.controls(b, p, tick, fee, d.c["t"], vol, rng)]
        for ex in CFG["exits"]:
            for dl in CFG["delays_ms"] if sample == "filtered" else [PRIMARY]:
                tr, skip = sim.sequence(b, plans, ex, dl, fee, fund)
                rows += [{**t, **tag, "sample": sample, "exit": ex, "delay": dl, "kind": "signal"} for t in tr]
                if dl == PRIMARY and ex == "1R" and sample == "filtered":
                    rej |= {k: v for k, v in skip.items()}
            for c, k in ctl:
                t = sim.trade(b, c, ex, PRIMARY, fee, fund)
                if isinstance(t, dict):
                    rows.append({**t, **tag, "sample": sample, "exit": ex, "delay": PRIMARY, "kind": "control"})
    return pd.DataFrame(rows), dict(**tag, signals=len(sig), passed=len(good), rejected=rej, candles=int(len(d.c["n"])), empty=float((d.c["n"] == 0).mean())), [{**p, **tag} for p in good]


def run(days, workers=4):
    with ProcessPoolExecutor(workers) as ex:
        R = list(ex.map(run_day, days))
    T = [r[0] for r in R if len(r[0])]
    return pd.concat(T, ignore_index=True) if T else pd.DataFrame(), [r[1] for r in R], [p for r in R for p in r[2]]


def stats(x: pd.DataFrame) -> dict:
    if not len(x):
        return dict(trades=0)
    r = x.sort_values("t_out").net_r
    cum = r.cumsum()
    w, l = r[r > 0].sum(), -r[r < 0].sum()
    day = r.groupby(x.date).sum()
    cost = x.spread_r + x.slip_r + x.fee_r + x.fund_r
    good = x.gross_r[x.gross_r > 0].sum()
    return dict(trades=len(x), days=len(day), win_rate=float((r > 0).mean()), hold_s=float(x.hold_s.mean()), gross_r=float(x.gross_r.mean()), net_r=float(r.mean()),
                profit_factor=float(w / l) if l else None, max_dd_r=float((cum.cummax().clip(lower=0) - cum).max()), spread_bps=float(x.spread_bps.mean()), slip_bps=float(x.slip_bps.mean()),
                spread_r=float(x.spread_r.mean()), slip_r=float(x.slip_r.mean()), fee_r=float(x.fee_r.mean()), fund_r=float(x.fund_r.mean()), cost_r=float(cost.mean()),
                cost_pct_of_gross_reward=float(cost.sum() / good) if good else None, t=tstat(x))


def tstat(x):
    """t of the mean net R with trades clustered by day."""
    g = x.groupby("date").net_r.agg(["sum", "count"])
    n, m = g["count"].sum(), len(g)
    if m < 3:
        return None
    mu = g["sum"].sum() / n
    se = math.sqrt(((g["sum"] - mu * g["count"]) ** 2).sum() * m / (m - 1)) / n
    return float(mu / se) if se else None


def account(plans, exit_name, delay=PRIMARY, lim=None):
    """One $500 account over all markets in time order: one position at a time, every limit applied."""
    acc, out, skip, free, book, key = Account(auto_resume=True, lim=lim), [], {}, -1, None, None
    for p in sorted(plans, key=lambda p: (p["t"], p["symbol"])):
        if p["t"] < free:
            why = "position already open"
        else:
            fee, fund = fees(p["symbol"])
            why = acc.approve(p["t"], (p["dist"] + 2 * fee / 1e4 * p["px"]) / p["px"], CFG["max_entries_per_15min"])
        if isinstance(why, tuple):
            if key != (p["symbol"], p["date"], p["view"]):
                key = (p["symbol"], p["date"], p["view"])
                book = sim.Book(data.load(p["symbol"], p["date"], p["view"]))
            r = sim.trade(book, p, exit_name, delay, fee, fund)
            if isinstance(r, dict):
                pnl = r["net_r"] * r["unit"] * why[0]                # notional fixed at the signal; the loss can differ from the plan
                acc.opened(p["t"])
                acc.closed(r["t_out"], pnl)
                free = r["t_out"]
                out.append(dict(t=p["t"], symbol=p["symbol"], notional=why[0], risk=why[1], pnl=pnl, equity=acc.s["equity"], reason=r["reason"], net_r=r["net_r"]))
                continue
            why = r
        skip[why] = skip.get(why, 0) + 1
    return pd.DataFrame(out), skip, acc.s
