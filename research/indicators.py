"""25 popular indicators as position signals with textbook default settings.

signals(df) -> DataFrame, one column per rule, values +1 (bullish) / 0 / -1 (bearish).
Row t uses only bars up to and including t. Nothing here is tuned.
Oscillators appear twice: 'dip' (buy oversold) and 'mom' (buy strength).
"""
import numpy as np
import pandas as pd

ema = lambda s, n: s.ewm(span=n, adjust=False, min_periods=n).mean()
rma = lambda s, n: s.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
sma = lambda s, n: s.rolling(n).mean()

def wma(s, n):
    w = np.arange(1, n + 1)
    return s.rolling(n).apply(lambda x: x @ w / w.sum(), raw=True)

def true_range(d):
    pc = d.close.shift()
    return pd.concat([d.high - d.low, (d.high - pc).abs(), (d.low - pc).abs()], axis=1).max(axis=1)

atr = lambda d, n: rma(true_range(d), n)

def rsi(c, n=14):
    x = c.diff()
    up, dn = rma(x.clip(lower=0), n), rma(-x.clip(upper=0), n)
    return 100 * up / (up + dn)

def side(cond_long, cond_short):
    return pd.Series(np.where(cond_long, 1, np.where(cond_short, -1, 0)), cond_long.index)

def latch(up, dn):
    """Stay long after `up` until `dn`, and the reverse."""
    return side(up, dn).replace(0, np.nan).ffill().fillna(0).astype(int)

def dip(x, lo, mid, hi):
    """Buy when x < lo, leave at mid; short when x > hi, leave at mid."""
    out, p = np.zeros(len(x), int), 0
    for i, v in enumerate(x.to_numpy()):
        if v != v: p = 0
        elif v < lo: p = 1
        elif v > hi: p = -1
        elif (p == 1 and v >= mid) or (p == -1 and v <= mid): p = 0
        out[i] = p
    return pd.Series(out, x.index)

def supertrend(d, n=10, m=3):
    a, h, l, c = atr(d, n).to_numpy(), d.high.to_numpy(), d.low.to_numpy(), d.close.to_numpy()
    up, lo = (h + l) / 2 + m * a, (h + l) / 2 - m * a
    t = np.zeros(len(c), int)
    for i in range(n, len(c)):
        if up[i-1] == up[i-1]:
            if not (up[i] < up[i-1] or c[i-1] > up[i-1]): up[i] = up[i-1]
            if not (lo[i] > lo[i-1] or c[i-1] < lo[i-1]): lo[i] = lo[i-1]
            t[i] = 1 if c[i] > up[i-1] else -1 if c[i] < lo[i-1] else t[i-1]
    return pd.Series(t, d.index)

def psar(d, step=.02, cap=.2):
    h, l = d.high.to_numpy(), d.low.to_numpy()
    t = np.zeros(len(h), int); p, sar, ep, af = 1, l[0], h[0], step
    for i in range(1, len(h)):
        sar += af * (ep - sar)
        sar = min(sar, l[i-1], l[max(i-2, 0)]) if p == 1 else max(sar, h[i-1], h[max(i-2, 0)])
        if p == 1 and l[i] < sar: p, sar, ep, af = -1, ep, l[i], step
        elif p == -1 and h[i] > sar: p, sar, ep, af = 1, ep, h[i], step
        elif p == 1 and h[i] > ep: ep, af = h[i], min(af + step, cap)
        elif p == -1 and l[i] < ep: ep, af = l[i], min(af + step, cap)
        t[i] = p
    return pd.Series(t, d.index)

def chandelier(d, n=22, m=3):
    a = atr(d, n)
    return latch(d.close > (d.low.rolling(n).min() + m * a).shift(), d.close < (d.high.rolling(n).max() - m * a).shift())

