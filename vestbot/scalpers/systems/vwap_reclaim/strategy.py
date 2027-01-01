"""Entry: price spent most of the last 5 minutes under the rolling two-hour VWAP (at least 1 ATR away at some point), crossed it, and the next
candle also closes above it with 60% buying. Stop: under the lowest price of the last minute. Own target: one standard deviation above VWAP.
Exit: a close 0.25 ATR below VWAP. VWAP uses real traded volume."""
import numpy as np

from ...kit import lag, prior, roll


def entries(f, p):
    under = (f.c < f.vwap).astype(float)
    far = prior(f.vwap - f.l, p["window"], "max")
    buy, v = f.buy + lag(f.buy), f.v + lag(f.v)
    hit = (f.c > f.vwap) & (lag(f.c) > lag(f.vwap)) & (lag(f.c, 2) <= lag(f.vwap, 2)) & (lag(roll(under, p["window"], "sum"), 2) >= p["below"]) & (far >= p["away_atr"] * f.a) & (buy >= p["buy_share"] * v) & (v > 0)
    low = roll(f.l, 12, "min")
    return [(i, low[i] - p["stop_atr"] * f.a[i], f.vwap[i] + f.vsd[i], None) for i in np.flatnonzero(hit)]


def exits(f, p):
    return f.c < f.vwap - p["lose_atr"] * f.a
