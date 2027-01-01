"""Entry: in a 1-minute uptrend with upward 15-second bias, price was at least 1 ATR above the 15-second EMA21, came back to it within the last
30 seconds and closes above the previous two highs with 55% buying. Stop: under the pullback low. Own target: half an ATR beyond the 5-minute high.
Exit: the 15-second bias turns down. (Different rules from SCALPER_5S_15S, same family.)"""
import numpy as np

from ...kit import lag, prior, roll


def entries(f, p):
    gap = f.h - f.e21
    hit = ((prior(gap, 60, "max") >= p["away_atr"] * f.a) & (roll(f.l - f.e21, p["near"], "min") <= 0) & (f.c > f.e21) & (f.c > np.maximum(lag(f.h), lag(f.h, 2)))
           & (f.buy >= p["buy_share"] * f.v))
    low, top = roll(f.l, 12, "min"), prior(f.h, 60, "max")
    return [(i, low[i] - p["stop_atr"] * f.a[i], top[i] + 0.5 * f.a[i], None) for i in np.flatnonzero(hit)]


def exits(f, p):
    return f.bias < 0
