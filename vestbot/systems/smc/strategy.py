"""System 2: SMC. Own market-structure engine (trend state, BOS/CHoCH, protected low, dealing range); no ICT session or timing logic.
Exit: the weak high of the dealing range when at least 1R away (else 2R), with the stop trailed under confirmed swing lows."""
from types import SimpleNamespace

import numpy as np

from ...platform.base import Exit, System
from ...strategies import ict as shared
from ...strategies.base import retest


def structure(b, k):
    """State per bar: trend (+1/-1/0), protected low and running high of the current up-leg. Events: up-breaks (bar, kind, protected-low bar)."""
    def build():
        s = b.swings(k)
        trend, lo, hi = np.zeros(b.n, int), np.full(b.n, np.nan), np.full(b.n, np.nan)
        ev, t, used_h, used_l, plo, phi = [], 0, -1, -1, np.nan, np.nan
        for i in range(1, b.n):
            hi_i, lo_i = s.shi[i - 1], s.sli[i - 1]
            if hi_i >= 0 and hi_i != used_h and b.c[i] > s.sh[i - 1]:
                used_h = hi_i
                j = hi_i + int(b.l[hi_i:i + 1].argmin())
                ev.append((i, "bos" if t == 1 else "choch", j))
                t, plo, phi = 1, b.l[j], b.h[i]
            elif lo_i >= 0 and lo_i != used_l and b.c[i] < s.sl[i - 1]:
                used_l, t, plo, phi = lo_i, -1, np.nan, np.nan
            if t == 1:
                phi = max(phi, b.h[i])
                if b.c[i] < plo:
                    t, plo, phi = -1, np.nan, np.nan
            trend[i], lo[i], hi[i] = t, plo, phi
        return SimpleNamespace(trend=trend, lo=lo, hi=hi, up=ev)
    return b.cached(("smc", k), build)


def exit_rule(b, p, name):
    s = b.swings(p["swing"])
    return Exit(rr=p["rr"], min_rr=1.0, trail=s.sl - 0.1 * b.atr, max_bars=p["max_bars"])


SYSTEM = S = System("smc", "SMC", exit_rule)


@S.entry("bos", "After a break of structure in an uptrend, first bullish close from the lower half of the new dealing range. Target: the weak high.", k=5, age=40)
def bos(b, p):
    m, out = structure(b, p["k"]), []
    for i0, kind, j0 in m.up:
        if kind != "bos":
            continue
        for i in range(i0 + 1, min(b.n, i0 + 1 + p["age"])):
            if m.trend[i] != 1 or m.lo[i] != b.l[j0]:
                break
            if b.l[i] <= (m.lo[i] + m.hi[i]) / 2 and b.c[i] > b.o[i]:
                out.append((i, m.lo[i], "BOS pullback", m.hi[i]))
                break
    return out


@S.entry("choch", "Change of character: the first close above the swing high that ends a down-structure.", k=5)
def choch(b, p):
    return [(i, b.l[j], "CHoCH") for i, kind, j in structure(b, p["k"]).up if kind == "choch"]


S.use("inducement", shared.inducement, "In HH/HL structure, a minor pullback low above the major swing low is swept and reclaimed.", minor=2)


@S.entry("order_block", "Last down candle of the leg that broke structure, lying in the discount half of that leg; first retest.", k=5)
def order_block(b, p):
    z = []
    for i, _, j in structure(b, p["k"]).up:
        eq = (b.l[j] + b.h[j:i + 1].max()) / 2
        for k in range(i - 1, max(j - 4, 0), -1):
            if b.c[k] < b.o[k] and b.h[k] <= eq:
                z.append((i, b.l[k], b.h[k], min(b.l[k], b.l[j]), "SMC order block"))
                break
    return retest(b, z, p["max_age"])


@S.entry("fvg", "Fair value gap inside the leg that broke structure, in its discount half; first retest. Stop at the protected low.", k=5)
def fvg(b, p):
    z = []
    for i, _, j in structure(b, p["k"]).up:
        eq = (b.l[j] + b.h[j:i + 1].max()) / 2
        for k in range(max(j, 2), i + 1):
            lo, hi = b.h[k - 2], b.l[k]
            if hi - lo >= 0.1 * b.atr[k] and hi <= eq:
                z.append((i, lo, hi, b.l[j], "SMC FVG"))
                break
    return retest(b, z, p["max_age"])


@S.entry("liquidity_grab", "Equal lows (two swings within 0.2 ATR) are swept, then a bar within 5 bars closes above the previous bar's high.", tol=0.2, window=5)
def liquidity_grab(b, p):
    s, out, last = b.swings(p["swing"]), [], -10**9
    for i in range(1, b.n):
        a, c = s.sl[i - 1], s.psl[i - 1]
        if abs(a - c) <= p["tol"] * b.atr[i] and b.l[i] < min(a, c) and b.l[i - 1] >= min(a, c):
            last = i
        if 0 <= i - last <= p["window"] and b.c[i] > b.h[i - 1]:
            out.append((i, b.l[last:i + 1].min(), "liquidity grab"))
            last = -10**9
    return out


S.use("supply_demand", shared.supply_demand, "Small-bodied base candle followed by a rally candle; first retest of the base.", base_atr=0.5, rally_atr=1.5)


@S.entry("premium_discount", "Up-structure intact: price dips into the lowest quarter of the dealing range and closes back above it. Target: the weak high.", k=5, zone=0.25)
def premium_discount(b, p):
    m = structure(b, p["k"])
    lvl = m.lo + p["zone"] * (m.hi - m.lo)
    return [(i, m.lo[i], "deep discount", m.hi[i]) for i in range(1, b.n)
            if m.trend[i] == 1 and m.trend[i - 1] == 1 and m.lo[i] == m.lo[i - 1] and b.c[i - 1] <= lvl[i - 1] and b.c[i] > lvl[i]]
