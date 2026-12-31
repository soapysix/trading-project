"""Paper accounts and the portfolio manager.

`Account` replays trades through one $500 account with the limits of config/paper.json. Each system gets its own; the shared account sees
all systems but still has a single set of limits, so ten systems can never add up to ten times the risk.

Stated simplifications: equity changes when a trade closes, with every open trade counted at its full planned loss in each limit check;
after two losses in a row, entries stop until the next UTC day (the real bot waits for a manual review); Vest's minimum order sizes are
unknown and not applied."""
from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass

import numpy as np
import pandas as pd

from ..config import ROOT, Config
from ..core import TF_MINUTES
from .evaluate import day_test, max_dd

EPS = 1e-9


@dataclass
class Limits:
    start: float
    risk: float
    max_risk: float
    max_open_risk: float
    max_positions: int
    daily_loss: float
    streak: int
    floor: float
    leverage: float
    max_corr: float = 0.7       # same-direction positions in markets more correlated than this count as one bet

    @classmethod
    def load(cls):
        r = Config.load(ROOT / "config" / "paper.json").risk_config
        return cls(r.account_start, r.risk_per_trade, r.max_risk_per_trade, r.max_open_risk, r.max_positions, r.max_daily_loss_money,
                   r.max_consecutive_losses, r.account_start - r.internal_max_loss, r.max_leverage)


def legs(market, side):
    """{market: +1/-1}. A pair is long one leg and short the other."""
    s, m = 1 if side == "long" else -1, market.split("|")
    return {m[0]: s} if len(m) == 1 else {m[0]: s, m[1]: -s}


class Correlations:
    """Correlation of daily returns over the 60 days before each month: only past data is used."""

    def __init__(self, closes: pd.DataFrame | None):
        self.r = closes.pct_change(fill_method=None) if closes is not None else None
        self.c = {}

    def get(self, a, b, t):
        if a == b:
            return 1.0
        if self.r is None or a not in self.r or b not in self.r:
            return 0.0
        k = (t.year, t.month)
        if k not in self.c:
            m = pd.Timestamp(year=t.year, month=t.month, day=1, tz="UTC")
            self.c[k] = self.r[(self.r.index < m) & (self.r.index >= m - pd.Timedelta(days=60))].corr(min_periods=20)
        x = self.c[k].at[a, b]
        return float(x) if np.isfinite(x) else 0.0


