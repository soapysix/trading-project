"""Market data engine: CSV import, validation, resampling, HTF bias, feeds."""
from __future__ import annotations

import zlib
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from .core import COLS, TF_MINUTES, TF_PANDAS, ema, adx, atr


class DataError(Exception):
    pass


def normalize(df: pd.DataFrame) -> pd.DataFrame:
    """Lower-case columns, UTC DatetimeIndex, sorted, de-duplicated."""
    df = df.rename(columns={c: str(c).strip().lower() for c in df.columns})
    if not isinstance(df.index, pd.DatetimeIndex):
        tcol = next((c for c in ("time", "timestamp", "date", "datetime", "open_time") if c in df.columns), None)
        if tcol is None:
            raise DataError("no time column (expected one of time/timestamp/date/datetime/open_time)")
        t = df[tcol]
        if pd.api.types.is_numeric_dtype(t):
            t = pd.to_datetime(t, unit="ms" if t.iloc[0] > 1e11 else "s", utc=True)
        else:
            t = pd.to_datetime(t, utc=True)
        df = df.drop(columns=[tcol]).set_index(pd.DatetimeIndex(t))
    df.index = df.index.tz_localize("UTC") if df.index.tz is None else df.index.tz_convert("UTC")
    if "volume" not in df.columns:
        df["volume"] = 0.0
    missing = [c for c in COLS if c not in df.columns]
    if missing:
        raise DataError(f"missing columns: {missing}")
    df = df[COLS].astype(float).sort_index()
    df = df[~df.index.duplicated(keep="last")]
    df.index.name = "time"
    return df


def load_csv(path) -> pd.DataFrame:
    return normalize(pd.read_csv(path))


@dataclass
class DataQuality:
    bars: int = 0
    missing: int = 0
    gaps: list = field(default_factory=list)   # [(after_time, bars_missing)]
    bad_rows: int = 0
    stale: bool = False
    last_time: pd.Timestamp | None = None
    age_bars: float | None = None

    @property
    def ok(self) -> bool:
        return self.bars > 0 and self.bad_rows == 0 and not self.stale

    def summary(self) -> str:
        if not self.bars:
            return "NO DATA"
        s = f"{self.bars} bars, {self.missing} missing in {len(self.gaps)} gap(s), {self.bad_rows} bad rows"
        return s + (", STALE" if self.stale else "")


def validate(df: pd.DataFrame, tf: str, now: pd.Timestamp | None = None, max_stale_bars: float = 3.0) -> DataQuality:
    """Missing-candle, OHLC-consistency and stale-data checks. Gaps are reported,
    not filled: weekend/session gaps are expected on non-24/7 markets."""
    q = DataQuality(bars=len(df))
    if df.empty:
        return q
    step = pd.Timedelta(minutes=TF_MINUTES[tf])
    d = df.index.to_series().diff().iloc[1:]
    for t, gap in d[d > step].items():
        q.gaps.append((t - gap, int(gap / step) - 1))
    q.missing = sum(g for _, g in q.gaps)
    o, h, l, c = (df[x] for x in COLS[:4])
    bad = (h < l) | (h < o) | (h < c) | (l > o) | (l > c) | df[COLS[:4]].isna().any(axis=1) | (df["volume"] < 0)
    q.bad_rows = int(bad.sum())
    q.last_time = df.index[-1]
    if now is not None:
        q.age_bars = (now - (q.last_time + step)) / step
        q.stale = q.age_bars > max_stale_bars
    return q


