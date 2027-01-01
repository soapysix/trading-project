"""Tables for `bot scalp backtest` and `bot scalp report`."""
from __future__ import annotations

import pandas as pd

from .backtest import PRIMARY, account, session, stats
from .engine import CFG

# gross_r assumes a stop fills exactly at its level. mid_r does not: it is the move between mid prices at the two real fills, so a random
# entry averages about zero. In trade mode both are flattered, because a spread below one tick is counted as one tick.
COLS = ["mid_r", "trades", "days", "win_rate", "hold_s", "gross_r", "net_r", "t", "profit_factor", "max_dd_r", "spread_bps", "slip_bps", "cost_r", "cost_pct_of_gross_reward"]


def pick(T, sample="filtered", kind="signal", delay=PRIMARY, exit=None):
    if not len(T):
        return T
    m = (T["sample"] == sample) & (T.kind == kind) & (T.delay == delay)
    return T[m & (T.exit == exit)] if exit else T[m]


def tables(T: pd.DataFrame) -> dict[str, pd.DataFrame]:
    out, E = {}, list(CFG["exits"])

    def row(x, **k):
        s = stats(x)
        if len(x):
            s["mid_r"] = float((x.net_r + x.fee_r + x.fund_r + x.spread_r).mean())
        return {**k, **{c: s[c] for c in COLS if c in s}}

    out["versions"] = pd.DataFrame([row(pick(T, exit=e, kind=k), entry=k, exit=e) for e in E for k in ("signal", "control")])
    out["delays"] = pd.DataFrame([row(pick(T, exit=e, delay=d), exit=e, delay_ms=d) for e in E for d in CFG["delays_ms"]])
    out["no_cost_filter"] = pd.DataFrame([row(pick(T, "all", k, exit=e), entry=k, exit=e) for e in E for k in ("signal", "control")])
    for name, sample in (("", "filtered"), ("_no_cost_filter", "all")):
        x = pick(T, sample).copy()
        if not len(x):
            continue
        x["session"] = [session(t) for t in x.t]
        x["volatility"] = x.vol_high.map({True: "high", False: "low"})
        x["spread"] = (x.spread_bps > x.groupby("symbol").spread_bps.transform("median")).map({True: "wide for its market", False: "normal"})
        x["direction"] = x.side.map({1: "long", -1: "short"})
        for by in ("symbol", "session", "volatility", "spread", "structure", "direction"):
            out[f"by_{by}{name}"] = pd.DataFrame([row(g, exit=e, **{by: k}) for (e, k), g in x.groupby(["exit", by], sort=False)])
    return out


def funnel(info):
    r = {}
    for i in info:
        a = r.setdefault(i["symbol"], dict(symbol=i["symbol"], days=0, signals=0, passed=0))
        a["days"] += 1
        a["signals"] += i["signals"]
        a["passed"] += i["passed"]
        for k, v in i["rejected"].items():
            a[k] = a.get(k, 0) + v
    return pd.DataFrame(r.values()).fillna(0)


def accounts(plans):
    rows = []
    for e in CFG["exits"]:
        tr, skip, s = account(plans, e)
        rows.append(dict(exit=e, trades=len(tr), end_equity=s["equity"], pnl=s["equity"] - 500, max_drawdown=s["max_dd"], stopped=s["stopped"],
                         mean_risk=float(tr.risk.mean()) if len(tr) else None, last_trade=str(pd.Timestamp(tr.t.iloc[-1], unit="ms"))[:16] if len(tr) else None, refused=sum(skip.values())))
    return pd.DataFrame(rows)


def paper(events) -> dict:
    """Live paper results and execution quality from recorded events."""
    by = {}
    for e in events:
        by.setdefault(e["kind"], []).append(e)
    sg, en, ex = by.get("signal", []), by.get("entry", []), by.get("exit", [])
    med = lambda L, k: float(pd.Series([x[k] for x in L]).median()) if L else None
    p95 = lambda L, k: float(pd.Series([x[k] for x in L]).quantile(.95)) if L else None
    q = [dict(measure=n, median=med(L, k), p95=p95(L, k), count=len(L)) for n, L, k in (
        ("signal to order, ms (measured)", sg, "signal_latency_ms"), ("of which data arrival, ms (measured)", sg, "feed_latency_ms"),
        ("order submission, ms (SIMULATED)", en, "submit_ms"), ("candle close to fill, ms", en, "fill_delay_ms"), ("entry slippage, bps", en, "slippage_bps"),
        ("stop confirmation, ms (SIMULATED)", [x for x in ex if x["reason"] == "stop"], "confirm_ms"), ("target confirmation, ms (SIMULATED)", [x for x in ex if x["reason"] == "target"], "confirm_ms"),
        ("exit slippage, bps", ex, "slippage_bps"))]
    n = [x["net_r"] for x in ex]
    w, l = sum(x for x in n if x > 0), -sum(x for x in n if x < 0)
    why = {}
    for x in sg:
        if x["reason"]:
            why[x["reason"]] = why.get(x["reason"], 0) + 1
    return dict(quality=q, signals=len(sg), entries=len(en), exits=len(ex), missed=len(by.get("missed", [])), duplicates=len(by.get("duplicate", [])), lost=len(by.get("lost", [])), refused=why,
                pnl=sum(x["pnl"] for x in ex), win_rate=sum(x > 0 for x in n) / len(n) if n else None, net_r=sum(n) / len(n) if n else None,
                gross_r=sum(x["gross_r"] for x in ex) / len(n) if n else None, profit_factor=w / l if l else None, hold_s=sum(x["t_out"] - x["t_in"] for x in ex) / 1000 / len(n) if n else None)