def replay(tr: pd.DataFrame, lim: Limits, corr: Correlations | None = None, risks: dict | None = None, paused: dict | None = None, halt=True) -> dict:
    """tr: candidate trades. paused: {system: time from which it may not open}. halt=False ignores the emergency floor (for comparison only)."""
    corr, risks, paused = corr or Correlations(None), risks or {}, paused or {}
    d = tr[tr.status == "closed"].copy()
    d["free_at"] = d.exit_time + pd.to_timedelta(d.tf.map(TF_MINUTES), unit="min")
    eq = peak = lim.start
    open_, taken, why, curve, taken_n = [], [], Counter(), [], Counter()
    day, day_start, streak, block_day, halted, dd = None, eq, 0, None, None, 0.0

    def settle(t):
        nonlocal eq, peak, dd, streak, block_day, day, day_start
        for o in sorted([o for o in open_ if o["free_at"] <= t], key=lambda o: o["free_at"]):
            open_.remove(o)
            if o["free_at"].date() != day:
                day, day_start = o["free_at"].date(), eq
            eq += o["money"] * o["net_r"]
            peak = max(peak, eq)
            dd = max(dd, peak - eq)
            streak = streak + 1 if o["net_r"] < 0 else 0
            if streak >= lim.streak:
                block_day, streak = o["free_at"].date(), 0
            curve.append((o["free_at"], eq))

    recs = d.sort_values(["entry_time", "system", "setup", "market", "tf"], kind="stable").to_dict("records")
    i = 0
    while i < len(recs):
        t, j = recs[i]["entry_time"], i
        while j < len(recs) and recs[j]["entry_time"] == t:
            j += 1
        group, i = recs[i:j], j
        settle(t)
        if t.date() != day:
            day, day_start = t.date(), eq
        if halt and halted is None and not open_ and eq - lim.floor < eq * lim.risk * 0.5:
            halted = t                       # no room left for even half a normal trade above the floor
        if halted is not None:
            why["account halted at the safety floor"] += len(group)
            continue
        for x in group:
            x["legs"] = legs(x["market"], x["side"])
        side_of = {}
        for x in group:
            for m, s in x["legs"].items():
                side_of.setdefault(m, set()).add(s)
        group.sort(key=lambda x: taken_n[x["system"]])      # neutral tie-break: the system that has traded least goes first
        for x in group:
            f = min(risks.get(x["system"], lim.risk), lim.max_risk)
            used = sum(o["money"] for o in open_)
            room = eq * lim.leverage - sum(o["money"] / o["unit"] for o in open_)
            money = min(eq * f, max(room, 0) * x["unit"])
            sg = [(m, s, o) for o in open_ for m, s in o["legs"].items()]
            if x["system"] in paused and t >= paused[x["system"]]:
                r = "system paused by the manager"
            elif any(len(side_of[m]) > 1 for m in x["legs"]):
                r = "conflict: systems disagree on this market"
            elif any(m in x["legs"] and s != x["legs"][m] for m, s, _ in sg):
                r = "conflict with an open position"
            elif any(m in x["legs"] for m, _, _ in sg):
                r = "duplicate of an open position"
            elif len(open_) >= lim.max_positions:
                r = "position limit"
            elif block_day == t.date():
                r = "paused after losses in a row"
            elif money < eq * f * 0.25:
                r = "no exposure left under the leverage cap"
            elif used + money > eq * lim.max_open_risk + EPS:
                r = "combined open risk limit"
            elif day_start - eq + used + money > lim.daily_loss + EPS:
                r = "daily loss limit"
            elif halt and eq - used - money < lim.floor - EPS:
                r = "safety floor"
            elif any(s * s2 * corr.get(m, m2, t) > lim.max_corr for m, s in x["legs"].items() for m2, s2, _ in sg):
                r = "correlated with an open position"
            else:
                x.update(money=money, equity_before=eq)
                open_.append(x)
                taken.append(x)
                taken_n[x["system"]] += 1
                continue
            why[r] += 1
    settle(pd.Timestamp.max.tz_localize("UTC"))
    k = pd.DataFrame([{a: x[a] for a in ("system", "setup", "market", "tf", "side", "entry_time", "exit_time", "net_r", "gross_r", "money", "unit", "equity_before")} for x in taken])
    return dict(taken=k, curve=pd.DataFrame(curve, columns=["time", "equity"]), end=eq, pnl=eq - lim.start, max_drawdown=dd, halted=halted, rejected=dict(why.most_common()),
                candidates=len(recs), max_open_risk=_peak_open(taken))


def _peak_open(taken):
    ev = sorted([(x["entry_time"], 1, x) for x in taken] + [(x["free_at"], 0, x) for x in taken], key=lambda e: (e[0], e[1]))
    cur = best = 0.0
    for _, k, x in ev:
        cur += x["money"] / x["equity_before"] * (1 if k else -1)
        best = max(best, cur)
    return best


def survival(tr, lim, corr=None, window=30) -> dict:
    """Start a fresh account at each month start: how often is it halted within `window` days, and where does it end?"""
    if tr.empty:
        return {}
    ends, halted = [], 0
    last = tr.entry_time.max()
    for m in pd.date_range(tr.entry_time.min().floor("D") + pd.offsets.MonthBegin(1), last - pd.Timedelta(days=window), freq="MS"):
        r = replay(tr[(tr.entry_time >= m) & (tr.exit_time < m + pd.Timedelta(days=window))], lim, corr)
        ends.append(r["pnl"])
        halted += r["halted"] is not None
    return dict(starts=len(ends), halted=halted, median_pnl=float(np.median(ends)) if ends else np.nan, positive=int(sum(e > 0 for e in ends)))


