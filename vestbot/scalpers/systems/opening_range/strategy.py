"""Entry: the first close above the high of the opening five minutes (London 08:00, New York 09:30, local time, weekdays) within an hour, on 1.5
times normal volume and upward bias. One trade per session and side. Stop: middle of the opening range. Own target: one range height.
Exit: the 15-second bias turns down."""
import numpy as np

from ...kit import prior


def entries(f, p):
    k, out, normal = p["minutes"] * 12, [], prior(f.v, 60, "mean")
    for _, s in f.opens:
        if s + k >= f.n:
            continue
        hi, lo = f.h[s:s + k].max(), f.l[s:s + k].min()
        above = np.flatnonzero(f.c[s + k:min(f.n, s + p["valid_minutes"] * 12)] > hi)
        if len(above):
            i = s + k + int(above[0])
            if f.v[i] >= p["volume_x"] * normal[i]:
                out.append((i, (hi + lo) / 2, f.c[i] + hi - lo, None))
    return out


def exits(f, p):
    return f.bias < 0
