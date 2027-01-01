"""Entry: over the last minute 75% of volume was aggressive selling and price is 1.5 ATR under the 15-second EMA9; the previous candle's selling
has halved from its peak, and now a candle of at least 5 trades closes above the previous high with 60% buying. Stop: under the minute's low.
Own target: the EMA9. Exit: selling returns (70% of the last 15 seconds). Unlike absorption, price must have moved a lot here."""
import numpy as np

from ...kit import lag, prior, roll


def entries(f, p):
    w = p["window"]
    sell, vol, low = prior(f.sell, w, "sum"), prior(f.v, w, "sum"), roll(f.l, w, "min")
    hit = ((sell >= p["sell_share"] * vol) & (vol > 0) & (f.e9 - low >= p["stretch_atr"] * f.a) & (lag(f.sell) <= p["fade"] * prior(f.sell, w, "max")) & (f.trades >= p["min_trades"])
           & (f.buy >= p["buy_share"] * f.v) & (f.c > lag(f.h)))
    return [(i, low[i] - p["stop_atr"] * f.a[i], f.e9[i], None) for i in np.flatnonzero(hit)]


def exits(f, p):
    v = roll(f.v, 3, "sum")
    return (roll(f.sell, 3, "sum") >= 0.7 * v) & (v > 0)