# --------------------------------------------------------------- cross-system analysis
def daily(tr):
    c = tr[tr.status == "closed"]
    return c.pivot_table(index=c.exit_time.dt.floor("D"), columns="system", values="net_r", aggfunc="sum").fillna(0.0)


def duplicates(tr, names) -> pd.DataFrame:
    """Share of row system's signals for which the column system signalled the same market and side within the same clock hour."""
    keys = {n: set(zip(g.market, g.side, g.signal_time.dt.floor("h"))) for n, g in tr.groupby("system")}
    return pd.DataFrame({b: {a: len(keys[a] & keys[b]) / len(keys[a]) if keys.get(a) else np.nan for a in names} if keys.get(b) else {a: np.nan for a in names} for b in names}).loc[names, names]


def conflicts(tr) -> pd.DataFrame:
    """Hours in which systems signalled opposite sides of one market."""
    s = tr.assign(hour=tr.signal_time.dt.floor("h"))
    a = s[s.side == "long"].groupby(["market", "hour"]).system.agg(lambda x: ",".join(sorted(set(x))))
    b = s[s.side == "short"].groupby(["market", "hour"]).system.agg(lambda x: ",".join(sorted(set(x))))
    return pd.concat([a.rename("long"), b.rename("short")], axis=1, join="inner").reset_index()


class Manager:
    """Watches the systems. It can pause a system's access to the shared account; it cannot change a rule. Paused systems keep their own
    paper record, and only a person lifts a pause (delete the entry in var/platform/manager.json)."""

    MIN_TRADES, QUALITY_T = 100, -2.0

    def __init__(self, lim: Limits):
        self.lim = lim

    def pause_points(self, tr, only_after=None) -> dict:
        """{system: (time, reason)}: the first time each predefined limit is crossed, using only trades closed by then."""
        out = {}
        for n, g in tr[tr.status == "closed"].groupby("system"):
            g = g.sort_values("exit_time")
            for k in range(self.MIN_TRADES, len(g) + 1, 25):
                t = day_test(g.iloc[:k])["t"]
                if t <= self.QUALITY_T:
                    out[n] = (g.exit_time.iloc[k - 1] + pd.Timedelta(hours=4), f"quality: net result significantly negative after {k} trades (t {t:.1f})")
                    break
            a = replay(g, self.lim)
            if a["halted"] is not None and (n not in out or a["halted"] < out[n][0]):
                out[n] = (a["halted"], "risk: its own paper account reached the safety floor")
        return out

    def regimes(self, tr) -> pd.DataFrame:
        """A regime is called suitable only if net expectancy is positive with t >= 3 (40 system-regime combinations are looked at)."""
        from .evaluate import breakdown
        x = breakdown(tr, "regime")
        x["suitable"] = np.where(x.trades < 100, "too few trades", np.where((x.net_expectancy > 0) & (x.t >= 3), "suitable", np.where((x.net_expectancy < 0) & (x.t <= -3), "unsuitable", "no evidence")))
        return x

    def status(self, tr, names, coverage, now, manual=None) -> pd.DataFrame:
        pp, ran = self.pause_points(tr), {c[0] for c in coverage if c[3] != "no trade-level data"}
        rows = []
        for n in names:
            g = tr[tr.system == n]
            st, why = ("ACTIVE", "") if n in ran else ("NO DATA", "no suitable data in this run")
            if n in pp:
                st, why = "PAUSED", pp[n][1]
            if (manual or {}).get(n):
                st, why = "PAUSED", "manual: " + str(manual[n])
            rows.append(dict(system=n, status=st, reason=why, trades=int((g.status == "closed").sum()), open=int((g.status == "open").sum()),
                             last_signal=g.signal_time.max() if len(g) else None))
        return pd.DataFrame(rows)
