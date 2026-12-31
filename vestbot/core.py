"""Core models, the Bars container, causal indicators and swing structure.

Everything here is causal: the value at bar i depends only on bars <= i.
Indexes are tz-aware UTC bar-open timestamps.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from enum import Enum
from types import SimpleNamespace

import numpy as np
import pandas as pd

COLS = ["open", "high", "low", "close", "volume"]
TF_MINUTES = {"1m": 1, "5m": 5, "15m": 15, "30m": 30, "1h": 60, "4h": 240, "1d": 1440}
TF_PANDAS = {"1m": "1min", "5m": "5min", "15m": "15min", "30m": "30min", "1h": "1h", "4h": "4h", "1d": "1D"}


class Direction(str, Enum):
    LONG = "long"
    SHORT = "short"

    @property
    def sign(self) -> int:
        return 1 if self is Direction.LONG else -1


@dataclass
class Signal:
    setup: str            # e.g. "ict.fvg"
    group: str            # correlation group used by the confluence engine
    instrument: str
    timeframe: str
    direction: Direction
    bar: int              # index of the (closed) bar that confirmed the signal
    time: pd.Timestamp    # open time of that bar
    entry: float          # reference entry = close of the signal bar
    stop: float           # invalidation level
    reason: str
    default_rr: float = 2.0
    experimental: bool = False

    @property
    def risk(self) -> float:
        return abs(self.entry - self.stop)

    def target(self, rr: float | None = None) -> float:
        return self.entry + self.direction.sign * (rr or self.default_rr) * self.risk

    def to_dict(self) -> dict:
        d = asdict(self)
        d["direction"] = self.direction.value
        d["time"] = self.time.isoformat()
        d["target"] = self.target()
        return d


# ---------------------------------------------------------------- indicators
def _s(x):
    return pd.Series(np.asarray(x, dtype=float))


def sma(x, n):
    return _s(x).rolling(n).mean().to_numpy()


def ema(x, n):
    return _s(x).ewm(span=n, adjust=False).mean().to_numpy()


def rolling_std(x, n):
    return _s(x).rolling(n).std(ddof=0).to_numpy()


def rolling_max(x, n):
    return _s(x).rolling(n).max().to_numpy()


def rolling_min(x, n):
    return _s(x).rolling(n).min().to_numpy()


def prior_max(x, n):
    """Max of the n bars strictly before i."""
    return _s(x).rolling(n).max().shift(1).to_numpy()


def prior_min(x, n):
    return _s(x).rolling(n).min().shift(1).to_numpy()


def true_range(h, l, c):
    pc = np.roll(c, 1)
    pc[0] = c[0]
    return np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))


def atr(h, l, c, n=14):
    return _s(true_range(h, l, c)).rolling(n, min_periods=1).mean().to_numpy()


def rsi(c, n=14):
    d = np.diff(c, prepend=c[0])
    up = _s(np.clip(d, 0, None)).ewm(alpha=1 / n, adjust=False).mean()
    dn = _s(np.clip(-d, 0, None)).ewm(alpha=1 / n, adjust=False).mean()
    out = 100 - 100 / (1 + up / dn.replace(0, np.nan))
    return out.fillna(50.0).to_numpy()


def adx(h, l, c, n=14):
    """Returns (adx, +DI, -DI) using Wilder smoothing."""
    up = np.diff(h, prepend=h[0])
    dn = -np.diff(l, prepend=l[0])
    pdm = np.where((up > dn) & (up > 0), up, 0.0)
    ndm = np.where((dn > up) & (dn > 0), dn, 0.0)
    w = lambda x: _s(x).ewm(alpha=1 / n, adjust=False).mean()
    tr = w(true_range(h, l, c)).replace(0, np.nan)
    pdi = 100 * w(pdm) / tr
    ndi = 100 * w(ndm) / tr
    dx = 100 * (pdi - ndi).abs() / (pdi + ndi).replace(0, np.nan)
    return (w(dx.fillna(0)).to_numpy(), pdi.fillna(0).to_numpy(), ndi.fillna(0).to_numpy())


def supertrend(h, l, c, n=10, mult=3.0):
    """Returns direction array: +1 uptrend, -1 downtrend."""
    a = atr(h, l, c, n)
    mid = (h + l) / 2
    ub, lb = mid + mult * a, mid - mult * a
    d = np.ones(len(c))
    fu, fl = ub.copy(), lb.copy()
    for i in range(1, len(c)):
        fu[i] = ub[i] if (ub[i] < fu[i - 1] or c[i - 1] > fu[i - 1]) else fu[i - 1]
        fl[i] = lb[i] if (lb[i] > fl[i - 1] or c[i - 1] < fl[i - 1]) else fl[i - 1]
        d[i] = 1 if c[i] > fu[i - 1] else (-1 if c[i] < fl[i - 1] else d[i - 1])
    return d


def swing_points(h, l, k):
    """Confirmed fractal pivots. A pivot high at j needs h[j] == max(h[j-k..j+k]);
    it only becomes known at bar j+k. Arrays give the last / previous confirmed
    pivot price and index *as known at bar i* (NaN / -1 when none)."""
    n = len(h)
    out = {key: np.full(n, np.nan) for key in ("sh", "psh", "sl", "psl")}
    out.update({key: np.full(n, -1, dtype=int) for key in ("shi", "pshi", "sli", "psli")})
    sh = psh = sl = psl = np.nan
    shi = pshi = sli = psli = -1
    for i in range(n):
        j = i - k
        if j >= k:
            if h[j] >= h[j - k:i + 1].max():
                psh, pshi, sh, shi = sh, shi, h[j], j
            if l[j] <= l[j - k:i + 1].min():
                psl, psli, sl, sli = sl, sli, l[j], j
        out["sh"][i], out["psh"][i], out["sl"][i], out["psl"][i] = sh, psh, sl, psl
        out["shi"][i], out["pshi"][i], out["sli"][i], out["psli"][i] = shi, pshi, sli, psli
    return SimpleNamespace(**out)


class Bars:
    """Numpy view of a candle frame. `mirrored=True` negates prices (and swaps
    high/low) so that every long-side detector also yields the short side.
    Detectors must therefore be translation/sign safe: use price *differences*
    and ATR multiples only, never ratios of raw prices."""

    def __init__(self, df: pd.DataFrame, atr_n: int = 14, mirrored: bool = False):
        self.df, self.atr_n, self.mirrored = df, atr_n, mirrored
        self.idx = df.index
        o, h, l, c = (df[x].to_numpy(dtype=float) for x in COLS[:4])
        if mirrored:
            o, h, l, c = -o, -l, -h, -c
        self.o, self.h, self.l, self.c = o, h, l, c
        self.v = df["volume"].to_numpy(dtype=float) if "volume" in df else np.zeros(len(df))
        self.n = len(df)
        self.atr = atr(h, l, c, atr_n)
        self._cache: dict = {}

    def cached(self, key, fn):
        if key not in self._cache:
            self._cache[key] = fn()
        return self._cache[key]

    def swings(self, k: int):
        return self.cached(("sw", k), lambda: swing_points(self.h, self.l, k))

    def flip(self) -> "Bars":
        return self.cached("flip", lambda: Bars(self.df, self.atr_n, not self.mirrored))

    def local(self, tz: str = "UTC"):
        """(hour-of-day float, day key, week key) arrays in the given timezone."""
        def build():
            loc = self.idx.tz_convert(tz)
            hrs = (loc.hour + loc.minute / 60.0).to_numpy(dtype=float)
            day = (loc.year * 10000 + loc.month * 100 + loc.day).to_numpy()
            iso = loc.isocalendar()
            wk = (iso["year"].to_numpy() * 100 + iso["week"].to_numpy()).astype(int)
            return hrs, day, wk
        return self.cached(("loc", tz), build)
