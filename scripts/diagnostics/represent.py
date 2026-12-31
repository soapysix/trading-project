"""Step 5: is the Binance data usable, and does it match an independent source?
External bars: hourly candles from TradingView (NASDAQ:NVDA, NASDAQ:ASTS, OANDA:XAUUSD, COINBASE:ZECUSD), Nov 2026, saved to the cache dir as ext.json."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from common import CACHE
from vestbot.config import ROOT, Config
from vestbot.strategies import detect
from verify import REG

cfg = Config.load(ROOT / "config/research.json")
inst = cfg.instruments()
read = lambda s: pd.read_csv(ROOT / f"data/{s}_5m.csv", index_col=0, parse_dates=True)
rows = []
for s in cfg.symbols:
    df = read(s)
    v = REG[s]["vest_symbol"]
    i = inst[v]
    k = i.open_mask(df.index) if i.trading_hours is not None else np.ones(len(df), bool)
    d = df[k]
    ny = d.index.tz_convert("America/New_York")
    hm = ny.hour + ny.minute / 60
    rth = (hm >= 9.5) & (hm < 16) & (ny.dayofweek < 5)
    rng = (d.high - d.low) / d.close * 1e4
    not_ = d.volume * d.close
    cut = d.index[int(len(d) * .8)]
    dv, oo = d[:cut], d[cut:]
    rows.append(dict(symbol=s, cls=i.asset_class, days=(d.index[-1] - d.index[0]).days, oos_days=(oo.index[-1] - oo.index[0]).days, flat=(d.high == d.low).mean(),
                     no_volume=(d.volume == 0).mean(), trimmed=1 - k.mean(), usd_5m_rth=not_[rth].median(), usd_5m_off=not_[~rth].median(),
                     range_rth=rng[rth].median(), range_off=rng[~rth].median(), move_dev=dv.close.iloc[-1] / dv.open.iloc[0] - 1, move_oos=oo.close.iloc[-1] / oo.open.iloc[0] - 1))
q = pd.DataFrame(rows)
q.to_pickle(CACHE / "quality.pkl")
print(q.groupby("cls").median(numeric_only=True).T.to_string())
ext = json.loads((CACHE / "ext.json").read_text())
out = []
for name, s in (("NASDAQ:NVDA", "BINANCE-NVDAUSDT"), ("NASDAQ:ASTS", "BINANCE-ASTSUSDT"), ("OANDA:XAUUSD", "BINANCE-XAUUSDT"), ("COINBASE:ZECUSD", "BINANCE-ZECUSDT")):
    b = ext[name]
    e = pd.DataFrame({x: b[y] for x, y in zip(("open", "high", "low", "close", "volume"), "ohlcv")}, index=pd.to_datetime(b["t"], unit="s", utc=True))
    df = read(s)
    off = f"{e.index[0].minute}min"
    m = df[["open", "high", "low", "close", "volume"]].resample("1h", offset=off).agg(dict(open="first", high="max", low="min", close="last", volume="sum")).reindex(e.index)
    if name.startswith("NASDAQ"):               # last regular bar is 30 minutes
        last = e.index.tz_convert("America/New_York").hour == 15
        for t in e.index[last]:
            x = df[t:t + pd.Timedelta("29min")]
            m.loc[t, ["open", "high", "low", "close"]] = [x.open.iloc[0], x.high.max(), x.low.min(), x.close.iloc[-1]]
    ok = m.close.notna()
    e, m = e[ok], m[ok]
    lvl = (m.close / e.close - 1) * 1e4
    dev = lvl - lvl.median()
    intra = pd.Series(e.index, e.index).diff() == pd.Timedelta("1h")
    re, rm = np.log(e.close).diff()[intra], np.log(m.close).diff()[intra]
    r = dict(external=name, binance=s, bars=len(e), basis_median_bps=lvl.median(), basis_dev_p95_bps=dev.abs().quantile(.95), ret_corr=re.corr(rm),
             ret_diff_sd_bps=(re - rm).std() * 1e4, ret_sd_bps=re.std() * 1e4, range_ratio=((m.high - m.low) / (e.high - e.low)).median())
    if name in ("OANDA:XAUUSD", "COINBASE:ZECUSD"):
        A = B = AB = 0
        for key in ("ict.mss", "ict.ifvg", "ict.fvg", "ict.bos", "ict.liquidity_sweep", "trend.donchian", "trend.momentum_breakout", "mean_reversion.bollinger", "price_action.pin_bar", "price_action.engulfing"):
            x = {(g.time, g.direction) for g in detect(key, e, "a", "1h")}
            y = {(g.time, g.direction) for g in detect(key, m, "b", "1h")}
            A, B, AB = A + len(x), B + len(y), AB + len(x & y)
        r.update(sig_ext=A, sig_bin=B, sig_same=AB)
    out.append(r)
x = pd.DataFrame(out)
x.to_pickle(CACHE / "match.pkl")
print(x.T.to_string())
