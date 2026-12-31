"""CSV candle importer with format detection and a full data-quality report.

Accepted input (see docs/DATA.md): one file per instrument and timeframe, any
delimiter, with or without a header, timestamp = candle OPEN time.
"""
from __future__ import annotations

import csv
import io
import re
import zipfile
from dataclasses import dataclass, field, asdict
from pathlib import Path

import numpy as np
import pandas as pd

from .core import COLS, TF_MINUTES
from .data import DataError

ALIASES = {
    "time": ["time", "timestamp", "date", "datetime", "open_time", "opentime", "open time", "gmt time", "local time", "t", "ts", "date_time"],
    "open": ["open", "o"], "high": ["high", "h"], "low": ["low", "l"], "close": ["close", "c", "last"],
    "volume": ["volume", "vol", "v", "tick_volume", "tickvol", "volume_base"],
}
BINANCE_COLS = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "count",
                "taker_buy_volume", "taker_buy_quote_volume", "ignore"]
NAME_RE = re.compile(r"^(?P<symbol>.+?)[_-](?P<tf>1m|5m|15m|30m|1h|4h|1d)(?:[_-].*)?$", re.I)


@dataclass
class ImportReport:
    source: str = ""
    symbol: str = ""
    timeframe: str = ""
    rows_read: int = 0
    rows_kept: int = 0
    timestamp_format: str = ""
    timezone: str = ""
    timezone_assumed: bool = False
    inferred_timeframe: str = ""
    first: str = ""
    last: str = ""
    duplicates_identical: int = 0
    duplicates_conflicting: int = 0
    unparseable_rows: int = 0
    ohlc_violations: int = 0
    nonpositive_prices: int = 0
    off_grid_timestamps: int = 0
    missing_candles: int = 0
    gaps: int = 0
    largest_gap_candles: int = 0
    gap_list: list = field(default_factory=list)      # [(after, candles_missing)] largest first, max 25
    coverage_pct: float = 0.0
    volume_status: str = ""                           # ok | absent | all_zero | has_negative | has_nan
    zero_volume_candles: int = 0
    flat_candles: int = 0                             # high == low
    spike_candles: int = 0                            # range > 20x median range
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors

    def to_dict(self):
        d = asdict(self)
        d["gap_list"] = [f"{n} after {t}" for t, n in self.gap_list[:5]]
        d["ok"] = self.ok
        return d


def _read_raw(path) -> pd.DataFrame:
    path = Path(path)
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as z:
            text = z.read(z.namelist()[0]).decode()
    else:
        text = path.read_text(encoding="utf-8-sig")
    sample = text[:4096]
    try:
        sep = csv.Sniffer().sniff(sample.splitlines()[0], delimiters=",;\t|").delimiter
    except csv.Error:
        sep = ","
    first = sample.splitlines()[0].split(sep)
    has_header = any(re.search(r"[A-Za-z]{2,}", c) and not re.match(r"^\d{4}-\d\d-\d\dT", c.strip()) for c in first)
    df = pd.read_csv(io.StringIO(text), sep=sep, header=0 if has_header else None, dtype=str, skip_blank_lines=True)
    if not has_header:
        if df.shape[1] == 12:
            df.columns = BINANCE_COLS
        elif df.shape[1] in (5, 6):
            df.columns = ["time", "open", "high", "low", "close", "volume"][:df.shape[1]]
        elif df.shape[1] == 7:          # MetaTrader: date, time, o, h, l, c, volume
            df.columns = ["date", "clock", "open", "high", "low", "close", "volume"]
        else:
            raise DataError(f"no header and {df.shape[1]} columns: cannot tell which column is which")
    return df


def _map_columns(df: pd.DataFrame) -> pd.DataFrame:
    low = {c: str(c).strip().lower().strip("<>") for c in df.columns}
    df = df.rename(columns=low)
    if "date" in df.columns and any(c in df.columns for c in ("clock", "time")) and "open" in df.columns:
        clock = "clock" if "clock" in df.columns else "time"
        if not df[clock].str.contains("-|/", regex=True).any():          # separate date + time-of-day columns
            df["__t"] = df["date"].str.strip() + " " + df[clock].str.strip()
            df = df.drop(columns=["date", clock]).rename(columns={"__t": "time"})
    out = {}
    for want, names in ALIASES.items():
        hit = next((n for n in names if n in df.columns), None)
        if hit is None and want != "volume":
            raise DataError(f"column for '{want}' not found (have {list(df.columns)})")
        if hit is not None:
            out[want] = df[hit]
    return pd.DataFrame(out)


