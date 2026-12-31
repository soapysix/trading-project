"""Tables, comparison report and dashboards from the trades of both periods. Writes files only; decides nothing."""
from __future__ import annotations

import json
from multiprocessing import get_context

import numpy as np
import pandas as pd

from ..config import ROOT
from . import evaluate as ev, portfolio as pf
from .base import SYSTEMS, load_all
from .runner import CUTOFF, Markets

BY = ["market", "tf", "session", "regime"]
PERIODS = {"development": "Development (retired data to 2026-11-30, not evidence)", "prospective": "Prospective (from 2026-12-01, rules frozen first)"}
_G: dict = {}


def closes(mode) -> pd.DataFrame:
    m = Markets(mode)
    return pd.DataFrame({s: m.base(s).close.resample("1D").last().dropna() for s in m.names})


def stopped(r, lim):
    """Halted, or stuck: too little room above the floor for one more full-risk trade. Returns the time or None."""
    if r["halted"] is not None:
        return r["halted"]
    return r["curve"].time.iloc[-1] if len(r["curve"]) and r["end"] - lim.floor < r["end"] * lim.risk and "safety floor" in r["rejected"] else None


def survival(x, lim, cor, window=30):
    if x.empty:
        return {}
    ends, stop, w = [], 0, pd.Timedelta(days=window)
    for m in pd.date_range(x.entry_time.min().floor("D") + pd.offsets.MonthBegin(1), x.entry_time.max() - w, freq="MS"):
        r = pf.replay(x[(x.entry_time >= m) & (x.exit_time < m + w)], lim, cor)
        ends.append(r["pnl"])
        stop += stopped(r, lim) is not None
    return dict(starts=len(ends), stopped=stop, median_pnl=float(np.median(ends)) if ends else np.nan, positive=int(sum(e > 0 for e in ends)))


def _acct(a):
    period, who, kind = a
    tr, lim, cor = _G[period]
    x = tr if who == "SHARED" else tr[tr.system == who]
    if kind == "survival":
        return a, survival(x, lim, cor)
    l2 = pf.Limits(**{**vars(lim), "max_positions": 2}) if kind == "two" else lim
    paused = {k: v[0] for k, v in _G["pauses"].items()} if kind == "managed" else None
    r = pf.replay(x, l2, cor, paused=paused, halt=kind != "nofloor")
    r["halted"] = stopped(r, l2) if kind != "nofloor" else None
    return a, r


def accounts(dev, pro, manual=None):
    lim = pf.Limits.load()
    pauses = pf.Manager(lim).pause_points(pro)
    for n, why in (manual or {}).items():
        t = pd.Timestamp(why.split(" ", 1)[0])
        if n not in pauses or t < pauses[n][0]:
            pauses[n] = (t, "manual: " + why)
    _G.update(development=(dev, lim, pf.Correlations(closes("development"))), prospective=(pro, lim, pf.Correlations(closes("prospective"))), pauses=pauses)
    jobs = [("prospective", n, "plain") for n in SYSTEMS] + [("prospective", "SHARED", k) for k in ("plain", "managed", "two", "nofloor")]
    jobs += [("development", n, "survival") for n in ["SHARED"] + SYSTEMS]
    with get_context("fork").Pool(4) as p:
        return dict(p.imap_unordered(_acct, jobs)), _G["pauses"]


def build(dev, pro, coverage, now, out, manual=None, fetch_info=None):
    out.mkdir(parents=True, exist_ok=True)
    T, sysms = {"development": dev, "prospective": pro}, load_all()
    ended = min(now.floor("D"), pd.Timestamp((fetch_info or {}).get("last", now), tz="UTC") + pd.Timedelta(days=1)) if fetch_info else now.floor("D")
    span = {"prospective": max((ended - CUTOFF).days, 1), "development": None}
    comp, sets, brk = [], [], []
    for p, tr in T.items():
        for n in SYSTEMS:
            x = tr[tr.system == n]
            comp.append(dict(period=p, system=n, **ev.stats(x, span[p])))
            for e in sysms[n].entries:
                s = ev.stats(x[x.setup == e], span[p])
                sets.append(dict(period=p, system=n, setup=e, **{k: s.get(k) for k in ("trades", "gross_expectancy", "net_expectancy", "win_rate", "profit_factor", "t")}))
        brk += [ev.breakdown(tr, b).assign(period=p) for b in BY]
    comp, sets, brk = pd.DataFrame(comp), pd.DataFrame(sets), pd.concat(brk)
    judged = ev.judge(pro, ended)
    acc, pauses = accounts(dev, pro, manual)
    man = pf.Manager(pf.Limits.load())
    status = man.status(pro, SYSTEMS, coverage, now, manual)
    ended_ = set(judged[judged.verdict.str.startswith("STOPPED")].system)
    hit = status.system.isin(ended_) & (status.status == "ACTIVE")
    status.loc[hit, ["status", "reason"]] = ["PAUSED", "its hypothesis was stopped for futility"]
    reg = pd.concat([man.regimes(t).assign(period=p) for p, t in T.items()])
    corr = {p: pf.daily(t).reindex(columns=SYSTEMS).corr() for p, t in T.items()}
    dup = {p: pf.duplicates(t, SYSTEMS) for p, t in T.items()}
    con = {p: pf.conflicts(t) for p, t in T.items()}
    pr = []
    for (p, who, kind), r in acc.items():
        if kind == "survival":
            pr.append(dict(period=p, account=who, kind="fresh account every month, 30 days", **r))
        else:
            k = r["taken"]
            pr.append(dict(period=p, account=who, kind=kind, trades=len(k), candidates=r["candidates"], pnl=r["pnl"], end=r["end"], max_drawdown=r["max_drawdown"], halted_at=r["halted"],
                           max_open_risk=r["max_open_risk"], worst_trade=(k.money * k.net_r).min() if len(k) else np.nan, rejected=json.dumps(r["rejected"])))
    port = pd.DataFrame(pr)
    for name, f in dict(systems=comp, setups=sets, breakdown=brk, hypotheses=judged, accounts=port, regimes=reg, manager=status, coverage=pd.DataFrame(coverage, columns=["system", "market", "tf", "bars"])).items():
        f.to_csv(out / f"{name}.csv", index=False, float_format="%.5g")
    for p in T:
        corr[p].to_csv(out / f"correlation_{p}.csv", float_format="%.3f")
        dup[p].to_csv(out / f"duplicates_{p}.csv", float_format="%.3f")
    acc[("prospective", "SHARED", "managed")]["taken"].to_csv(out / "shared_account_trades.csv", index=False, float_format="%.6g")
    res = dict(comp=comp, sets=sets, brk=brk, judged=judged, port=port, status=status, reg=reg, corr=corr, dup=dup, con=con, acc=acc, pauses=pauses, ended=ended, worst={p: t.nsmallest(5, "net_r") for p, t in T.items()}, T=T)
    dashboards(res, sysms, out)
    return res


