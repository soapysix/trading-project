"""System 9: volatility. Trades the change from quiet to active markets. Exit: target 3 ATR from entry, or out after 24 bars."""
import numpy as np
import pandas as pd

from ...core import atr, ema, prior_max, rolling_std, sma, true_range
from ...platform.base import Exit, System


def exit_rule(b, p, name):
    return Exit(rr=2.0, min_rr=0.5, max_bars=p["max_bars"])


SYSTEM = S = System("volatility", "Volatility", exit_rule)
tgt = lambda b, i: b.c[i] + 3 * b.atr[i]


@S.entry("squeeze", "Bollinger bands (20,2) sit inside the Keltner channel (20,1.5) for at least 6 bars; entry when they come out with the close above the mean and rising.")
def squeeze(b, p):
    m, sd = sma(b.c, 20), rolling_std(b.c, 20)
    on = 2 * sd < 1.5 * atr(b.h, b.l, b.c, 20)
    out, run = [], 0
    for i in range(1, b.n):
        if not on[i] and run >= 6 and b.c[i] > m[i] and b.c[i] > b.c[i - 1]:
            out.append((i, m[i] - b.atr[i], "squeeze release", tgt(b, i)))
        run = run + 1 if on[i] else 0
    return out


@S.entry("atr_expansion", "ATR(5)/ATR(50) crosses above 1.5 on a bar closing in its top third.")
def atr_expansion(b, p):
    r = atr(b.h, b.l, b.c, 5) / atr(b.h, b.l, b.c, 50)
    return [(i, b.c[i] - 1.5 * b.atr[i], "ATR expansion", tgt(b, i)) for i in range(1, b.n) if r[i - 1] <= 1.5 < r[i] and b.c[i] >= b.h[i] - (b.h[i] - b.l[i]) / 3]


@S.entry("volatility_breakout", "First close of the UTC day above the day's open plus half of yesterday's range. Stop at the day's open.", k=0.5)
def volatility_breakout(b, p):
    _, day, _ = b.local("UTC")
    out, cur, op, hi, lo, pr, done = [], None, np.nan, -np.inf, np.inf, np.nan, False
    for i in range(b.n):
        if day[i] != cur:
            pr = hi - lo if cur is not None else np.nan
            cur, op, hi, lo, done = day[i], b.o[i], -np.inf, np.inf, False
        if not done and b.c[i] > op + p["k"] * pr:
            out.append((i, op, "volatility breakout", b.c[i] + pr))
            done = True
        hi, lo = max(hi, b.h[i]), min(lo, b.l[i])
    return out


@S.entry("range_expansion", "Widest true range of the last 20 bars, at least 2x the prior ATR, closing in its top quarter.")
def range_expansion(b, p):
    tr = true_range(b.h, b.l, b.c)
    big = prior_max(tr, 20)
    return [(i, (b.h[i] + b.l[i]) / 2, "range expansion", tgt(b, i)) for i in range(1, b.n)
            if tr[i] > big[i] and tr[i] >= 2 * b.atr[i - 1] and b.c[i] >= b.h[i] - 0.25 * (b.h[i] - b.l[i])]


@S.entry("contraction", "Narrowest range of 7 bars that is also an inside bar (NR7 + inside); entry when one of the next 3 bars closes above its high.")
def contraction(b, p):
    rng = b.h - b.l
    out = []
    for k in range(7, b.n - 1):
        if rng[k] <= rng[k - 6:k + 1].min() and b.h[k] < b.h[k - 1] and b.l[k] > b.l[k - 1]:
            for i in range(k + 1, min(k + 4, b.n)):
                if b.c[i] < b.l[k]:
                    break
                if b.c[i] > b.h[k]:
                    out.append((i, b.l[k] - 0.5 * b.atr[k], "contraction breakout", tgt(b, i)))
                    break
    return out


@S.entry("regime_shift", "ATR's rank in its last 200 bars rises above 80% after being below 50% within 20 bars; direction from the last 10 bars.", warmup=260)
def regime_shift(b, p):
    r = pd.Series(b.atr).rolling(200).rank(pct=True)
    calm = (r < 0.5).rolling(20).max().to_numpy()
    r = r.to_numpy()
    return [(i, b.c[i] - 1.5 * b.atr[i], "volatility regime shift", tgt(b, i)) for i in range(11, b.n)
            if r[i - 1] <= 0.8 < r[i] and calm[i - 1] > 0 and b.c[i] - b.c[i - 10] > b.atr[i]]
