"""Entry: price trades below the lowest price of the last 15 minutes (ignoring the newest minute) on 2.5 times normal selling and closes back
above it within 3 candles. Stop: just under the sweep's low. Own target: the 5-minute high. Exit: a close below the swept level."""
import numpy as np

from ...kit import lag, prior, roll


def entries(f, p):
    w, k, out = p["window"], p["skip"], []
    lvl = lag(roll(f.l, w - k, "min"), k + 1)
    normal, top = prior(f.sell, 60, "mean"), prior(f.h, p["target_window"], "max")
    hit = (f.l < lvl - p["pierce_atr"] * f.a) & (prior(f.l, k, "min") >= lvl) & (f.sell >= p["volume_x"] * normal) & (normal > 0)
    for i in np.flatnonzero(hit):
        for j in range(i, min(f.n, i + p["reclaim"] + 1)):
            if f.c[j] > lvl[i] and f.c[j] > f.o[j]:
                out.append((j, f.l[i:j + 1].min() - p["stop_atr"] * f.a[i], top[j], lvl[i]))
                break
    return out
