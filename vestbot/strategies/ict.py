"""ICT and SMC setups. Definitions are written for the long side; shorts come
from the mirrored bars (see core.Bars). All thresholds are parameters."""
from __future__ import annotations

import numpy as np

from .base import setup, alias, stub, retest, session_range, level_sweep


# ------------------------------------------------------------------ zones
def fvg_zones(b, p):
    """Bullish FVG at bar i: low[i] > high[i-2], gap >= fvg_min_atr*ATR and the
    middle candle is a displacement (body >= disp_atr*ATR). Zone = [high[i-2], low[i]]."""
    z = []
    for i in range(2, b.n):
        lo, hi = b.h[i - 2], b.l[i]
        if hi - lo >= p.get("fvg_min_atr", 0.1) * b.atr[i] and b.c[i - 1] - b.o[i - 1] >= p["disp_atr"] * b.atr[i]:
            z.append((i, lo, hi, b.l[i - 1], "bullish FVG"))
    return z


def ob_zones(b, p):
    """Bullish order block: the last down-close candle within `ob_lookback` bars
    before a displacement candle that closes above the last confirmed swing high."""
    s, z = b.swings(p["swing"]), []
    for i in range(1, b.n):
        lvl = s.sh[i - 1]
        if not (b.c[i] > lvl >= b.c[i - 1]) or b.c[i] - b.o[i] < p["disp_atr"] * b.atr[i]:
            continue
        for k in range(i - 1, max(i - p.get("ob_lookback", 10), 0) - 1, -1):
            if b.c[k] < b.o[k]:
                z.append((i, b.l[k], b.h[k], b.l[k], "bullish order block"))
                break
    return z


def failed_supply(b, p):
    """Supply candle = last up-close candle at/before a confirmed swing high.
    It 'fails' when a later bar closes above its high. `swept` tells whether the
    decline in between took out the swing low known when the high was confirmed
    (True -> breaker block, False -> mitigation block)."""
    s, out, seen = b.swings(p["swing"]), [], -1
    for i in range(b.n):
        pi = s.shi[i]
        if pi < 0 or pi == seen:
            continue
        seen = pi
        kk = next((k for k in range(pi, max(pi - p.get("ob_lookback", 10), -1), -1) if b.c[k] > b.o[k]), None)
        if kk is None:
            continue
        lo, hi, ref, mn = b.l[kk], b.h[kk], s.sl[i], b.l[pi:i + 1].min()
        for j in range(i + 1, min(b.n, i + 1 + p.get("fail_age", 60))):
            mn = min(mn, b.l[j])
            if b.c[j] > hi:
                out.append((j, lo, hi, lo, bool(np.isfinite(ref) and mn < ref)))
                break
    return out


def sweeps(b, p):
    """Sell-side liquidity sweep: low trades below the last confirmed swing low
    and the bar closes back above it."""
    s = b.swings(p["swing"])
    return [(i, b.l[i], "sell-side liquidity sweep") for i in range(1, b.n) if b.l[i] < s.sl[i - 1] < b.c[i]]


def last_sweep_index(b, p):
    out, last = np.full(b.n, -10**9), -10**9
    hits = {i for i, _, _ in sweeps(b, p)}
    for i in range(b.n):
        if i in hits:
            last = i
        out[i] = last
    return out


# ------------------------------------------------------------------ setups
@setup("ict", "fvg", "fvg", "Retest of a bullish/bearish Fair Value Gap; stop beyond the displacement candle.")
def fvg(b, p):
    z = fvg_zones(b, p)
    if p.get("ce"):  # consequent encroachment: require a retrace to the gap midpoint
        z = [(i, lo, (lo + hi) / 2, st, "FVG consequent encroachment") for i, lo, hi, st, _ in z]
    return retest(b, z, p["max_age"])


alias("ict", "fvg_ce", "ict.fvg", "FVG entry at Consequent Encroachment (50% of the gap).", ce=True)


@setup("ict", "ifvg", "fvg", "Inverse FVG: an opposing FVG closed through, then retested from the other side.")
def ifvg(b, p):
    z = []
    for i, nhi, nlo, _, _ in fvg_zones(b.flip(), p):      # bearish gaps in this frame
        lo, hi = -nlo, -nhi
        for j in range(i + 1, min(b.n, i + 1 + p["max_age"])):
            if b.c[j] > hi:
                z.append((j, lo, hi, min(b.l[j], lo), "inverse FVG"))
                break
    return retest(b, z, p["max_age"])


@setup("ict", "order_block", "order_block", "Retest of the last opposing candle before a displacement break of structure.")
def order_block(b, p):
    return retest(b, ob_zones(b, p), p["max_age"])


@setup("ict", "breaker", "breaker", "Breaker block: failed supply/demand candle after a liquidity sweep, retested.")
def breaker(b, p):
    return retest(b, [(j, lo, hi, st, "breaker block") for j, lo, hi, st, sw in failed_supply(b, p) if sw], p["max_age"])


