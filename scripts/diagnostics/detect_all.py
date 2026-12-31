"""Step 1: cache candles and every raw signal (also those the common filters reject) for all datasets."""
import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from common import CACHE
from vestbot import research as rs
from vestbot.config import ROOT, Config
from vestbot.core import Bars, Direction
from vestbot.report import canonical
from vestbot.strategies.base import COMMON, REGISTRY

TFS = ["5m", "15m", "30m", "1h", "4h", "1d"]
DISP = ["ict.fvg", "ict.ifvg", "ict.order_block", "ict.mss", "ict.model_2022"]


def raw(key, p_over, df, bars):
    s = REGISTRY[key]
    p = {**COMMON, **s.params, **p_over}
    I, S = [], []
    for d in (Direction.LONG, Direction.SHORT):
        b, seen = bars[d], set()
        for i, stop, _ in s.fn(b, p):
            a = b.atr[i]
            if i in seen or not (np.isfinite(stop) and np.isfinite(a) and a > 0):
                continue
            stop = stop - p["stop_buffer_atr"] * a
            x = b.c[i] - stop
            flag = 1 if i < p["warmup"] else 2 if x < p["min_stop_atr"] * a else 3 if x > p["max_stop_atr"] * a else 0
            if flag != 1:
                if flag == 0:
                    seen.add(i)
                I.append((i, d.sign, flag))
                S.append(d.sign * stop)
    I, S = np.array(I, dtype=np.int32).reshape(-1, 3), np.array(S, dtype=float)
    o = np.lexsort((I[:, 1], I[:, 0]))                      # bar, then "long" < "short" is long first
    o = o[np.lexsort((-I[o, 1], I[o, 0]))]
    return I[o], S[o]


def job(a):
    sym, tf, path = a
    f = CACHE / f"{sym}_{tf}.npz"
    if f.exists():
        return
    df, _, _ = rs._load(path, "5m", tf, sym)
    bars = {d: Bars(df, 14, mirrored=d is Direction.SHORT) for d in (Direction.LONG, Direction.SHORT)}
    b = bars[Direction.LONG]
    out = dict(o=b.o.copy(), h=b.h.copy(), l=b.l.copy(), c=b.c.copy(), v=b.v.copy(), atr=b.atr, t=df.index.as_unit("s").asi8)
    with np.errstate(all="ignore"):
        jobs = [(k, k, {}) for k in KEYS]
        if tf in ("15m", "30m", "1h"):
            jobs += [(f"{k}|disp{x}", k, {"disp_atr": x}) for k in DISP for x in (0.5, 1.5)]
        for name, k, over in jobs:
            out[name + "::i"], out[name + "::s"] = raw(k, over, df, bars)
    np.savez(CACHE / f"tmp_{sym}_{tf}.npz", **out)
    (CACHE / f"tmp_{sym}_{tf}.npz").rename(f)


can = canonical()
KEYS = [k for k, v in can.items() if k == v]
if __name__ == "__main__":
    cfg = Config.load(ROOT / "config" / "research.json")
    inst = cfg.instruments()
    rs._HOURS.update({s: inst[cfg.proxy_for[s]] for s in cfg.symbols if inst[cfg.proxy_for[s]].trading_hours is not None})
    jobs = [(s, tf, str(ROOT / "data" / f"{s}_5m.csv")) for tf in TFS for s in cfg.symbols]
    with get_context("fork").Pool(4) as p:
        for n, _ in enumerate(p.imap_unordered(job, jobs), 1):
            if n % 46 == 0:
                print(n, flush=True)
