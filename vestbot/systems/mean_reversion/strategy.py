"""System 5: mean reversion. Exit: when price closes back at the rule's own mean, or after 48 bars."""
import numpy as np
import pandas as pd

from ...core import rolling_std, sma
from ...platform.base import Exit, System
from ...strategies import classic as x
from ...strategies.base import session_vwap


def regression_mean(b, n):
    """End point of a rolling linear regression of the close, and the residual spread around the line."""
    def build():
        t = np.arange(n) - (n - 1) / 2
        w = np.lib.stride_tricks.sliding_window_view(b.c, n)
        m, slope = w.mean(1), (w * t).sum(1) / (t ** 2).sum()
        res = w - m[:, None] - slope[:, None] * t
        pad = np.full(n - 1, np.nan)
        return np.r_[pad, m + slope * t[-1]], np.r_[pad, res.std(1)]
    return b.cached(("reg", n), build) if b.n >= n else (np.full(b.n, np.nan),) * 2


def exit_rule(b, p, name):
    mean = {"vwap": lambda: session_vwap(b), "moving_average": lambda: sma(b.c, 50), "z_score": lambda: sma(b.c, 50),
            "statistical": lambda: regression_mean(b, 48)[0]}.get(name, lambda: sma(b.c, 20))()
    return Exit(flag=b.c >= mean, max_bars=p["max_bars"])


SYSTEM = S = System("mean_reversion", "Mean Reversion", exit_rule)
S.use("vwap", x.vwap_reversion, "Deviation from the day's VWAP crosses back inside -2 standard deviations; exit at VWAP.", z=2.0)
S.use("bollinger", x.bollinger, "Close back inside the lower Bollinger band (20,2); exit at SMA20.", k=2.0)
S.use("rsi", x.rsi_reversal, "RSI(14) crosses back above 30; exit at SMA20.", level=30.0)
S.use("z_score", x.zscore, "Z-score of the close against SMA50 crosses back above -2; exit at SMA50.", n=50, z=2.0)
S.use("moving_average", x.ma_reversion, "Close at least 2.5 ATR below SMA50, then a close above the prior high; exit at SMA50.", k=2.5)


@S.entry("statistical", "Residual from a 48-bar regression line crosses back above -2 standard deviations while the variance ratio(8) over 200 bars is "
         "below 1 (returns tend to reverse); exit at the line.", n=48, z=2.0, warmup=260)
def statistical(b, p):
    line, sd = regression_mean(b, p["n"])
    z = (b.c - line) / sd
    d1, d8 = pd.Series(b.c).diff(), pd.Series(b.c).diff(8)
    vr = (d8.rolling(200).var() / (8 * d1.rolling(200).var())).to_numpy()
    return [(i, b.l[max(i - 3, 0):i + 1].min(), "regression reversion") for i in range(1, b.n) if z[i - 1] < -p["z"] <= z[i] and vr[i] < 1]
