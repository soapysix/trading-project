"""Entry: a 10-minute range at least 3 ATR high; price dips into its lowest tenth and closes back out above the previous candle's high.
Stop: 0.3 ATR below the range. Own target: the middle of the range. Exit: a close below the range low."""
import numpy as np

from ...kit import lag, prior


def entries(f, p):
    hi, lo = prior(f.h, p["window"], "max"), prior(f.l, p["window"], "min")
    w = hi - lo
    edge = lo + p["edge"] * w
    hit = (w >= p["width_atr"] * f.a) & (np.minimum(f.l, lag(f.l)) <= edge) & (f.c > edge) & (f.c > lag(f.h)) & (f.c < lo + 0.35 * w)
    return [(i, min(lo[i], f.l[i]) - p["stop_atr"] * f.a[i], (hi[i] + lo[i]) / 2, lo[i]) for i in np.flatnonzero(hit)]
