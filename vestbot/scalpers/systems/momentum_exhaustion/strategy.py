"""Entry: price fell at least 3 ATR within 3 minutes with a selling climax of 3 times normal; the newest low came on at most 60% of that climax
volume, and a candle closes above the previous two highs. Stop: under the low. Own target: half of the drop. Exit: a close below the low."""
import numpy as np

from ...kit import lag, prior, roll


def entries(f, p):
    w, out = p["window"], []
    low, top, peak = roll(f.l, w, "min"), roll(f.h, w, "max"), roll(f.sell, w, "max")
    normal = lag(roll(f.sell, 360, "mean"), w)
    hit = (top - low >= p["drop_atr"] * f.a) & (peak >= p["climax_x"] * normal) & (normal > 0) & (f.c > np.maximum(lag(f.h), lag(f.h, 2))) & (f.buy > f.sell)
    for i in np.flatnonzero(hit):
        s = i - w + 1
        j, t, x = s + int(f.l[s:i + 1].argmin()), s + int(f.h[s:i + 1].argmax()), s + int(f.sell[s:i + 1].argmax())
        if t < x < j and i - j <= 6 and f.sell[j] <= p["weaker"] * peak[i]:
            out.append((i, low[i] - p["stop_atr"] * f.a[i], (top[i] + low[i]) / 2, low[i]))
    return out
