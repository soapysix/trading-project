"""Entry: for at least 6 of the last 8 fifteen-second candles the Bollinger bands were inside the Keltner channel; then a close above the upper
band on double volume. Stop: the middle band. Own target: one full band width. Exit: a close below the middle band."""
import numpy as np

from ...kit import lag, prior


def entries(f, p):
    top = f.mid + 2 * f.sd
    hit = (f.squeezed >= p["quiet"]) & (f.c > top) & (lag(f.c) <= lag(top)) & (f.v >= p["volume_x"] * prior(f.v, 60, "mean")) & (f.buy > f.sell)
    return [(i, f.mid[i], f.c[i] + 4 * f.sd[i], None) for i in np.flatnonzero(hit)]


def exits(f, p):
    return f.c < f.mid
