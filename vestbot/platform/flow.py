"""Order-flow features per 5-minute bar, built from Binance's published aggregated trades (every trade with its aggressor side).

This is real executed volume on BINANCE's book. It is not Vest order flow and not order-book depth: "absorption" means
aggressive volume that failed to move price, as measured from executed trades."""
from __future__ import annotations

import io
import subprocess
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from ..sources import BUCKET

FEATURES = ["buy", "sell", "buy_low", "sell_low", "buy_high", "sell_high", "stack_buy", "stack_buy_px", "stack_sell", "stack_sell_px", "poc"]
BUCKET_BPS = 2.0      # footprint row height, in bps of the day's first trade
IMB, MIN_STACK = 3.0, 3


def _stack(num, den, floor):
    """Longest run of rows with num >= IMB * den (and real size). Returns (length, index of its first row)."""
    hit = (num >= IMB * np.maximum(den, 1e-12)) & (num >= floor)
    best = cur = 0
    end = -1
    for i, x in enumerate(hit):
        cur = cur + 1 if x else 0
        if cur > best:
            best, end = cur, i
    return best, end - best + 1


def bars_from_trades(t_ms, px, qty, buyer_maker) -> pd.DataFrame:
    bar = t_ms // 300_000
    step = px[0] * BUCKET_BPS / 1e4
    cuts = np.flatnonzero(np.diff(bar)) + 1
    rows, idx = [], []
    for a, b in zip(np.r_[0, cuts], np.r_[cuts, len(px)]):
        p, q, s = px[a:b], qty[a:b], buyer_maker[a:b]           # buyer is maker -> the aggressor sold
        k = np.floor(p / step).astype(np.int64)
        k0 = k.min()
        k -= k0
        n = int(k.max()) + 1
        sell, buy = np.bincount(k[s], q[s], n), np.bincount(k[~s], q[~s], n)
        lo, hi = p.min(), p.max()
        z = (p - lo) / (hi - lo) if hi > lo else np.full(len(p), .5)
        low, high = z <= .25, z >= .75
        floor = .5 * (buy + sell).mean()
        sb, ib = _stack(buy[1:], sell[:-1], floor) if n > 1 else (0, 0)          # diagonal comparison, as in footprint charts
        ss, is_ = _stack(sell[:-1], buy[1:], floor) if n > 1 else (0, 0)
        rows.append((buy.sum(), sell.sum(), q[low & ~s].sum(), q[low & s].sum(), q[high & ~s].sum(), q[high & s].sum(),
                     sb, (k0 + ib + 1) * step, ss, (k0 + is_ + max(ss, 1)) * step, (k0 + np.argmax(buy + sell) + .5) * step))
        idx.append(int(bar[a]) * 300)
    return pd.DataFrame(rows, columns=FEATURES, index=pd.to_datetime(idx, unit="s", utc=True))


def _read(path) -> pd.DataFrame:
    """One archive, day by day so that memory stays small."""
    out, rest = [], None
    with zipfile.ZipFile(path) as z, z.open(z.namelist()[0]) as f:
        first = f.readline().decode()
        head = None if first[0].isdigit() else 0
    names = ["id", "price", "qty", "first", "last", "time", "maker"]
    with zipfile.ZipFile(path) as z, z.open(z.namelist()[0]) as f:
        for c in pd.read_csv(io.BufferedReader(f), header=head, names=names, usecols=["price", "qty", "time", "maker"], chunksize=3_000_000,
                             dtype={"price": float, "qty": float, "time": "int64"}):
            c = c if rest is None else pd.concat([rest, c])
            day = c.time // 86_400_000
            last = day.iloc[-1]
            for d in day.unique()[:-1]:
                g = c[day == d]
                out.append(bars_from_trades(g.time.to_numpy(), g.price.to_numpy(), g.qty.to_numpy(), g.maker.astype(str).str.lower().to_numpy() == "true"))
            rest = c[day == last]
    if rest is not None and len(rest):
        out.append(bars_from_trades(rest.time.to_numpy(), rest.price.to_numpy(), rest.qty.to_numpy(), rest.maker.astype(str).str.lower().to_numpy() == "true"))
    return pd.concat(out)


def build(symbol: str, period: str, out_dir) -> Path | None:
    """period 'YYYY-MM' (monthly archive) or 'YYYY-MM-DD' (daily). Raw trades are deleted after the features are stored."""
    out = Path(out_dir) / f"{symbol}_{period}.csv"
    if out.exists():
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    kind = "monthly" if len(period) == 7 else "daily"
    raw = out.with_suffix(".zip")
    r = subprocess.run(["curl", "-sf", "-m", "900", "--retry", "3", "-o", str(raw), f"{BUCKET}/data/futures/um/{kind}/aggTrades/{symbol}/{symbol}-aggTrades-{period}.zip"])
    if r.returncode:
        raw.unlink(missing_ok=True)
        return None
    try:
        f = _read(raw)
        f.index.name = "time"
        tmp = out.with_suffix(".tmp")
        f.to_csv(tmp)
        tmp.rename(out)
    finally:
        raw.unlink(missing_ok=True)
    return out


def load(symbol: str, *dirs) -> pd.DataFrame | None:
    fs = sorted(f for d in dirs for f in Path(d).glob(f"{symbol}_*.csv"))
    if not fs:
        return None
    x = pd.concat([pd.read_csv(f, index_col=0, parse_dates=True) for f in fs]).sort_index()
    return x[~x.index.duplicated()]
