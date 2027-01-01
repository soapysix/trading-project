"""The rules, long side only; shorts come from mirrored candles. Every value at candle i uses candles <= i."""
import json
from pathlib import Path

import numpy as np

from ..platform.base import Exit, System

SYSTEM = S = System("retest_gold", "Breakout and retest, gold", exit=lambda b, p, e: Exit(rr=p["rr"], max_bars=p["max_bars"]))
S.config = json.loads((Path(__file__).parent / "config.json").read_text())


def breakouts(b, p):
    """[(candle, level)]: a strong full-bodied candle that closes above a level tested at least twice."""
    out, n = [], p["lookback"]
    rng = b.h - b.l
    a = np.r_[np.nan, b.atr[:-1]]                                  # ATR before the candle, so the breakout does not enlarge its own yardstick
    strong = (b.c > b.o) & (b.c - b.o >= p["body_share"] * rng) & (rng >= p["break_atr"] * a) & (rng > 0)
    for i in np.flatnonzero(strong):
        if i < n:
            continue
        w = b.h[i - n:i]
        k = int(w.argmax())
        lvl = w[k]
        if n - k < p["peak_age"] or not b.o[i] <= lvl < b.c[i]:    # the high must be old enough to be a level
            continue
        if (w >= lvl - p["touch_atr"] * a[i]).sum() >= p["touches"]:
            out.append((int(i), float(lvl)))
    return out


def breakout_retest(b, p):
    out = []
    for i, lvl in breakouts(b, p):
        top = b.h[i]
        for j in range(i + 1, min(b.n, i + 1 + p["max_wait"])):
            if b.c[j] < lvl:                                       # closed back below the level: the breakout failed
                break
            a, r = b.atr[j], b.h[j] - b.l[j]
            if (j - i >= p["min_wait"] and top >= lvl + p["away_atr"] * a and b.l[j] <= lvl + p["reach_atr"] * a and r >= p["reject_atr"] * a
                    and min(b.o[j], b.c[j]) - b.l[j] >= p["wick_share"] * r):
                out.append((j, float(b.l[j]), "breakout retest"))
                break
            top = max(top, b.h[j])
    return out


DESC = "Strong close above a level tested at least twice, pullback to it, then a candle that dips to the level and is rejected."
S.use("as_drawn", breakout_retest, DESC + " Values from the owner's chart.")
S.use("relaxed", breakout_retest, DESC + " Looser values.")
