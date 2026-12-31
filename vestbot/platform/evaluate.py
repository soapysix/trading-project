"""Performance statistics and the pre-registered hypothesis test. Results are in R (1R = planned loss including costs)."""
from __future__ import annotations

import json
import math

import numpy as np
import pandas as pd

from ..config import ROOT
from ..core import TF_MINUTES


def t_sf(t: float, df: int) -> float:
    """One-sided p-value of Student's t by numerical integration."""
    if not np.isfinite(t) or df < 1:
        return 1.0
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    x = np.linspace(0, abs(t), 20001)
    y = c * (1 + x * x / df) ** (-(df + 1) / 2)
    tail = max(0.5 - float(((y[1:] + y[:-1]) / 2 * np.diff(x)).sum()), 0.0)
    return tail if t > 0 else 1 - tail


def day_test(tr: pd.DataFrame, days: pd.DatetimeIndex | None = None) -> dict:
    """Is the sum of net R per calendar day of entry above zero? Trades of one day are one observation, and a Newey-West correction with
    five lags covers positions that span days."""
    if tr.empty:
        return dict(t=np.nan, p=1.0, days=0, se_per_trade=np.nan)
    s = tr.groupby(tr.entry_time.dt.floor("D")).net_r.sum()
    days = days if days is not None else pd.date_range(s.index[0], s.index[-1], freq="D")
    x = s.reindex(days, fill_value=0.0).to_numpy()
    n = len(x)
    if n < 5:
        return dict(t=np.nan, p=1.0, days=n, se_per_trade=np.nan)
    e = x - x.mean()
    v = e @ e / n + sum(2 * (1 - k / 6) * (e[k:] @ e[:-k]) / n for k in range(1, 6))
    se = math.sqrt(max(v, e @ e / n * 0.5) / (n - 1))
    t = x.mean() / se if se > 0 else np.nan
    return dict(t=t, p=t_sf(t, n - 1), days=n, se_per_trade=se * n / len(tr))


def max_dd(r) -> float:
    c = np.r_[0.0, np.cumsum(r)]
    return float((np.maximum.accumulate(c) - c).max())


def stats(tr: pd.DataFrame, span_days: float | None = None) -> dict:
    """All closed trades, each counted as 1R. This is the quality of the signals, not what a $500 account can take."""
    tr = tr[tr.status == "closed"]
    n = len(tr)
    if not n:
        return dict(trades=0)
    r = tr.sort_values("exit_time").net_r.to_numpy()
    win, loss = r[r > 0].sum(), -r[r <= 0].sum()
    gw, gl = tr.gross_r[tr.gross_r > 0].sum(), -tr.gross_r[tr.gross_r <= 0].sum()
    span = span_days or max((tr.exit_time.max() - tr.entry_time.min()).total_seconds() / 86400, 1)
    d = tr.groupby(tr.exit_time.dt.floor("D")).net_r.sum()
    d = d.reindex(pd.date_range(tr.entry_time.min().floor("D"), d.index[-1], freq="D"), fill_value=0.0)
    dn = math.sqrt((np.minimum(d, 0) ** 2).mean())
    dd = max_dd(r)
    hours = tr.bars * tr.tf.map(TF_MINUTES) / 60
    ok = len(d) >= 20
    return dict(trades=n, gross_expectancy=float(tr.gross_r.mean()), net_expectancy=float(r.mean()), cost_per_trade=float(tr.gross_r.mean() - r.mean()),
                win_rate=float((r > 0).mean()), profit_factor=float(win / loss) if loss else np.nan, gross_profit_factor=float(gw / gl) if gl else np.nan,
                total_r=float(r.sum()), max_drawdown_r=dd, recovery_factor=float(r.sum() / dd) if dd else np.nan,
                sharpe=float(d.mean() / d.std() * math.sqrt(365)) if ok and d.std() > 0 else np.nan,
                sortino=float(d.mean() / dn * math.sqrt(365)) if ok and dn > 0 else np.nan,
                trades_per_day=n / span, holding_hours=float(hours.mean()), t=day_test(tr)["t"])


def breakdown(tr: pd.DataFrame, by: str) -> pd.DataFrame:
    tr = tr[tr.status == "closed"]
    g = tr.groupby(["system", by])
    out = g.agg(trades=("net_r", "size"), gross_expectancy=("gross_r", "mean"), net_expectancy=("net_r", "mean"), win_rate=("net_r", lambda x: (x > 0).mean())).reset_index()
    out["t"] = [day_test(x)["t"] for _, x in g]
    return out.rename(columns={by: "value"}).assign(by=by)


def hypotheses() -> dict:
    return json.loads((ROOT / "config" / "hypotheses.json").read_text())


def holm(p: dict, alpha: float) -> dict:
    """Holm's step-down correction. Valid for any dependence between the systems."""
    out, m, ok = {}, len(p), True
    for i, k in enumerate(sorted(p, key=p.get)):
        ok = ok and p[k] <= alpha / (m - i)
        out[k] = dict(needed=alpha / (m - i), passed=ok)
    return out


def judge(tr: pd.DataFrame, now: pd.Timestamp) -> pd.DataFrame:
    """The frozen decision rule. Two looks with their own share of the 5% error rate; between them the only possible outcomes are WAIT and
    STOPPED (futility), which can never create a false discovery."""
    h = hypotheses()
    start = pd.Timestamp(h["unseen_from"], tz="UTC")
    ends = [(pd.Timestamp(x["date"], tz="UTC"), x["alpha"]) for x in h["looks"]]
    now = min(now.floor("D"), ends[-1][0])
    tr = tr[(tr.status == "closed") & (tr.entry_time >= start)]

    def table(end):
        days = pd.date_range(start, end - pd.Timedelta(days=1), freq="D")
        out = {}
        for x in h["hypotheses"]:
            t = tr[(tr.system == x["system"]) & (tr.exit_time < end)]
            out[x["id"]] = dict(id=x["id"], system=x["system"], trades=len(t), gross_expectancy=t.gross_r.mean() if len(t) else np.nan,
                                net_expectancy=t.net_r.mean() if len(t) else np.nan, **day_test(t, days))
        return out
    rows, confirmed = table(now), set()
    for end, alpha in ends:
        if now >= end:
            at = table(end)
            cor = holm({k: v["p"] if v["trades"] >= h["min_trades"] else 1.0 for k, v in at.items()}, alpha)
            confirmed |= {k for k, c in cor.items() if c["passed"]}
    for k, v in rows.items():
        enough = v["trades"] >= h["min_trades"]
        if k in confirmed:
            v["verdict"] = "CONFIRMED"
        elif enough and v["t"] <= h["futility_t"]:
            v["verdict"] = "STOPPED: futility"
        elif now < ends[-1][0]:
            v["verdict"] = "WAIT: no decision yet"
        else:
            v["verdict"] = "NOT CONFIRMED" if enough else "INSUFFICIENT DATA"
    return pd.DataFrame(rows.values())
