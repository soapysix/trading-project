"""Entry: a leg of at least 3 ATR inside the last 5 minutes retraces 50 to 65%, never closing below 78.6%, and a rising candle closes above the
previous high. Stop: just under the 78.6% level. Own target: the 127.2% extension. Exit: a close below the 78.6% level."""
import numpy as np

from ...kit import lag, roll


def entries(f, p):
    w, out = p["window"], []
    top, low = roll(f.h, w, "max"), roll(f.l, w, "min")
    hit = (top - low >= p["leg_atr"] * f.a) & (f.c > f.o) & (f.c > lag(f.h)) & (f.c < top - 0.3 * (top - low))
    for i in np.flatnonzero(hit):
        s = i - w + 1
        t = s + int(f.h[s:i + 1].argmax())
        b = s + int(f.l[s:t + 1].argmin())
        if t >= i or t - b > p["leg_max"]:
            continue
        leg = f.h[t] - f.l[b]
        if leg < p["leg_atr"] * f.a[i]:
            continue
        dip, fail = f.l[t + 1:i + 1].min(), f.h[t] - p["fail"] * leg
        if p["shallow"] <= (f.h[t] - dip) / leg <= p["deep"] and f.c[t + 1:i + 1].min() > fail:
            out.append((i, fail - p["stop_atr"] * f.a[i], f.l[b] + p["extension"] * leg, fail))
    return out