def _parse_time(t: pd.Series, tz: str | None, rep: ImportReport) -> pd.Series:
    s = t.str.strip()
    if s.str.fullmatch(r"\d{9,19}(\.\d+)?").all():
        v = s.astype(float)
        digits = len(str(int(v.iloc[0])))
        unit = {10: "s", 13: "ms", 16: "us", 19: "ns"}.get(digits)
        if unit is None:
            raise DataError(f"numeric timestamps with {digits} digits are not a known epoch unit")
        rep.timestamp_format, rep.timezone = f"unix epoch ({unit})", "UTC (epoch)"
        return pd.to_datetime(v.astype("int64"), unit=unit, utc=True)
    has_offset = s.str.contains(r"(?:Z|[+-]\d\d:?\d\d|UTC|GMT)$", regex=True).mean() > 0.99
    iso = s.str.match(r"^\d{4}[-/.]\d\d[-/.]\d\d").mean() > 0.99
    if iso:
        fmt, parsed = "ISO year-first", pd.to_datetime(s.str.replace(".", "-", n=2, regex=False) if s.str.match(r"^\d{4}\.").all() else s,
                                                         utc=has_offset, errors="coerce")
    else:
        # ambiguous day/month order: decide from the data, never by default
        a = s.str.extract(r"^(\d{1,2})[/.-](\d{1,2})[/.-]\d{2,4}").astype(float)
        if a.isna().all().all():
            raise DataError(f"timestamp format not recognised (example: {s.iloc[0]!r})")
        if a[0].max() > 12 and a[1].max() <= 12:
            dayfirst = True
        elif a[1].max() > 12 and a[0].max() <= 12:
            dayfirst = False
        else:
            raise DataError(f"day/month order is ambiguous (example: {s.iloc[0]!r}); re-export with YYYY-MM-DD dates")
        fmt = "day-first" if dayfirst else "month-first"
        parsed = pd.to_datetime(s, dayfirst=dayfirst, utc=has_offset, errors="coerce")
    rep.timestamp_format = fmt
    if has_offset:
        rep.timezone = "from offset in file"
        return parsed
    if tz is None:
        rep.timezone, rep.timezone_assumed = "UTC", True
        rep.warnings.append("timestamps carry no time zone: UTC ASSUMED. Pass --tz (e.g. Europe/London) if the export used local time; "
                            "session-based setups are wrong otherwise.")
        tz = "UTC"
    else:
        rep.timezone = f"{tz} (given)"
    return parsed.dt.tz_localize(tz, ambiguous="NaT", nonexistent="NaT").dt.tz_convert("UTC")


def _infer_tf(idx: pd.DatetimeIndex) -> str:
    if len(idx) < 3:
        return ""
    step = pd.Series(idx).diff().dropna().mode().iloc[0] / pd.Timedelta(minutes=1)
    return next((k for k, v in TF_MINUTES.items() if v == step), f"{step:g}min (unsupported)")


def parse_name(path) -> tuple[str | None, str | None]:
    m = NAME_RE.match(Path(path).name.split(".")[0])
    return (m["symbol"], m["tf"].lower()) if m else (None, None)


