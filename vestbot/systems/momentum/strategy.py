"""System 7: momentum. Exit: 3 ATR trailing stop, or as soon as the 12-bar move turns negative; at most 72 bars."""
import numpy as np

from ...core import adx, ema, prior_max, prior_min, rolling_std
from ...platform.base import Exit, System
from ...strategies import classic as x


def move(b, n):
    out = np.full(b.n, np.nan)
    out[n:] = b.c[n:] - b.c[:-n]
    return out


def exit_rule(b, p, name):
    return Exit(trail=b.c - 3 * b.atr, flag=move(b, 12) < 0, max_bars=p["max_bars"])


SYSTEM = S = System("momentum", "Momentum", exit_rule)
A = dict(atr_stop=2.0)
stop = lambda b, i, p: b.c[i] - p["atr_stop"] * b.atr[i]


@S.entry("continuation", "A 12-bar advance of at least 3 ATR, five bars of shallow pause (at most 1.5 ATR deep), then a close above the pause high.", **A)
def continuation(b, p):
    hi, lo = prior_max(b.h, 5), prior_min(b.l, 5)
    return [(i, lo[i], "momentum continuation") for i in range(18, b.n)
            if b.c[i] > hi[i] and b.c[i - 1] <= hi[i - 1] and b.c[i - 6] - b.c[i - 18] >= 3 * b.atr[i] and lo[i] >= b.c[i - 6] - 1.5 * b.atr[i]]


@S.entry("rate_of_change", "The 12-bar change, scaled by its own 100-bar standard deviation, crosses above +2.", **A)
def rate_of_change(b, p):
    m = move(b, 12)
    z = m / rolling_std(m, 100)
    return [(i, stop(b, i, p), "ROC thrust") for i in range(1, b.n) if z[i - 1] <= 2 < z[i]]


@S.entry("macd", "MACD(12,26) crosses above its 9-bar signal line while already above zero.", **A)
def macd(b, p):
    m = ema(b.c, 12) - ema(b.c, 26)
    s = ema(m, 9)
    return [(i, stop(b, i, p), "MACD momentum") for i in range(1, b.n) if m[i - 1] <= s[i - 1] and m[i] > s[i] and m[i] > 0]


@S.entry("adx_confirmation", "ADX(14) crosses above 25 with +DI above -DI and the close above the prior 10-bar high.", **A)
def adx_confirmation(b, p):
    a, pdi, ndi = adx(b.h, b.l, b.c, 14)
    hi = prior_max(b.h, 10)
    return [(i, stop(b, i, p), "ADX confirmation") for i in range(1, b.n) if a[i - 1] <= 25 < a[i] and pdi[i] > ndi[i] and b.c[i] > hi[i]]


@S.entry("volatility_momentum", "The 24-bar move divided by its expected random size (bar volatility x sqrt 24) crosses above 1.5.", **A)
def volatility_momentum(b, p):
    t = move(b, 24) / (rolling_std(np.diff(b.c, prepend=b.c[0]), 24) * np.sqrt(24))
    return [(i, stop(b, i, p), "volatility-scaled momentum") for i in range(1, b.n) if t[i - 1] <= 1.5 < t[i]]


S.use("breakout_momentum", x.momentum_breakout, "Close above the 20-bar high on a candle body of at least 1.5 ATR.", n=20, **A)
