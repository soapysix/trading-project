"""Step 2: the diagnostic engine must equal the project's simulator, and must reproduce every published result."""
import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from common import CACHE, DS, RR, bh, cost_vec, verdict
from vestbot import backtest as bt
from vestbot import research as rs
from vestbot.config import ROOT, Config
from vestbot.core import TF_MINUTES
from vestbot.registry import FeeBook, load_data_registry
from vestbot.strategies import detect

REP = ROOT / "docs/reports/2026-12-31/comparable_external"
REG = load_data_registry()
FEES = {s: vars(FeeBook().costs(d["vest_symbol"])) for s, d in REG.items()}


def pipe(f):
    d = DS(f)
    k = cost_vec(FEES[d.symbol], TF_MINUTES[d.tf])
    return [dict(symbol=d.symbol, tf=d.tf, setup=s, n_sig=len(x[0]), **d.pipeline(*x, k)) for s in d.keys if "|" not in s for x in [d.sig(s)]]


if __name__ == "__main__":
    # a) trade by trade against backtest.simulate, including managed exits
    sym, tf, n = "BINANCE-ZECUSDT", "1h", 0
    cfg = Config.load(ROOT / "config/research.json")
    df = rs._load(ROOT / f"data/{sym}_5m.csv", "5m", tf, sym)[0]
    d = DS(CACHE / f"{sym}_{tf}.npz")
    k = cost_vec(FEES[sym], 60)
    for key in ("ict.mss", "ict.ifvg", "trend.donchian", "mean_reversion.bollinger"):
        sg = detect(key, df, sym, tf)
        for rr in (0.5, 2.0, 5.0):
            for ex, kw in ((None, {}), (bt.ExitRules(breakeven_at_r=1.0), dict(be=1.0)), (bt.ExitRules(trail_atr=2.0), dict(trail=2.0))):
                t = bt.simulate(df, sg, rr, bt.Costs(**FEES[sym]), tf, ex, 0, None)
                m = d.sim(*d.sig(key), rr, k, **kw)
                assert len(t) == len(m), (key, rr, kw, len(t), len(m))
                assert np.allclose([x.r for x in t], m[:, 1]) and np.allclose([x.gross_r for x in t], m[:, 7]), (key, rr, kw)
                n += len(t)
    print("trade-by-trade equal:", n, "trades")
    # b) every published row
    with get_context("fork").Pool(4) as p:
        r = pd.DataFrame(sum(p.map(pipe, sorted(CACHE.glob("BINANCE*.npz")), chunksize=2), []))
    r = verdict(r)
    r["rr"] = np.where(r.q >= 0, RR[r.q], np.nan)
    r["fdr"] = bh(r.p)
    r.to_pickle(CACHE / "published.pkl")
    old = pd.read_csv(REP / "ranking.csv")
    m = r.merge(old, on=["symbol", "tf", "setup"], suffixes=("", "_old"))
    assert len(m) == len(old) == len(r), (len(m), len(old), len(r))
    e = m[m.rank.notna()] if "rank" in m and not callable(m.rank) else m[m["rank"].notna()]
    print("rows", len(m), "sufficient", len(e))
    for a, b in (("rr", "chosen_rr"), ("train", "train_exp_r"), ("val", "val_exp_r"), ("oos", "oos_exp_r"), ("wf", "wf_exp_r"), ("t", "oos_tstat")):
        x, y = e[a].to_numpy(float), e[b].to_numpy(float)
        print(f"  {a:6s} max abs difference {np.nanmax(np.abs(x - y)):.2e}  nan mismatch {(np.isnan(x) != np.isnan(y)).sum()}")
    print(e.verdict.value_counts().to_string(), "\nFDR survivors", int(r.fdr.sum()), "verdict mismatches",
          int(sum(v not in o and not (v == "INSUFFICIENT") for v, o in zip(e.verdict, e.verdict_old))))
