"""System 10: statistical arbitrage. Always two legs, long one market and short another, on synchronized hourly closes.

The spread is log(A) - beta*log(B) with the hedge ratio frozen at entry. Signals use closed bars, both legs fill at the next open, and
exits are also decided on closed bars, so a loss can exceed the planned stop when both markets jump. Fees, spread, slippage and
funding are charged on both legs. Exit: spread back at its mean, stop 1.5 standard deviations beyond entry, or a time limit."""
import numpy as np
import pandas as pd

from ...backtest import session_of
from ...data import regimes
from ...platform.base import System

RULES = {
    "pairs_trading": "Distance method: equal-money log-price ratio more than 2 standard deviations from its 240-bar mean.",
    "cointegration": "Engle-Granger: hedge ratio from a 500-bar regression, residual ADF statistic below -3.34 (5% level), residual beyond 2 standard deviations.",
    "correlation_divergence": "Return correlation over 480 bars at least 0.6 but below 0.2 over the last 24 bars, with the pair apart by 1.5 standard deviations; trade the catch-up.",
    "zscore_spread": "Regression-hedged 240-bar spread turns back inside 2 standard deviations after being outside.",
    "relative_value": "Within a peer group: buy the member that lagged its peers most over 72 bars and sell the one that led most, once the gap exceeds 2 standard deviations.",
    "spread_reversion": "Mean-reverting (AR1) spread with a half-life of 4 to 72 bars, beyond 1.5 standard deviations; time limit of twice the half-life.",
}
SYSTEM = System("stat_arb", "Statistical Arbitrage", needs=("pairs",))
for _k, _d in RULES.items():
    SYSTEM.entries[_k] = type("Rule", (), dict(name=_k, desc=_d, sides=("long", "short"), params={}))()


def roll_beta(x, y, n):
    x, y = pd.Series(x), pd.Series(y)
    return (x.rolling(n).cov(y) / y.rolling(n).var()).to_numpy()


def adf_t(e):
    """Dickey-Fuller statistic with one lag and a constant."""
    d = np.diff(e)
    X = np.column_stack([np.ones(len(d) - 1), e[1:-1], d[:-1]])
    y = d[1:]
    G = np.linalg.pinv(X.T @ X)
    b = G @ X.T @ y
    r = y - X @ b
    s2 = r @ r / (len(y) - 3)
    return b[1] / np.sqrt(s2 * G[1, 1]) if s2 > 0 and G[1, 1] > 0 else 0.0


def spread_z(la, lb, i, n, beta):
    s = la[i - n + 1:i + 1] - beta * lb[i - n + 1:i + 1]
    m, sd = s.mean(), s.std()
    return (s[-1] - m) / sd if sd > 0 else 0.0, m, sd


