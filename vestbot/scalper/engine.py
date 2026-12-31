"""Signals of SCALPER_5S_15S. One implementation serves the backtest and the live service.

15-second candles are built from completed 5-second candles. At the close of a 5-second candle only 15-second candles that have
already closed are visible. Rules are written for longs; shorts are the same rules on negated prices."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

CFG = json.loads((Path(__file__).parent / "config.json").read_text())
STEP = 5000


@dataclass(frozen=True)
class Signal:
    time: int             # ms: close of the trigger candle, the first moment the signal can be known
    side: int             # +1 long, -1 short
    swing: float          # pullback low (long) or high (short), before the buffer
    close: float
    pullback: int
    structure: str        # 15-second market structure, recorded but not a filter
    vol: float            # mean 5-second range of the last 60 candles, fraction of price
    vol_high: bool        # above its own median of the last hour


def ema(x, n):
    return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()


def _structure(h, l, k):
    """Per 15s candle, from confirmed pivots only: 'up' (higher high and higher low), 'down' or 'mixed'."""
    n, out = len(h), []
    H, L = [], []
    for i in range(n):
        j = i - k
        if j >= k:
            if h[j] >= h[j - k:i + 1].max():
                H = (H + [h[j]])[-2:]
            if l[j] <= l[j - k:i + 1].min():
                L = (L + [l[j]])[-2:]
        up = len(H) == 2 and len(L) == 2 and H[1] > H[0] and L[1] > L[0]
        dn = len(H) == 2 and len(L) == 2 and H[1] < H[0] and L[1] < L[0]
        out.append(1 if up else -1 if dn else 0)
    return np.array(out)


def to15(c):
    """Completed 15-second candles from 5-second candles on a full grid. Returns dict plus `end`, the closing time of each."""
    k = c["t"] // (3 * STEP)
    first = np.r_[0, np.flatnonzero(np.diff(k)) + 1]
    last = np.r_[first[1:], len(k)] - 1
    full = (last - first) == 2
    f, e = first[full], last[full]
    if not len(f):
        return None
    hi = np.maximum.reduceat(c["h"], first)[full]
    lo = np.minimum.reduceat(c["l"], first)[full]
    return dict(o=c["o"][f], h=hi, l=lo, c=c["c"][e], end=c["t"][e] + STEP)


def signals(c, cfg=CFG, only_last=False) -> list[Signal]:
    """c: 5-second candles t,o,h,l,c,n. With only_last, just the newest candle is examined (live use)."""
    n = len(c["t"])
    x = to15(c) if n >= 3 else None
    if x is None or len(x["c"]) <= cfg["warmup_15s"]:
        return []
    close_t = c["t"] + STEP
    m = np.searchsorted(x["end"], close_t, "right") - 1             # newest 15s candle already closed at that moment
    extra = None                                                    # descriptive fields, computed only when something fires
    out = []
    ef, es = ema(x["c"], cfg["ema_fast"]), ema(x["c"], cfg["ema_slow"])
    for side in (1, -1):
        h, l, cl = (c["h"], c["l"], c["c"]) if side > 0 else (-c["l"], -c["h"], -c["c"])
        f, s = side * ef, side * es
        ok15 = np.r_[False, (f[1:] > s[1:]) & (f[1:] > f[:-1]) & (s[1:] > s[:-1])]
        # a pullback candle makes no new high and closes below the previous close
        pb = np.r_[False, (h[1:] <= h[:-1]) & (cl[1:] < cl[:-1])] & (c["n"] > 0)
        run = np.zeros(n + 1, int)                                  # run[i]: pullback candles directly before candle i
        for i in range(max(0, n - 12) if only_last else 0, n):       # a run above 5 is rejected anyway, so 12 candles are enough
            run[i + 1] = run[i] + 1 if pb[i] else 0
        run = run[:n]
        prev2 = np.maximum(np.r_[np.inf, h[:-1]], np.r_[np.inf, np.inf, h[:-2]])
        hit = (m >= cfg["warmup_15s"]) & ok15[np.maximum(m, 0)] & (run >= cfg["pullback_min"]) & (run <= cfg["pullback_max"]) & (c["n"] > 0) & (cl > prev2) & (cl > f[np.maximum(m, 0)])
        for i in ([n - 1] if hit[-1] else []) if only_last else np.flatnonzero(hit):
            if extra is None:
                r = pd.Series((c["h"] - c["l"]) / c["c"]).rolling(60).mean()
                extra = _structure(x["h"], x["l"], cfg["structure_pivot"]), r.to_numpy(), r.rolling(720, min_periods=120).median().to_numpy()
            struct, rng, med = extra
            lo = l[i - run[i]:i + 1].min()
            st = struct[m[i]] * side
            out.append(Signal(int(close_t[i]), side, float(side * lo), float(c["c"][i]), int(run[i]), "with trend" if st > 0 else "against" if st < 0 else "mixed",
                              float(rng[i]), bool(rng[i] > med[i])))
    return sorted(out, key=lambda q: (q.time, -q.side))
