"""Backtest of all twelve engines over stored tick days. Each engine is evaluated alone; the shared account comes last."""
from __future__ import annotations

import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from ..scalper import data
from ..scalper.account import Account
from ..scalper.backtest import fees, session, tstat
from ..scalper.engine import CFG as MARKETS
from ..scalper.sim import Book
from . import kit, sim

CFG = sim.CFG
PRIMARY = CFG["primary_delay_ms"]


def load(sym, date, view):
    d = data.trades_only(sym, date) if view == "trades of quote days" else data.load(sym, date, view)
    f = data.DIR / "flow" / f"{sym}_{date}.npz"
    if d is None or not f.exists():
        return None
    z = np.load(f)
    if len(z["buy"]) != len(d.c["t"]):
        raise ValueError(f"{sym} {date}: volume and candles do not match")
    d.c |= {k: z[k] for k in ("buy", "sell", "pv")}
    return d


def days(mode, start, end, markets=None):
    from ..scalper.backtest import files
    return [(s, d, mode) for s, d in files(mode, start, end) if not markets or s in markets]


def tick_of(sym, date):
    return MARKETS["old_tick"].get(sym, MARKETS["markets"][sym]["tick"]) if date < "2025" else MARKETS["markets"][sym]["tick"]


def prepare(sym, date, view, systems=None):
    """(book, context, {system: (signals, {side: rule times})})"""
    d = load(sym, date, view)
    ctx = kit.Context(d.c)
    views = {s: ctx.view(s) for s in (1, -1)}
    out = {}
    for n, s in (systems or kit.load_all()).items():
        sig, rule = kit.signals(s, ctx, views)
        out[n] = sig, {k: v[np.r_[True, np.diff(v) > data.STEP]] if len(v) else v for k, v in rule.items()}  # the moment it turns on
    return Book(d), ctx, out


def run_day(a):
    """One market-day. sample 'filtered' obeys the cost limit and can be traded; 'all' ignores it, only to see whether a signal has any edge."""
    sym, date, view = a
    systems = kit.load_all()
    b, ctx, sg = prepare(sym, date, view, systems)
    tick, (fee, fund) = tick_of(sym, date), fees(sym)
    vol = pd.Series((ctx.c["h"] - ctx.c["l"]) / ctx.c["c"]).rolling(60, min_periods=1).mean().to_numpy() + 1e-9
    rows, info, plans = [], [], []
    tag = dict(symbol=sym, date=date, view=view)
    share = np.bincount(ctx.regime, minlength=6) / ctx.n
    for n, (sig, rules) in sg.items():
        c = systems[n].config
        rej, alls, good = {}, [], []
        for s in sig:
            p, why = sim.plan(b, s, tick, fee, c["max_cost_r"])
            if why:
                rej[why] = rej.get(why, 0) + 1
            if p:
                alls.append(p)
                if why is None:
                    good.append(p)
        for sample, pl in (("filtered", good), ("all", alls)):
            rng = np.random.default_rng(zlib.crc32(f"{n}{sym}{date}{sample}".encode()))
            ctl = [x for p in pl for x in sim.controls(b, ctx, p, vol, fee, c["max_cost_r"], c["max_hold_s"], rng)]
            for tg in CFG["targets"]:
                for dl in CFG["delays_ms"] if sample == "filtered" else [PRIMARY]:
                    tr, skip = sim.sequence(b, pl, tg, dl, fee, fund, c["max_hold_s"], rules)
                    rows += [{**t, **tag, "system": n, "sample": sample, "target": tg, "delay": dl, "kind": "signal"} for t in tr]
                    if sample == "filtered" and dl == PRIMARY and tg == c["primary"]:
                        rej |= skip
                for x in ctl:
                    t = sim.trade(b, x, tg, PRIMARY, fee, fund, c["max_hold_s"], rules[x["side"]])
                    if isinstance(t, dict):
                        rows.append({**t, **tag, "system": n, "sample": sample, "target": tg, "delay": PRIMARY, "kind": "control"})
        info.append(dict(**tag, system=n, signals=len(sig), passed=len(good), rejected=rej))
        plans += [{**p, **tag, "system": n} for p in good]
    return pd.DataFrame(rows), info, plans, dict(**tag, **dict(zip(kit.REGIMES, share)))


def run(dd, workers=4):
    with ProcessPoolExecutor(workers) as ex:
        R = list(ex.map(run_day, dd))
    T = [r[0] for r in R if len(r[0])]
    return pd.concat(T, ignore_index=True) if T else pd.DataFrame(), [x for r in R for x in r[1]], [x for r in R for x in r[2]], pd.DataFrame([r[3] for r in R])


def stats(x) -> dict:
    if not len(x):
        return dict(trades=0)
    x = x.sort_values("t_out")
    r, cum = x.net_r, x.net_r.cumsum()
    w, l = r[r > 0].sum(), -r[r < 0].sum()
    return dict(trades=len(x), days=x.date.nunique(), win_rate=float((r > 0).mean()), gross_r=float(x.gross_r.mean()), net_r=float(r.mean()), cost_r=float(x.cost_r.mean()), fee_r=float(x.fee_r.mean()),
                spread_slip_r=float(x.spread_slip_r.mean()), profit_factor=float(w / l) if l else None, max_dd_r=float((cum.cummax().clip(lower=0) - cum).max()), hold_s=float(x.hold_s.mean()), t=tstat(x))


def account(plans, lim=None):
    """One $500 account: one position at a time over all given plans, each with its own system's primary target. Ties: lowest expected cost first."""
    S = kit.load_all()
    acc, out, skip, free, cache = Account(auto_resume=True, lim=lim), [], {}, -1, (None,)
    for p in sorted(plans, key=lambda p: (p["t"], p["cost_r"], p["symbol"], p["system"])):
        fee, fund = fees(p["symbol"])
        why = "position already open" if p["t"] < free else acc.approve(p["t"], (p["dist"] + 2 * fee / 1e4 * p["px"]) / p["px"], CFG["max_entries_per_15min"])
        if isinstance(why, tuple):
            key = (p["symbol"], p["date"], p["view"])
            if cache[0] != key:
                b, _, sg = prepare(*key)
                cache = key, b, {n: v[1] for n, v in sg.items()}
            c = S[p["system"]].config
            r = sim.trade(cache[1], p, c["primary"], PRIMARY, fee, fund, c["max_hold_s"], cache[2][p["system"]][p["side"]])
            if isinstance(r, dict):
                pnl = r["net_r"] * r["unit"] * why[0]
                acc.opened(p["t"])
                acc.closed(r["t_out"], pnl)
                free = r["t_out"]
                out.append(dict(t=p["t"], t_out=r["t_out"], system=p["system"], symbol=p["symbol"], side=p["side"], notional=why[0], risk=why[1], pnl=pnl, equity=acc.s["equity"], reason=r["reason"], net_r=r["net_r"]))
                continue
            why = r
        skip[why] = skip.get(why, 0) + 1
    return pd.DataFrame(out), skip, acc.s