FAMILY = {}
def signals(d):
    o, h, l, c, v = d.open, d.high, d.low, d.close, d.volume
    S = {}
    def add(name, fam, s): S[name] = s; FAMILY[name] = fam
    gt = lambda a, b: side(a > b, a < b)
    hh, ll = h.rolling, l.rolling
    tp = (h + l + c) / 3
    # --- trend
    add("SMA 50/200 cross", "trend", gt(sma(c, 50), sma(c, 200)))
    add("EMA 20/50 cross", "trend", gt(ema(c, 20), ema(c, 50)))
    m = ema(c, 12) - ema(c, 26); add("MACD 12/26/9", "trend", gt(m, ema(m, 9)))
    up, dn = h.diff(), -l.diff(); a14 = atr(d, 14)
    pdi = rma(up.where((up > dn) & (up > 0), 0), 14) / a14 * 100
    mdi = rma(dn.where((dn > up) & (dn > 0), 0), 14) / a14 * 100
    adx = rma(100 * (pdi - mdi).abs() / (pdi + mdi), 14)
    add("ADX/DMI 14 (>25)", "trend", side((adx > 25) & (pdi > mdi), (adx > 25) & (mdi > pdi)))
    add("Supertrend 10/3", "trend", supertrend(d))
    add("Parabolic SAR", "trend", psar(d))
    mid = lambda n: (hh(n).max() + ll(n).min()) / 2
    A, B = ((mid(9) + mid(26)) / 2).shift(26), mid(52).shift(26)
    add("Ichimoku cloud", "trend", side(c > np.maximum(A, B), c < np.minimum(A, B)))
    # 20-bar breakout in, 10-bar channel out (turtle style), each side
    L = latch(c > hh(20).max().shift(), c < ll(10).min().shift()).clip(lower=0)
    X = latch(c > hh(10).max().shift(), c < ll(20).min().shift()).clip(upper=0)
    add("Donchian 20/10", "trend", L + X)
    au = h.rolling(26).apply(np.argmax, raw=True); ad = l.rolling(26).apply(np.argmin, raw=True)
    add("Aroon 25", "trend", gt(au, ad))
    hma = wma(2 * wma(c, 10) - wma(c, 20), 4); add("Hull MA 20 slope", "trend", gt(hma, hma.shift()))
    tr = true_range(d).rolling(14).sum()
    add("Vortex 14", "trend", gt((h - l.shift()).abs().rolling(14).sum() / tr, (l - h.shift()).abs().rolling(14).sum() / tr))
    # --- volatility
    sd = c.rolling(20).std(ddof=0); z = (c - sma(c, 20)) / sd
    add("Bollinger 20/2 dip", "volatility", dip(z, -2, 0, 2))
    add("Bollinger 20/2 mom", "volatility", -dip(z, -2, 0, 2))
    k = (c - ema(c, 20)) / atr(d, 10)
    add("Keltner 20/2 dip", "volatility", dip(k, -2, 0, 2))
    add("Keltner 20/2 mom", "volatility", -dip(k, -2, 0, 2))
    add("ATR Chandelier 22/3", "volatility", chandelier(d))
    # --- momentum
    r = rsi(c); add("RSI 14 dip", "momentum", dip(r, 30, 50, 70)); add("RSI 14 mom", "momentum", gt(r, 50))
    st = 100 * (c - ll(14).min()) / (hh(14).max() - ll(14).min()); st3 = sma(st, 3)
    add("Stochastic 14/3 dip", "momentum", dip(st3, 20, 50, 80)); add("Stochastic 14/3 mom", "momentum", gt(st3, 50))
    sr = sma((r - r.rolling(14).min()) / (r.rolling(14).max() - r.rolling(14).min()) * 100, 3)
    add("StochRSI 14 dip", "momentum", dip(sr, 20, 50, 80)); add("StochRSI 14 mom", "momentum", gt(sr, 50))
    s20 = sma(tp, 20); md = tp.rolling(20).apply(lambda x: np.abs(x - x.mean()).mean(), raw=True)
    cci = (tp - s20) / (.015 * md)
    add("CCI 20 dip", "momentum", dip(cci, -100, 0, 100)); add("CCI 20 mom", "momentum", gt(cci, 0))
    add("Williams %R 14 dip", "momentum", dip(st - 100, -80, -50, -20)); add("Williams %R 14 mom", "momentum", gt(st, 50))
    add("ROC 20", "momentum", gt(c, c.shift(20)))
    hl = (h + l) / 2; add("Awesome Osc 5/34", "momentum", gt(sma(hl, 5), sma(hl, 34)))
    # --- volume
    obv = (np.sign(c.diff()).fillna(0) * v).cumsum(); add("OBV vs its SMA 20", "volume", gt(obv, sma(obv, 20)))
    cmf = (((c - l) - (h - c)) / (h - l).replace(0, np.nan) * v).fillna(0).rolling(20).sum() / v.rolling(20).sum()
    add("Chaikin Money Flow 20", "volume", gt(cmf, 0))
    f = tp * v; pos = f.where(tp.diff() > 0, 0).rolling(14).sum(); neg = f.where(tp.diff() < 0, 0).rolling(14).sum()
    mfi = 100 * pos / (pos + neg)
    add("MFI 14 dip", "volume", dip(mfi, 20, 50, 80)); add("MFI 14 mom", "volume", gt(mfi, 50))
    add("VWAP rolling 20", "volume", gt(c, f.rolling(20).sum() / v.rolling(20).sum()))
    return pd.DataFrame(S)