@setup("ict", "mitigation", "breaker", "Mitigation block: failed supply/demand candle without a prior sweep, retested.")
def mitigation(b, p):
    return retest(b, [(j, lo, hi, st, "mitigation block") for j, lo, hi, st, sw in failed_supply(b, p) if not sw], p["max_age"])


@setup("ict", "unicorn", "breaker", "Unicorn: breaker block overlapping an FVG formed by the breaking displacement.", experimental=True)
def unicorn(b, p):
    gaps = {i: (lo, hi) for i, lo, hi, _, _ in fvg_zones(b, p)}
    z = []
    for j, lo, hi, st, sw in failed_supply(b, p):
        if not sw:
            continue
        for f in range(j - 1, j + 3):
            if f in gaps:
                zlo, zhi = max(lo, gaps[f][0]), min(hi, gaps[f][1])
                if zhi > zlo:
                    z.append((max(j, f), zlo, zhi, st, "unicorn (breaker + FVG)"))
                    break
    return retest(b, z, p["max_age"])


@setup("ict", "liquidity_sweep", "sweep", "Sweep of buy-/sell-side liquidity (confirmed swing) with a close back inside.",
       labels=("sell-side liquidity sweep", "buy-side liquidity sweep"))
def liquidity_sweep(b, p):
    return sweeps(b, p)


@setup("ict", "mss", "structure", "Market Structure Shift: displacement close through the last swing after a liquidity sweep.")
def mss(b, p):
    s, ls, out = b.swings(p["swing"]), last_sweep_index(b, p), []
    for i in range(1, b.n):
        if (b.c[i] > s.sh[i - 1] >= b.c[i - 1] and 0 < i - ls[i - 1] <= p.get("mss_window", 15)
                and b.c[i] - b.o[i] >= p["disp_atr"] * b.atr[i]):
            out.append((i, b.l[int(ls[i - 1]):i + 1].min(), "MSS after sweep"))
    return out


@setup("ict", "bos", "structure", "Break of Structure: close through the last swing in the direction of HH/HL (LH/LL) structure.")
def bos(b, p):
    s = b.swings(p["swing"])
    return [(i, s.sl[i - 1], "BOS continuation") for i in range(1, b.n)
            if b.c[i] > s.sh[i - 1] >= b.c[i - 1] and s.sh[i - 1] > s.psh[i - 1] and s.sl[i - 1] > s.psl[i - 1]]


@setup("ict", "choch", "structure", "Change of Character: first close through the last swing against LH/LL (HH/HL) structure.")
def choch(b, p):
    s, out = b.swings(p["swing"]), []
    for i in range(1, b.n):
        if b.c[i] > s.sh[i - 1] >= b.c[i - 1] and s.sh[i - 1] < s.psh[i - 1] and s.sl[i - 1] < s.psl[i - 1]:
            out.append((i, b.l[s.shi[i - 1]:i + 1].min(), "CHoCH"))
    return out


@setup("ict", "ote", "fib", "Optimal Trade Entry: retrace into the 62-79% zone of a confirmed impulse leg that broke structure.",
       fib_lo=0.62, fib_hi=0.79)
def ote(b, p):
    s, out, used = b.swings(p["swing"]), [], None
    for i in range(1, b.n):
        H, L, hi_i, lo_i = s.sh[i - 1], s.sl[i - 1], s.shi[i - 1], s.sli[i - 1]
        if not (hi_i > lo_i >= 0 and H > s.psh[i - 1]) or (hi_i, lo_i) == used:
            continue
        leg = H - L
        if b.l[i] <= H - p["fib_lo"] * leg and b.c[i] >= H - p["fib_hi"] * leg:
            out.append((i, L, "OTE retracement"))
            used = (hi_i, lo_i)
    return out


@setup("ict", "turtle_soup", "sweep", "Turtle Soup: new N-bar extreme at least 4 bars after the prior one, closing back inside.", n=20)
def turtle_soup(b, p):
    out, N = [], p["n"]
    for i in range(N, b.n):
        w = b.l[i - N:i]
        j = int(w.argmin())
        if N - j >= 4 and b.l[i] < w[j] < b.c[i]:
            out.append((i, b.l[i], "turtle soup"))
    return out


@setup("ict", "asian_range_sweep", "session_sweep", "Sweep of the Asian range low/high after the range completes, close back inside.",
       tz="UTC", asia=(0.0, 6.0))
def asian_range_sweep(b, p):
    rhi, rlo, hrs, day = session_range(b, p["tz"], *p["asia"])
    return level_sweep(b, rlo, day, why="Asian range sweep")


@setup("ict", "judas_swing", "session_sweep", "Judas Swing: false move through the Asian range during the London kill zone.",
       tz="UTC", asia=(0.0, 6.0), kill_zone=(7.0, 10.0))
def judas_swing(b, p):
    rhi, rlo, hrs, day = session_range(b, p["tz"], *p["asia"])
    return level_sweep(b, rlo, day, hrs, p["kill_zone"], "Judas swing")


@setup("ict", "power_of_three", "session_sweep",
       "Power of Three: Asian accumulation, manipulation below the range, distribution confirmed by a close above the day open and range midpoint.",
       experimental=True, tz="UTC", asia=(0.0, 6.0))