def resample(df: pd.DataFrame, tf: str) -> pd.DataFrame:
    r = df.resample(TF_PANDAS[tf], label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"})
    return r.dropna(subset=["open"])


def closed_only(df: pd.DataFrame, tf: str, now: pd.Timestamp) -> pd.DataFrame:
    """Drop the still-forming candle."""
    return df[df.index + pd.Timedelta(minutes=TF_MINUTES[tf]) <= now]


def htf_bias(df: pd.DataFrame, tf: str, htf: str, fast: int = 20, slow: int = 50) -> np.ndarray:
    """+1 / -1 / 0 per base bar: sign(EMA fast - EMA slow) of the last higher-
    timeframe candle that had *fully closed* by the close of the base bar."""
    if TF_MINUTES[htf] <= TF_MINUTES[tf]:
        raise DataError("htf must be higher than the base timeframe")
    r = resample(df, htf)
    bias = pd.Series(np.sign(ema(r["close"], fast) - ema(r["close"], slow)), index=r.index + pd.Timedelta(minutes=TF_MINUTES[htf]))
    bias.iloc[:slow] = 0
    base_close = df.index + pd.Timedelta(minutes=TF_MINUTES[tf])
    return bias.reindex(base_close, method="ffill").fillna(0).to_numpy()


def regimes(df: pd.DataFrame) -> np.ndarray:
    """Causal regime label per bar: trend/range (ADX14 >= 25) x high/low vol (ATR vs its 100-bar median)."""
    h, l, c = (df[x].to_numpy(float) for x in ("high", "low", "close"))
    a = adx(h, l, c)[0]
    v = atr(h, l, c)
    med = pd.Series(v).rolling(100, min_periods=20).median().to_numpy()
    return np.array([("trend" if a[i] >= 25 else "range") + ("_highvol" if v[i] > med[i] else "_lowvol") for i in range(len(c))])


# --------------------------------------------------------------------- feeds
class Feed(ABC):
    simulated = False

    @abstractmethod
    def candles(self, symbol: str, tf: str, now: pd.Timestamp, limit: int = 1500) -> pd.DataFrame:
        """Closed candles up to `now` (UTC), oldest first."""


class CSVFeed(Feed):
    """Reads <dir>/<SYMBOL>_<tf>.csv, re-read on every call so an external
    exporter can keep appending. Falls back to resampling a lower timeframe."""

    def __init__(self, directory):
        self.dir = Path(directory)

    def path(self, symbol, tf):
        return self.dir / f"{symbol}_{tf}.csv"

    def candles(self, symbol, tf, now, limit=1500):
        p = self.path(symbol, tf)
        if p.exists():
            df = load_csv(p)
        else:
            lower = [t for t in TF_MINUTES if TF_MINUTES[t] < TF_MINUTES[tf] and self.path(symbol, t).exists()]
            if not lower:
                raise DataError(f"no data file for {symbol} {tf} in {self.dir}")
            df = resample(load_csv(self.path(symbol, lower[-1])), tf)
        return closed_only(df, tf, now).iloc[-limit:]


class SyntheticFeed(Feed):
    """Seeded random walk. FOR SOFTWARE TESTING ONLY - prices are not a market
    and any P&L produced on this feed means nothing."""
    simulated = True
    ANCHOR = pd.Timestamp("2026-06-01", tz="UTC")

    def __init__(self, seed: int = 7, start_price: float = 100.0, vol: float = 0.0008):
        self.seed, self.start_price, self.vol = seed, start_price, vol

    def candles(self, symbol, tf, now, limit=1500):
        step = pd.Timedelta(minutes=TF_MINUTES[tf])
        n = int((now - self.ANCHOR) / step)
        if n <= 0:
            return pd.DataFrame(columns=COLS, index=pd.DatetimeIndex([], tz="UTC"))
        rng = np.random.default_rng([self.seed, zlib.crc32(f"{symbol}|{tf}".encode())])
        z = rng.standard_normal((n, 4))
        sig = self.vol * np.sqrt(TF_MINUTES[tf])
        c = self.start_price * np.exp(np.cumsum(z[:, 0] * sig))
        o = np.concatenate([[self.start_price], c[:-1]])
        h = np.maximum(o, c) * (1 + np.abs(z[:, 1]) * sig * 0.5)
        l = np.minimum(o, c) * (1 - np.abs(z[:, 2]) * sig * 0.5)
        v = 1000 * (1 + np.abs(z[:, 3]))
        idx = pd.date_range(self.ANCHOR, periods=n, freq=step)
        return pd.DataFrame({"open": o, "high": h, "low": l, "close": c, "volume": v}, index=idx).iloc[-limit:]