def rule_signals(name, la, lb):
    """[(bar, side of the spread, beta, mean, sd, max_bars)]"""
    n, out = len(la), []
    sa, sb = pd.Series(la), pd.Series(lb)
    if name == "pairs_trading":
        s = sa - sb
        m, sd = s.rolling(240).mean().to_numpy(), s.rolling(240).std(ddof=0).to_numpy()
        z = (s.to_numpy() - m) / sd
        for i in range(241, n):
            if abs(z[i]) > 2 >= abs(z[i - 1]):
                out.append((i, -np.sign(z[i]), 1.0, m[i], sd[i], 120))
    elif name == "zscore_spread":
        be = roll_beta(la, lb, 240)
        for i in range(242, n):
            if not .2 <= be[i] <= 3:
                continue
            z1, _, _ = spread_z(la, lb, i - 1, 240, be[i])
            if abs(z1) > 2:
                z, m, sd = spread_z(la, lb, i, 240, be[i])
                if 1 < abs(z) <= 2 and z * z1 > 0:
                    out.append((i, -np.sign(z), be[i], m, sd, 120))
    elif name == "cointegration":
        be, ok = roll_beta(la, lb, 500), False
        for i in range(501, n):
            if not .2 <= be[i] <= 3:
                continue
            z, m, sd = spread_z(la, lb, i, 500, be[i])
            if abs(z) > 2 and not ok and adf_t(la[i - 499:i + 1] - be[i] * lb[i - 499:i + 1]) < -3.34:
                out.append((i, -np.sign(z), be[i], m, sd, 240))
            ok = abs(z) > 2
    elif name == "correlation_divergence":
        ra, rb = sa.diff(), sb.diff()
        long_, short = ra.rolling(480).corr(rb).to_numpy(), ra.rolling(24).corr(rb).to_numpy()
        gap = (sa - sb).diff(24)
        sd = gap.rolling(480).std(ddof=0).to_numpy()
        g, s, ps = gap.to_numpy(), la - lb, None
        for i in range(520, n):
            hit = long_[i] >= .6 and short[i] < .2 and abs(g[i]) > 1.5 * sd[i]
            if hit and not ps:
                out.append((i, -np.sign(g[i]), 1.0, s[i - 24], sd[i], 48))
            ps = hit
    elif name == "spread_reversion":
        be, ps = roll_beta(la, lb, 240), False
        for i in range(241, n):
            if not .2 <= be[i] <= 3:
                continue
            z, m, sd = spread_z(la, lb, i, 240, be[i])
            hit = abs(z) > 1.5
            if hit and not ps:
                s = la[i - 239:i + 1] - be[i] * lb[i - 239:i + 1]
                x = s[:-1] - s[:-1].mean()
                phi = (x @ (s[1:] - s[1:].mean())) / (x @ x)
                hl = np.log(2) / -np.log(phi) if 0 < phi < 1 else np.inf
                if 4 <= hl <= 72:
                    out.append((i, -np.sign(z), be[i], m, sd, int(2 * hl)))
            ps = hit
    return out


def trade(name, a, b, A, B, sigs, ca, cb, stop_sd, reg, max_cost_r):
    oa, ob = A.open.to_numpy(), B.open.to_numpy()
    la, lb, idx, n, out, free = np.log(A.close.to_numpy()), np.log(B.close.to_numpy()), A.index, len(A), [], -1
    for i, side, beta, mean, sd, limit in sigs:
        if i < free or i + 1 >= n or not sd > 0:
            continue
        s0 = la[i] - beta * lb[i]
        if side * (mean - s0) <= 0:
            continue
        wa, wb, k = 1 / (1 + beta), beta / (1 + beta), i + 1
        stop = s0 - side * stop_sd * sd
        spr = lambda c: c.spread_bps / 1e4
        rate = [2 * (wa * f(ca) + wb * f(cb)) for f in (lambda c: c.spread_bps / 2e4, lambda c: c.slippage_bps / 1e4, lambda c: c.commission_bps / 1e4)]
        unit = stop_sd * sd * wa + sum(rate)
        if sum(rate) > max_cost_r * unit:
            continue
        j, why, status = k, "open", "open"
        while j < n:
            s = la[j] - beta * lb[j]
            r = "target" if side * (s - mean) >= 0 else "stop" if side * (s - stop) <= 0 else "time" if j - k + 1 >= limit else None
            if r and j + 1 < n:
                why, status = r, "closed"
                break
            j += 1
        x = j + 1 if status == "closed" else n - 1
        pa, pb = (oa[x], ob[x]) if status == "closed" else (np.exp(la[-1]), np.exp(lb[-1]))
        g = side * (wa * (pa / oa[k] - 1) - wb * (pb / ob[k] - 1))
        hours = (idx[x] - idx[k]).total_seconds() / 3600 + 1
        fund = (wa * ca.funding_bps_per_8h + wb * cb.funding_bps_per_8h) / 1e4 * hours / 8
        out.append(dict(system="stat_arb", setup=name, market=f"{a}|{b}", tf="1h", side="long" if side > 0 else "short", signal_time=idx[i], entry_time=idx[k],
                        exit_time=idx[x], entry=oa[k] / ob[k], exit=pa / pb, stop=np.nan, unit=unit, gross_exposure=1.0, gross_r=g / unit, spread_r=rate[0] / unit,
                        slippage_r=rate[1] / unit, commission_r=rate[2] / unit, funding_r=fund / unit, net_r=(g - sum(rate) - fund) / unit, bars=x - k + 1,
                        exit_reason=why, note=f"beta {beta:.2f}", session=session_of(idx[k]), regime=str(reg[i]), status=status))
        free = x
    return out