def power_of_three(b, p):
    rhi, rlo, hrs, day = session_range(b, p["tz"], *p["asia"])
    out, cur, dopen, dlow, swept, done = [], None, np.nan, np.inf, False, False
    for i in range(b.n):
        if day[i] != cur:
            cur, dopen, dlow, swept, done = day[i], b.o[i], np.inf, False, False
        dlow = min(dlow, b.l[i])
        if done or not np.isfinite(rlo[i]):
            continue
        swept = swept or b.l[i] < rlo[i]
        if swept and b.c[i] > dopen and b.c[i] > (rhi[i] + rlo[i]) / 2:
            out.append((i, dlow, "power of three"))
            done = True
    return out


@setup("ict", "silver_bullet", "fvg", "Silver Bullet: FVG formed and retested inside a 1-hour New York-time window.",
       tz="America/New_York", windows=((3, 4), (10, 11), (14, 15)))
def silver_bullet(b, p):
    hrs, day, _ = b.local(p["tz"])
    win = lambda i: next((w for w in p["windows"] if w[0] <= hrs[i] < w[1]), None)
    out = []
    for i, lo, hi, st, _ in fvg_zones(b, p):
        w = win(i)
        if not w:
            continue
        for j in range(i + 1, b.n):
            if day[j] != day[i] or win(j) != w or b.c[j] < lo:
                break
            if b.l[j] <= hi:
                out.append((j, st, "silver bullet FVG"))
                break
    return out


@setup("ict", "model_2022", "fvg", "ICT 2022 model: liquidity sweep, MSS by displacement, entry on the displacement FVG; stop beyond the sweep.")
def model_2022(b, p):
    s, ls, z = b.swings(p["swing"]), last_sweep_index(b, p), []
    for i, lo, hi, st, _ in fvg_zones(b, p):
        k = int(ls[i - 1])
        if 0 < i - k <= p.get("mss_window", 15) and max(b.c[i - 1], b.c[i]) > s.sh[i - 2]:
            z.append((i, lo, hi, b.l[k:i + 1].min(), "2022 model FVG"))
    return retest(b, z, p["max_age"])


stub("ict", ["premium_discount", "kill_zones", "htf_bias"], "filter",
     "Available as a filter on every setup (params pd_filter / sessions; HTF bias in data.htf_bias), not a standalone entry.")
stub("ict", ["smt_divergence"], "unsupported_data", "Needs a synchronized feed for a second correlated instrument.")
stub("ict", ["rejection_block", "balanced_price_range", "mmxm"], "not_implemented", "Rules not yet formalized.")

# ------------------------------------------------------------------- SMC
for _n, _src in [("order_block", "ict.order_block"), ("fvg", "ict.fvg"), ("ifvg", "ict.ifvg"), ("bos", "ict.bos"),
                 ("choch", "ict.choch"), ("mss", "ict.mss"), ("breaker", "ict.breaker"), ("liquidity_grab", "ict.liquidity_sweep")]:
    alias("smc", _n, _src)


@setup("smc", "inducement", "sweep", "Inducement: in HH/HL structure a minor pullback low above the major swing low is swept and reclaimed.", minor=2)
def inducement(b, p):
    S, m = b.swings(p["swing"] + 2), b.swings(p["minor"])
    return [(i, b.l[i], "inducement sweep") for i in range(1, b.n)
            if b.l[i] < m.sl[i - 1] < b.c[i] and m.sl[i - 1] > S.sl[i - 1]
            and S.sh[i - 1] > S.psh[i - 1] and S.sl[i - 1] > S.psl[i - 1]]


@setup("smc", "equal_lows", "sweep", "Equal lows/highs (two swings within eq_tol*ATR) swept with a close back inside.", eq_tol=0.2,
       labels=("equal lows sweep", "equal highs sweep"))
def equal_lows(b, p):
    s = b.swings(p["swing"])
    out = []
    for i in range(1, b.n):
        a, c = s.sl[i - 1], s.psl[i - 1]
        if abs(a - c) <= p["eq_tol"] * b.atr[i] and b.l[i] < min(a, c) and b.c[i] > max(a, c):
            out.append((i, b.l[i], "equal lows sweep"))
    return out


@setup("smc", "supply_demand", "order_block", "Demand zone: small-bodied base candle followed by a rally candle (body >= rally_atr*ATR); retest.",
       base_atr=0.5, rally_atr=1.5, labels=("demand zone retest", "supply zone retest"))
def supply_demand(b, p):
    z = [(i, b.l[i - 1], b.h[i - 1], b.l[i - 1], "demand zone") for i in range(1, b.n)
         if abs(b.c[i - 1] - b.o[i - 1]) <= p["base_atr"] * b.atr[i] and b.c[i] - b.o[i] >= p["rally_atr"] * b.atr[i]]
    return retest(b, z, p["max_age"])


stub("smc", ["premium_discount"], "filter", "Use param pd_filter=True on any setup.")
