"""Trend + volatility-breakout system: shared-equity simulation with stops.

Entry (decided at bar close, filled at next open), long only:
  EMA20 > EMA50, close above upper Bollinger(20, 2)
Exit at next open when close < 20-SMA or EMA20 < EMA50; or intrabar at entry - 2.5 x ATR14.
RSI is not in the rules: adding RSI > 50 changes no trades (see the run).
Usage: python system.py <86400|21600> <cases|grid|risk>
Size: lose 1% of equity at the stop, max 25% of equity per coin, never leveraged.
"""
import sys
import numpy as np, pandas as pd
from engine import load, SPLIT, WARM, COST, stats
from indicators import ema, sma, rsi, atr

BASE = dict(fast=20, slow=50, bb=20, k=2.0, stop=2.5, rsi_min=0, risk=.01, cap=.25, cost=COST, use_ema=True)

def prep(d, p):
    c = d.close; mid = sma(c, p["bb"]); sd = c.rolling(p["bb"]).std(ddof=0)
    up = (ema(c, p["fast"]) > ema(c, p["slow"])) | (not p["use_ema"])
    e = up & (rsi(c) > p["rsi_min"]) & (c > mid + p["k"] * sd)
    x = (c < mid) | ~up
    e.iloc[:WARM] = False
    return pd.DataFrame(dict(o=d.open, l=d.low, c=c, e=e, x=x, a=atr(d, 14)))

def simulate(data, lo=None, hi=None, **kw):
    p = {**BASE, **kw}
    F = {c: prep(d, p) for c, d in data.items()}
    idx = pd.DatetimeIndex(sorted(set().union(*[f.index[WARM:] for f in F.values()])))
    if lo is not None: idx = idx[idx >= lo]
    if hi is not None: idx = idx[idx < hi]
    V = {c: f.reindex(idx)[["o", "l", "c", "a"]].to_numpy() for c, f in F.items()}
    En = {c: (f.e.reindex(idx).eq(True)).to_numpy() for c, f in F.items()}
    Ex = {c: (f.x.reindex(idx).eq(True)).to_numpy() for c, f in F.items()}
    cash, pos, last, curve, log = 1.0, {}, {}, [], []
    def close(c, px, t):
        nonlocal cash
        q, ent, stop, t0 = pos.pop(c); cash += q * px * (1 - p["cost"])
        risk = ent - stop
        log.append((c, t0, t, px / ent * (1 - p["cost"]) / (1 + p["cost"]) - 1,
                    (px * (1 - p["cost"]) - ent * (1 + p["cost"])) / risk))
    eq = 1.0
    for i, t in enumerate(idx):
        for c, v in V.items():
            o, l, cl, a = v[i]
            if o != o: 
                continue
            if c in pos and i and Ex[c][i-1]: close(c, o, t)
            elif c not in pos and i and En[c][i-1]:
                dist = p["stop"] * v[i-1][3]
                if 0 < dist < o:
                    val = min(p["risk"] * eq * o / dist, p["cap"] * eq, cash / (1 + p["cost"]))
                    if val > 1e-4 * eq:
                        cash -= val * (1 + p["cost"]); pos[c] = (val / o, o, o - dist, t)
            if c in pos and l <= pos[c][2]: close(c, min(o, pos[c][2]), t)   # gap -> worse fill
            last[c] = cl
        eq = cash + sum(q[0] * last[c] for c, q in pos.items()); curve.append(eq)
    r = pd.Series(curve, idx).pct_change().fillna(curve[0] - 1)
    return r, pd.DataFrame(log, columns=["coin", "entry", "exit", "ret", "R"])

def line(r, T, ppy):
    s = stats(r.to_numpy()[:, None], ppy).iloc[0]
    g = T.R[T.R > 0].sum() / -T.R[T.R < 0].sum() if len(T) else np.nan
    return dict(cagr=s.cagr, sharpe=s.sharpe, maxdd=s.maxdd, trades=len(T), win=(T.R > 0).mean(), avgR=T.R.mean(), pf=g)

if __name__ == "__main__":
    g = int(sys.argv[1]); ppy = 365 * 86400 / g; data = load(g)
    def both(label, D=data, **kw):
        out = []
        for per, lo, hi in (("train", None, SPLIT), ("test", SPLIT, None)):
            if not any(((d.index[WARM:] < SPLIT) if hi is not None else (d.index[WARM:] >= SPLIT)).any() for d in D.values()): continue
            r, T = simulate(D, lo, hi, **kw); out.append({"case": label, "per": per, **line(r, T, ppy)})
        return out
    mode = sys.argv[2]
    if mode == "cases":
        R = both("BASE")
        R += both("plus RSI14 > 50", rsi_min=50) + both("no EMA filter", use_ema=False) + both("no breakout (k=0)", k=0)
        R += both("no stop-loss effect (10 ATR, 4% risk)", stop=10, risk=.04)
        R += both("risk 0.5%", risk=.005) + both("risk 2%", risk=.02)
        for x in (.0005, .003, .005): R += both(f"cost {x:.2%}/side", cost=x)
        for c in data: R += both("only " + c, {c: data[c]})
        print(pd.DataFrame(R).round(2).to_string(index=False))
    elif mode == "grid":
        G = []
        for f, s in ((10, 30), (20, 50), (30, 90), (50, 150)):
            for b in (15, 20, 30):
                for k in (1.5, 2, 2.5):
                    for st in (2, 3): G.append(line(*simulate(data, SPLIT, None, fast=f, slow=s, bb=b, k=k, stop=st), ppy))
        G = pd.DataFrame(G); print("settings grid, TEST:", len(G), "profitable share", (G.cagr > 0).mean()); print(G.describe().loc[["min", "25%", "50%", "75%", "max"]].round(2))
    else:
        r, T = simulate(data); T.to_csv(f"trades_{g}.csv", index=False)
        print("by year %", (((1 + r).groupby(r.index.year).prod() - 1) * 100).round(1).to_dict())
        r, T = simulate(data, SPLIT, None); rng = np.random.default_rng(0); x = r.to_numpy(); n = len(x); B = int(30 * 86400 / g)
        m = [(lambda y: y.mean() / y.std() * ppy ** .5)(x[(rng.integers(0, n, n // B + 1)[:, None] + np.arange(B)).ravel()[:n] % n]) for _ in range(3000)]
        print("TEST sharpe 90% bootstrap", np.percentile(m, [5, 50, 95]).round(2), "P(>0)", np.mean(np.array(m) > 0).round(3))
        w = (T.R > 0).to_numpy(); run = best = 0
        for q in w: run = 0 if q else run + 1; best = max(best, run)
        print("TEST longest losing streak", best, "| top 10% trades' share of net R", round(T.R.nlargest(len(T) // 10).sum() / T.R.sum(), 2), "| trades/yr", round(len(T) / (n / ppy), 1))