def run_pairs(frames, config, costs, only=None):
    """frames: {market: 1h candles}. Pairs are fixed in config.json on economic grounds, never picked by past fit."""
    p, out, off = config["exit"], [], set(config.get("disabled_entries", []))
    mc = config["filters"]["max_cost_r"]
    regs, sync = {}, []

    def aligned(a, b):
        ix = frames[a].index.intersection(frames[b].index)
        return frames[a].loc[ix], frames[b].loc[ix]
    for a, b in config["pairs"]:
        if a not in frames or b not in frames:
            continue
        A, B = aligned(a, b)
        union = len(frames[a].loc[A.index[0]:].index.union(frames[b].loc[A.index[0]:].index)) if len(A) else 1
        sync.append(dict(pair=f"{a}|{b}", bars=len(A), synchronized=len(A) / union))
        if len(A) < config["filters"]["min_bars"] or len(A) / union < config["filters"]["min_synchronized"]:
            continue
        reg = regs.setdefault((a, b), regimes(A))
        la, lb = np.log(A.close.to_numpy()), np.log(B.close.to_numpy())
        for name in RULES:
            if name != "relative_value" and name not in off and (only is None or name in only):
                out += trade(name, a, b, A, B, rule_signals(name, la, lb), costs[a], costs[b], p["stop_sd"], reg, mc)
    if "relative_value" not in off and (only is None or "relative_value" in only):
        for g in config["groups"].values():
            out += relative_value([m for m in g if m in frames], frames, costs, p["stop_sd"], mc)
    return out, sync


def relative_value(group, frames, costs, stop_sd, mc):
    if len(group) < 3:
        return []
    ix = frames[group[0]].index
    for m in group[1:]:
        ix = ix.intersection(frames[m].index)
    if len(ix) < 600:
        return []
    F = {m: frames[m].loc[ix] for m in group}
    L = np.column_stack([np.log(F[m].close.to_numpy()) for m in group])
    mv = L[72:] - L[:-72]
    rel = np.full_like(L, np.nan)
    rel[72:] = mv - mv.mean(1, keepdims=True)
    sd = pd.DataFrame(rel).rolling(480).std(ddof=0).to_numpy()
    out, free, prev = [], {}, False
    for i in range(560, len(ix) - 1):
        lo, hi = int(rel[i].argmin()), int(rel[i].argmax())
        gsd = np.hypot(sd[i, lo], sd[i, hi])
        hit = rel[i, hi] - rel[i, lo] > 2 * gsd
        if hit and not prev and free.get((lo, hi), -1) <= i:
            a, b = group[lo], group[hi]
            mean = L[i - 72, lo] - L[i - 72, hi]
            t = trade("relative_value", a, b, F[a], F[b], [(i, 1.0, 1.0, mean, gsd, 72)], costs[a], costs[b], stop_sd, regimes_cached(F[a]), mc)
            if t:
                free[(lo, hi)] = ix.get_loc(t[0]["exit_time"])
            out += t
        prev = hit
    return out


_REG = {}


def regimes_cached(df):
    k = id(df)
    if k not in _REG or _REG[k][0] is not df:
        _REG[k] = (df, regimes(df))
    return _REG[k][1]
