"""Entry: a close through the 5-minute high (touched twice, at least 30 seconds old) on double volume, then within 3 minutes a dip to the
level that holds and closes above the previous candle's high. Stop: half an ATR under the level or under the dip, whichever is lower.
Own target: the height of the range before the breakout. Exit: a 5-second close back below the level."""
import numpy as np

from ...kit import lag, prior, roll


def entries(f, p):
    w, k, out = p["window"], p["skip"], []
    lvl = lag(roll(f.h, w - k, "max"), k + 1)
    hit = (f.c > lvl + p["break_atr"] * f.a) & (prior(f.h, k, "max") <= lvl + p["break_atr"] * f.a) & (f.v >= p["volume_x"] * prior(f.v, w, "mean"))
    for i in np.flatnonzero(hit):
        if i < w + 1:
            continue
        top, a = lvl[i], f.a[i]
        if (f.h[i - w:i] >= top - p["touch_atr"] * a).sum() < 2:
            continue
        for j in range(i + 1, min(f.n, i + 1 + p["wait_max"])):
            if f.c[j] < top - p["break_atr"] * a:
                break
            if j - i >= p["wait_min"] and f.l[j] <= top + p["break_atr"] * a and f.c[j] >= top and f.c[j] > f.o[j] and f.c[j] > f.h[j - 1]:
                low = f.l[i + 1:j + 1].min()
                out.append((j, min(low - 0.1 * a, top - p["stop_atr"] * a), top + top - f.l[i - w:i].min(), top - p["break_atr"] * a))
                break
    return out
