"""Tick archives -> one compact file per market and day. Real events only: nothing is interpolated or built from minute candles.

mode "quote"  bids and asks are the published best bid/ask (Binance bookTicker archive: BTC, ETH, SOL, May 2023 to early 2024).
mode "trade"  no quote archive exists for the date. The bid side is the price of each aggressive SELL and the ask side the price of each
              aggressive BUY, i.e. prices that somebody really received or paid. Results from this mode are INDICATIVE ONLY."""
from __future__ import annotations

import io
import subprocess
import zipfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from ..config import ROOT
from ..sources import BUCKET

DIR = ROOT / "data" / "scalp"
STEP = 5000                                   # milliseconds
UNSEEN = "2026-12-01"


@dataclass
class Day:
    symbol: str
    date: str
    mode: str
    bt: np.ndarray                            # bid side: times (ms) and prices
    bp: np.ndarray
    at: np.ndarray                            # ask side
    ap: np.ndarray
    c: dict                                   # 5-second candles from trades: t (open time), o, h, l, c, n (trades)

    def as_trades(self, tr):
        return Day(self.symbol, self.date, "trade", *tr, self.c)


def candles(t, p) -> dict:
    """5-second candles on the full grid between the first and last trade. An interval without trades is flat at the last price with n = 0."""
    k = t // STEP
    first = np.r_[0, np.flatnonzero(np.diff(k)) + 1]
    last = np.r_[first[1:], len(t)] - 1
    g = np.arange(k[0], k[-1] + 1)
    pos = np.searchsorted(k[first], g, "right") - 1
    hit = k[first][pos] == g
    cl = p[last][pos]
    pick = lambda x: np.where(hit, x[pos], cl)
    return dict(t=g * STEP, o=pick(p[first]), h=pick(np.maximum.reduceat(p, first)), l=pick(np.minimum.reduceat(p, first)), c=cl, n=np.where(hit, (last - first + 1)[pos], 0))


def _get(kind, sym, date, raw):
    f = raw / f"{sym}-{kind}-{date}.zip"
    if not f.exists():
        r = subprocess.run(["curl", "-sf", "-m", "900", "--retry", "3", "-o", str(f) + ".part", f"{BUCKET}/data/futures/um/daily/{kind}/{sym}/{f.name}"])
        if r.returncode:
            Path(str(f) + ".part").unlink(missing_ok=True)
            return None
        Path(str(f) + ".part").rename(f)
    return f


def _csv(f, names, use, **kw):
    with zipfile.ZipFile(f) as z:
        with z.open(z.namelist()[0]) as h:
            head = None if h.readline()[:1].isdigit() else 0
        with z.open(z.namelist()[0]) as h:
            yield from pd.read_csv(io.BufferedReader(h, 1 << 20), header=head, names=names, usecols=use, chunksize=4_000_000, **kw)


def _changes(t, p):
    keep = np.r_[True, np.diff(p) != 0]
    return t[keep], p[keep]


def build(sym: str, date: str, mode: str, out=DIR) -> Path | None:
    """Downloads, converts, deletes the raw files. Dates after 2026-11-30 need the frozen plan."""
    if date >= UNSEEN:
        from .plan import require_frozen
        require_frozen()
    f = Path(out) / f"{sym}_{date}_{mode}.npz"
    if f.exists():
        return f
    raw = Path(out) / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    a = _get("aggTrades", sym, date, raw)
    q = _get("bookTicker", sym, date, raw) if mode == "quote" else None
    if a is None or (mode == "quote" and q is None):
        return None
    x = pd.concat(_csv(a, ["id", "price", "qty", "first", "last", "time", "maker"], ["price", "time", "maker"], dtype={"price": float, "time": "int64"}))
    t, p, sell = x.time.to_numpy(), x.price.to_numpy(), x.maker.astype(str).str.lower().to_numpy() == "true"
    o = np.argsort(t, kind="stable")
    t, p, sell = t[o], p[o], sell[o]
    d = {k: v for k, v in candles(t, p).items()}
    d |= dict(tbt=t[sell], tbp=p[sell], tat=t[~sell], tap=p[~sell])
    if q is not None:
        B, A = [], []
        for c in _csv(q, ["u", "b", "bq", "a", "aq", "tt", "et"], ["b", "a", "tt"], dtype={"b": float, "a": float, "tt": "int64"}):
            B.append(_changes(c.tt.to_numpy(), c.b.to_numpy()))
            A.append(_changes(c.tt.to_numpy(), c.a.to_numpy()))
        for nm, L in (("q_b", B), ("q_a", A)):
            tt, pp = np.concatenate([i[0] for i in L]), np.concatenate([i[1] for i in L])
            o = np.argsort(tt, kind="stable")
            d[nm + "t"], d[nm + "p"] = _changes(tt[o], pp[o])
    tmp = f.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **d)
    tmp.rename(f)
    a.unlink()
    if q is not None:
        q.unlink()
    return f


def load(sym, date, mode, out=DIR) -> Day | None:
    f = Path(out) / f"{sym}_{date}_{mode}.npz"
    if not f.exists():
        return None
    z = np.load(f)
    c = {k: z[k] for k in "tohlcn"}
    k = ("q_bt", "q_bp", "q_at", "q_ap") if mode == "quote" else ("tbt", "tbp", "tat", "tap")
    return Day(sym, date, mode, *(z[i] for i in k), c)


def trades_only(sym, date, out=DIR) -> Day:
    """The same quote-mode day seen through trades alone, to measure how good the indicative method is."""
    z = np.load(Path(out) / f"{sym}_{date}_quote.npz")
    return Day(sym, date, "trade", z["tbt"], z["tbp"], z["tat"], z["tap"], {k: z[k] for k in "tohlcn"})
