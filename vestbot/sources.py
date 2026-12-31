"""External historical data sources (NOT Vest prices).

binance_um: Binance USDT-margined perpetual futures candles from Binance's own
public data archive (the data.binance.vision S3 bucket). These are trades on
Binance's order book, quoted in USDT. A Vest perpetual with a similar name is a
different contract on a different venue: different mark/index construction,
quote currency (USDC vs USDT), spread, funding, liquidity and trading hours.
Results on this data are a research proxy only.
"""
from __future__ import annotations

import io
import subprocess
import zipfile
from pathlib import Path

import pandas as pd

from .importer import BINANCE_COLS, import_frame

BUCKET = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"


def _months(start: str, end: str):
    return [str(p) for p in pd.period_range(start, end, freq="M")]


def binance_um(symbol: str, interval: str, start: str, end: str, cache_dir) -> tuple[pd.DataFrame, object, list[str]]:
    """Download monthly kline archives [start, end] ('YYYY-MM'). Returns (frame, ImportReport, missing_months)."""
    cache = Path(cache_dir) / "binance_um" / symbol / interval
    cache.mkdir(parents=True, exist_ok=True)
    frames, missing = [], []
    for m in _months(start, end):
        f = cache / f"{symbol}-{interval}-{m}.zip"
        if not f.exists():
            url = f"{BUCKET}/data/futures/um/monthly/klines/{symbol}/{interval}/{f.name}"
            r = subprocess.run(["curl", "-sf", "-m", "120", "--retry", "3", "-o", str(f), url])
            if r.returncode != 0:
                f.unlink(missing_ok=True)
                missing.append(m)
                continue
        with zipfile.ZipFile(f) as z:
            raw = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), header=None, dtype=str)
        if not raw.iloc[0, 0].isdigit():
            raw = raw.iloc[1:]
        raw.columns = BINANCE_COLS
        frames.append(raw)
    if not frames:
        raise RuntimeError(f"no data downloaded for {symbol} {interval}")
    df, rep = import_frame(pd.concat(frames, ignore_index=True), interval, source=f"binance-um:{symbol}", symbol=symbol)
    return df, rep, missing
