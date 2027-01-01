"""Entry: the last 15 seconds rose at least 1.2 one-minute ATR on 2.5 times normal volume, 65% of it aggressive buying, closing near the high.
Stop: middle of the burst. Own target: one burst height. Exit: a close below the previous candle's low with more selling than buying."""
import numpy as np

from ...kit import lag, roll


def entries(f, p):
    hi, lo, vol = roll(f.h, 3, "max"), roll(f.l, 3, "min"), roll(f.v, 3, "sum")
    normal = lag(roll(f.v, 60, "sum"), 3) / 20
    hit = ((f.c - lag(f.c, 3) >= p["move_atr"] * f.a) & (vol >= p["volume_x"] * normal) & (normal > 0) & (roll(f.buy, 3, "sum") >= p["buy_share"] * vol)
           & (f.c >= hi - p["close_top"] * (hi - lo)))
    return [(i, (hi[i] + lo[i]) / 2, f.c[i] + hi[i] - lo[i], None) for i in np.flatnonzero(hit)]


def exits(f, p):
    return (f.c < lag(f.l)) & (f.sell > f.buy)
