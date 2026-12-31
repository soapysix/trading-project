"""System 4: trend following. No profit target: every rule rides the trend until its own opposite signal or trailing level."""
import numpy as np

from ...core import adx, ema, prior_min, sma, supertrend
from ...platform.base import Exit, System
from ...strategies import classic as x


def exit_rule(b, p, name):
    c = b.c
    if name in ("turtle", "donchian"):
        return Exit(trail=prior_min(b.l, p["exit_n"]))
    if name == "ema_trend":
        return Exit(flag=ema(c, 20) < ema(c, 50))
    if name == "sma_trend":
        return Exit(flag=sma(c, 50) < sma(c, 200))
    if name == "pullback":
        return Exit(trail=c - 3 * b.atr)
    if name == "channel_breakout":
        return Exit(flag=c < ema(c, 20))
    if name == "adx_trend":
        _, pdi, ndi = adx(b.h, b.l, c, 14)
        return Exit(flag=pdi < ndi)
    return Exit(flag=supertrend(b.h, b.l, c, 10, 3.0) < 0)


SYSTEM = S = System("trend", "Trend Following", exit_rule)
S.use("turtle", x.donchian, "Turtle system 2: close above the 55-bar high; 2 ATR stop; exit at the 20-bar low.", n=55, exit_n=20, atr_stop=2.0)
S.use("donchian", x.donchian, "Close above the 20-bar high; 2 ATR stop; exit at the 10-bar low.", n=20, exit_n=10, atr_stop=2.0)
S.use("ema_trend", x.ema_cross, "EMA20 crosses EMA50; exit when it crosses back.", fast=20, slow=50, atr_stop=2.0)
S.use("sma_trend", x.sma_cross, "SMA50 crosses SMA200; exit when it crosses back.", fast=50, slow=200, warmup=200, atr_stop=3.0)
S.use("pullback", x.trend_pullback, "EMA50 above EMA200: dip to EMA20 and close back above it; 3 ATR trailing stop.", warmup=200)


@S.entry("channel_breakout", "Close crosses above EMA20 + 2 ATR (Keltner); exit on a close below EMA20.", k=2.0, atr_stop=2.0)
def channel_breakout(b, p):
    u = ema(b.c, 20) + p["k"] * b.atr
    return [(i, b.c[i] - p["atr_stop"] * b.atr[i], "Keltner breakout") for i in range(1, b.n) if b.c[i] > u[i] and b.c[i - 1] <= u[i - 1]]


S.use("adx_trend", x.adx_trend, "+DI crosses above -DI with ADX at or above 25; exit when it crosses back.", adx_min=25.0, atr_stop=2.0)
S.use("supertrend", x.supertrend_flip, "Supertrend(10,3) flips; exit on the opposite flip.", st_n=10, st_mult=3.0, atr_stop=2.0)
