"""System 3: Wyckoff and volume spread analysis. Needs real volume.
Exit: measured move (height of the trading range added to the breakout side; 2R for bar-pattern entries), or out after 120 bars."""
import numpy as np

from ...core import sma
from ...platform.base import Exit, System
from ...strategies import classic as x

L, SH = ("long",), ("short",)


def exit_rule(b, p, name):
    return Exit(rr=p["rr"], min_rr=0.5, max_bars=p["max_bars"])


SYSTEM = S = System("wyckoff", "Wyckoff", exit_rule)


def with_range_target(fn):
    def g(b, p):
        hi, lo, *_ = x._wy(b, p)
        out = []
        for i, stop, why in fn(b, p):
            t = hi[i] if why == "spring" else b.c[i] + hi[i] - lo[i]
            out.append((i, stop, why, t))
        return out
    return g


def _accumulation(b, p):
    """Trading range after a decline that shows, in order: a climax (volume >= 2x average within 1 ATR of the range low), an automatic rally
    into the upper half, a low-volume secondary test near the low, and then a close above the range midpoint."""
    W = p["range_bars"]
    hi, lo, rng, prior, av = x._wy(b, p)
    out, last = [], -10**9
    for i in range(2 * W, b.n):
        if not (rng[i] and prior[i] <= -p["trend_atr"]) or i - last < W:
            continue
        mid = (hi[i] + lo[i]) / 2
        if not (b.c[i] > mid >= b.c[i - 1]):
            continue
        w = slice(i - W, i)
        l, h, v, a = b.l[w], b.h[w], b.v[w], b.atr[i]
        sc = np.flatnonzero((v >= 2 * av[w]) & (l <= lo[i] + a))
        if not sc.size or sc[0] > W * 0.6:
            continue
        ar = np.flatnonzero(h[sc[0]:] >= mid)
        if not ar.size:
            continue
        k = sc[0] + ar[0]
        st = np.flatnonzero((l[k:] <= lo[i] + a) & (v[k:] < 0.7 * v[sc[0]]))
        if st.size:
            out.append((i, l[k:].min(), "accumulation", hi[i] + (hi[i] - lo[i]) / 2))
            last = i
    return out


def _upthrust(b, p):
    """Long mirror: a high-volume bar breaks the low of ANY trading range and closes back in the upper half of its own range, inside the range."""
    hi, lo, rng, prior, av = x._wy(b, p)
    return [(i, b.l[i], "upthrust", hi[i]) for i in range(b.n)
            if rng[i] and prior[i] > -p["trend_atr"] and b.l[i] < lo[i] < b.c[i] and b.v[i] > p["vol_mult"] * av[i] and b.c[i] > (b.h[i] + b.l[i]) / 2]


def _effort_no_result(b, p):
    av, spread = sma(b.v, 20), b.h - b.l
    asp = sma(spread, 20)
    return [(i, min(b.l[i], b.l[i - 1]), "effort without result") for i in range(1, b.n)
            if b.v[i - 1] >= 1.5 * av[i - 1] and b.c[i - 1] < b.o[i - 1] and spread[i - 1] < asp[i - 1] and b.c[i] > b.h[i - 1]]


W = x.WY
S.use("accumulation", _accumulation, "Climax, automatic rally, low-volume secondary test, then a close above mid-range, after a decline.", L, **W)
S.use("distribution", _accumulation, "Mirror of accumulation at the top of an advance.", SH, **W)
S.use("reaccumulation", with_range_target(x.reaccum), "High-volume breakout above a range that followed an advance.", L, **W)
S.use("redistribution", with_range_target(x.reaccum), "Mirror of reaccumulation.", SH, **W)
S.use("spring", with_range_target(x.spring), "In a range after a decline, support breaks and the bar closes back inside.", L, **W)
S.use("utad", with_range_target(x.spring), "Upthrust after distribution: mirror of the spring after an advance.", SH, **W)
S.use("upthrust", _upthrust, "High-volume failed break of a range high without a preceding strong advance.", SH, **W)
S.use("sos", with_range_target(x.sos), "Sign of strength: wide high-volume close above an accumulation range.", L, **W)
S.use("sow", with_range_target(x.sos), "Sign of weakness: mirror of the sign of strength.", SH, **W)
S.use("lps", x.lps, "Last point of support: low-volume pullback that holds the broken range high.", L, **W)
S.use("lpsy", x.lps, "Last point of supply: mirror.", SH, **W)
S.use("vsa_no_supply", x.no_supply, "Narrow down bar on volume below the two prior bars, above EMA50 (short: no demand).")
S.use("vsa_stopping_volume", x.stopping_volume, "20-bar low on at least 2x volume closing in its upper half.")
S.use("vsa_effort_vs_result", _effort_no_result, "At least 1.5x volume on a down bar of below-average range, then a close above that bar's high.")
