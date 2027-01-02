"""Shared backtest engine. Signal at the close of bar t earns the return of bar t+1."""
import glob, os, re
import numpy as np
import pandas as pd
from indicators import signals

HERE = os.path.dirname(os.path.abspath(__file__))
SPLIT = pd.Timestamp("2023-01-01", tz="UTC")
COST = 0.0015                                  # fee + slippage, each side
WARM = 200                                     # skipped bars so every rule starts together

def load(gran):
    out = {}
    for p in sorted(glob.glob(f"{HERE}/data/*_{gran}.csv")):
        coin = re.match(r"([A-Z]+)_", os.path.basename(p))[1]
        d = pd.read_csv(p); d.index = pd.to_datetime(d.pop("time"), unit="s", utc=True)
        seg = (d.index.to_series().diff() > pd.Timedelta(days=10)).cumsum()   # XRP delisting gap
        for i, x in d.groupby(seg):
            if len(x) > WARM * 2: out[coin if i == 0 else f"{coin}#{i+1}"] = x
    return out

def net(pos, ret, cost=COST):
    """pos, ret: bars x rules array / bars vector -> net bar returns."""
    held = np.vstack([np.zeros((1, pos.shape[1])), pos[:-1]])
    prev = np.vstack([np.zeros((1, pos.shape[1])), held[:-1]])
    return held * ret[:, None] - np.abs(held - prev) * cost

def panel(positions, data, cost=COST):
    """Equal-weight average over the coins trading on each bar."""
    idx = sorted(set().union(*[d.index[WARM:] for d in data.values()])); idx = pd.DatetimeIndex(idx)
    k = next(iter(positions.values())).shape[1]
    tot, n = np.zeros((len(idx), k)), np.zeros((len(idx), 1))
    for c, d in data.items():
        p = positions[c].astype(float).copy(); p[:WARM] = 0
        r = net(p, d.close.pct_change().fillna(0).to_numpy(), cost)[WARM:]
        loc = idx.get_indexer(d.index[WARM:]); tot[loc] += r; n[loc] += 1
    return idx, tot / n

def stats(r, ppy):
    """r: bars x k."""
    eq = np.cumprod(1 + r, axis=0); yrs = len(r) / ppy
    peak = np.maximum.accumulate(np.vstack([np.ones((1, r.shape[1])), eq]), axis=0)[1:]
    sd = r.std(0)
    return pd.DataFrame({"cagr": eq[-1] ** (1 / yrs) - 1,
                         "sharpe": np.where(sd > 0, r.mean(0) / np.where(sd > 0, sd, 1) * ppy ** .5, 0),
                         "maxdd": (eq / peak - 1).min(0)})

def trades(pos, d, lo=None, hi=None, cost=COST):
    """Long trades of a 0/1 position: net return of each closed trade entered in [lo, hi)."""
    p = pos.copy(); p[:WARM] = 0; c = d.close.to_numpy(); out = []; e = None
    for i in range(1, len(p)):
        if p[i] > 0 and p[i-1] <= 0: e = i
        elif p[i] <= 0 and p[i-1] > 0 and e is not None:
            t = d.index[e]
            if (lo is None or t >= lo) and (hi is None or t < hi): out.append(c[i] / c[e] * (1 - cost) ** 2 - 1)
            e = None
    return out