def import_frame(raw: pd.DataFrame, tf: str | None = None, tz: str | None = None, source: str = "", symbol: str = "",
                 drop_last_if_open: pd.Timestamp | None = None) -> tuple[pd.DataFrame, ImportReport]:
    rep = ImportReport(source=source, symbol=symbol, rows_read=len(raw))
    d = _map_columns(raw)
    t = _parse_time(d["time"], tz, rep)
    num = d.drop(columns=["time"]).apply(lambda c: pd.to_numeric(c.str.replace(",", "", regex=False) if c.dtype == object else c, errors="coerce"))
    if "volume" not in num:
        num["volume"], rep.volume_status = 0.0, "absent"
    bad = t.isna() | num[COLS[:4]].isna().any(axis=1)
    rep.unparseable_rows = int(bad.sum())
    df = num[~bad].set_index(pd.DatetimeIndex(t[~bad], name="time"))[COLS].sort_index(kind="stable")
    # duplicates
    dup = df.index.duplicated(keep=False)
    if dup.any():
        g = df[dup].groupby(level=0)
        conflicting = int((g.nunique().max(axis=1) > 1).sum())
        rep.duplicates_conflicting = conflicting
        rep.duplicates_identical = int(g.ngroups - conflicting)
        if conflicting:
            rep.warnings.append(f"{conflicting} timestamps appear more than once with DIFFERENT values; the last row was kept")
        df = df[~df.index.duplicated(keep="last")]
    rep.inferred_timeframe = _infer_tf(df.index)
    rep.timeframe = tf or rep.inferred_timeframe
    if rep.timeframe not in TF_MINUTES:
        rep.errors.append(f"timeframe {rep.timeframe!r} is not supported")
        return df, rep
    if tf and rep.inferred_timeframe and rep.inferred_timeframe != tf:
        rep.errors.append(f"file looks like {rep.inferred_timeframe} candles but {tf} was requested")
    step = pd.Timedelta(minutes=TF_MINUTES[rep.timeframe])
    off = (df.index.asi8 % step.value) != 0 if TF_MINUTES[rep.timeframe] < 1440 else np.zeros(len(df), bool)
    rep.off_grid_timestamps = int(off.sum())
    if rep.off_grid_timestamps > 0.01 * len(df):
        rep.warnings.append("many timestamps are not on the candle grid: the file may use close times or a shifted time zone")
    o, h, l, c, v = (df[x] for x in COLS)
    rep.nonpositive_prices = int((df[COLS[:4]] <= 0).any(axis=1).sum())
    viol = (h < l) | (h < o) | (h < c) | (l > o) | (l > c)
    rep.ohlc_violations = int(viol.sum())
    if rep.ohlc_violations or rep.nonpositive_prices:
        rep.errors.append(f"{rep.ohlc_violations} OHLC-inconsistent and {rep.nonpositive_prices} non-positive price rows")
    if rep.volume_status != "absent":
        rep.volume_status = ("has_nan" if v.isna().any() else "has_negative" if (v < 0).any() else "all_zero" if (v == 0).all() else "ok")
        if rep.volume_status in ("has_nan", "has_negative"):
            rep.errors.append(f"volume {rep.volume_status}")
    if rep.volume_status in ("absent", "all_zero"):
        rep.warnings.append("no usable volume: volume-based setups (Wyckoff, VSA, VWAP) cannot produce valid signals on this file")
        df["volume"] = df["volume"].fillna(0.0)
    rep.zero_volume_candles = int((df["volume"] == 0).sum())
    rng = h - l
    rep.flat_candles = int((rng == 0).sum())
    med = rng[rng > 0].median() if (rng > 0).any() else 0
    rep.spike_candles = int((rng > 20 * med).sum()) if med else 0
    if drop_last_if_open is not None and len(df) and df.index[-1] + step > drop_last_if_open:
        df = df.iloc[:-1]
    if len(df):
        diffs = pd.Series(df.index).diff().iloc[1:]
        g = diffs[diffs > step]
        sizes = (g / step).round().astype(int) - 1
        rep.gaps, rep.missing_candles = int(len(g)), int(sizes.sum())
        rep.largest_gap_candles = int(sizes.max()) if len(g) else 0
        order = sizes.sort_values(ascending=False).index[:25]
        rep.gap_list = [(str(df.index[i - 1]), int(sizes[i])) for i in order]
        expected = int((df.index[-1] - df.index[0]) / step) + 1
        rep.coverage_pct = round(100 * len(df) / expected, 3)
        rep.first, rep.last = str(df.index[0]), str(df.index[-1])
    rep.rows_kept = len(df)
    if not len(df):
        rep.errors.append("no valid rows")
    return df, rep


def import_csv(path, tf: str | None = None, tz: str | None = None, symbol: str | None = None):
    """Read one file. Symbol / timeframe default to the file name (SYMBOL_tf.csv)."""
    s, f = parse_name(path)
    return import_frame(_read_raw(path), tf or f, tz, source=Path(path).name, symbol=symbol or s or "")


def save(df: pd.DataFrame, directory, symbol: str, tf: str) -> Path:
    d = Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{symbol}_{tf}.csv"
    out = df.copy()
    out.index = out.index.strftime("%Y-%m-%dT%H:%M:%SZ")
    out.index.name = "time"
    out.to_csv(p)
    return p
