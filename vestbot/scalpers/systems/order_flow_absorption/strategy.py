"""Entry: over 30 seconds aggressive selling is twice normal and 65% of all volume, yet price falls less than 0.4 ATR; then a candle closes
above the previous high with more buying than selling. Stop: 0.6 ATR under the absorption low. Own target: the 2-minute high.
Exit: a close below the absorption low. Uses real buy and sell volume of individual trades; no order-book depth and no footprint is claimed."""
import numpy as np

from ...kit import lag, prior, roll


def entries(f, p):
    w = p["window"]
    sell, vol = roll(f.sell, w, "sum"), roll(f.v, w, "sum")
    normal = lag(roll(f.sell, 360, "mean"), w) * w
    low = roll(f.l, w, "min")
    absorbed = (sell >= p["volume_x"] * normal) & (normal > 0) & (sell >= p["sell_share"] * vol) & (lag(f.c, w) - low <= p["progress_atr"] * f.a) & (lag(f.c, w) - f.c >= -0.1 * f.a)
    top = prior(f.h, 24, "max")
    hit = (lag(absorbed.astype(float)) == 1) & (f.c > lag(f.h)) & (f.buy > f.sell)
    return [(i, min(low[i - 1], f.l[i]) - p["stop_atr"] * f.a[i], top[i], low[i - 1]) for i in np.flatnonzero(hit)]