# ------------------------------------------------------------------ dashboards
def _curve(tr, step):
    c = tr[tr.status == "closed"]
    if c.empty:
        return []
    d = c.groupby(c.exit_time.dt.floor("D"))[["gross_r", "net_r"]].sum()
    d = d.reindex(pd.date_range(c.entry_time.min().floor("D"), d.index[-1]), fill_value=0).cumsum().iloc[::step]
    return [[f"{t:%Y-%m-%d}", round(g, 1), round(n, 1)] for t, (g, n) in zip(d.index, d.to_numpy())]


def _clean(x):
    if isinstance(x, dict):
        return {str(k): _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_clean(v) for v in x]
    if isinstance(x, (float, np.floating)):
        return round(float(x), 4) if np.isfinite(x) else None
    if isinstance(x, (np.integer,)):
        return int(x)
    return None if x is None or x is pd.NaT else x if isinstance(x, (str, int, bool)) else str(x)


def dashboards(r, sysms, out):
    recs = lambda d: d.to_dict("records")
    S = {}
    for n in SYSTEMS:
        a = r["acc"][("prospective", n, "plain")]
        S[n] = dict(title=sysms[n].title, tfs=sysms[n].config["timeframes"], idea=next(h["idea"] for h in ev.hypotheses()["hypotheses"] if h["system"] == n),
                    status=recs(r["status"][r["status"].system == n])[0], judged=recs(r["judged"][r["judged"].system == n])[0],
                    stats={p: recs(r["comp"][(r["comp"].period == p) & (r["comp"].system == n)])[0] for p in PERIODS},
                    curve={p: _curve(r["T"][p][r["T"][p].system == n], 7 if p == "development" else 1) for p in PERIODS},
                    setups=[{**x, "desc": sysms[n].entries[x["setup"]].desc} for x in recs(r["sets"][r["sets"].system == n])],
                    by={b: recs(r["brk"][(r["brk"].system == n) & (r["brk"].by == b)][["period", "value", "trades", "gross_expectancy", "net_expectancy", "t"]]) for b in BY},
                    account=dict(end=a["end"], pnl=a["pnl"], dd=a["max_drawdown"], halted=a["halted"], n=len(a["taken"]), curve=[[f"{t:%m-%d %H:%M}", round(e, 2)] for t, e in a["curve"].itertuples(index=False)]))
    m = r["acc"][("prospective", "SHARED", "managed")]
    shared = dict(end=m["end"], pnl=m["pnl"], dd=m["max_drawdown"], halted=m["halted"], n=len(m["taken"]), rejected=m["rejected"], candidates=m["candidates"],
                  curve=[[f"{t:%m-%d %H:%M}", round(e, 2)] for t, e in m["curve"].itertuples(index=False)])
    D = _clean(dict(order=SYSTEMS, systems=S, shared=shared, ended=f"{r['ended']:%Y-%m-%d}", looks=ev.hypotheses()["looks"],
                    corr={p: r["corr"][p].to_numpy().tolist() for p in PERIODS}, dup={p: r["dup"][p].to_numpy().tolist() for p in PERIODS}))
    tpl = (ROOT / "vestbot" / "platform" / "dashboard.html").read_text()
    d = out / "dashboards"
    d.mkdir(exist_ok=True)
    put = lambda D, only: tpl.replace("/*DATA*/null", json.dumps(D, separators=(",", ":")).replace("</", "<\\/")).replace("/*ONLY*/null", json.dumps(only))
    (d / "index.html").write_text(put(D, None))
    for n in SYSTEMS:
        (d / f"{n}.html").write_text(put({**D, "systems": {n: D["systems"][n]}, "order": [n]}, n).replace("<title>Ten trading systems</title>", f"<title>{sysms[n].title} system</title>"))
