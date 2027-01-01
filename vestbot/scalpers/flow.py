"""Real aggressor volume per 5-second candle, from the exchange's individual trades. Never estimated from candle volume."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from ..scalper import data
from ..scalper.data import DIR, STEP

FIELDS = ("buy", "sell", "pv")                                       # quantity bought / sold by aggressors, and price * quantity


def aggregate(t, p, q, sell, grid0, n):
    """Sums per candle on the grid that starts at grid0 (ms) and has n candles."""
    k = (np.asarray(t) // STEP - grid0 // STEP).astype(int)
    ok = (k >= 0) & (k < n)
    k, p, q, sell = k[ok], np.asarray(p)[ok], np.asarray(q)[ok], np.asarray(sell)[ok]
    s = lambda w: np.bincount(k, w, n)
    return dict(buy=s(q * ~sell), sell=s(q * sell), pv=s(p * q))


def build(sym: str, date: str, out=DIR) -> Path | None:
    """Needs the tick file of that day (vestbot/scalper/data.py), whose candle grid it shares. Dates after 2026-11-30 need the frozen plan."""
    if date >= data.UNSEEN:
        from .plan import require_frozen
        require_frozen()
    out = Path(out)
    f = out / "flow" / f"{sym}_{date}.npz"
    if f.exists():
        return f
    c = next((np.load(x) for m in ("trade", "quote") if (x := out / f"{sym}_{date}_{m}.npz").exists()), None)
    raw = out / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    a = data._get("aggTrades", sym, date, raw) if c is not None else None
    if a is None:
        return None
    x = pd.concat(data._csv(a, ["id", "price", "qty", "first", "last", "time", "maker"], ["price", "qty", "time", "maker"], dtype={"price": float, "qty": float, "time": "int64"}))
    r = aggregate(x.time.to_numpy(), x.price.to_numpy(), x.qty.to_numpy(), x.maker.astype(str).str.lower().to_numpy() == "true", int(c["t"][0]), len(c["t"]))
    if not ((r["buy"] + r["sell"] > 0) == (c["n"] > 0)).all():
        raise ValueError(f"{sym} {date}: volume and candles disagree")
    f.parent.mkdir(exist_ok=True)
    tmp = f.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **r)
    tmp.rename(f)
    a.unlink()
    return f
