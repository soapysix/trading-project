"""Step 6: tables for the diagnostic report (docs/reports/<date>/diagnostics/*.csv and tables.md)."""
import sys
import warnings
from itertools import combinations
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from common import CACHE, DS, cost_vec
from verify import FEES, REG
from vestbot.config import ROOT, Config
from vestbot.core import TF_MINUTES

OUT = ROOT / "docs/reports/2026-12-31/diagnostics"
PUB = pd.read_pickle(CACHE / "published.pkl")
INST = Config.load(ROOT / "config/research.json").instruments()


def extra(f):
    """PBO inputs, and stock results inside / outside US regular hours (development data, fixed 2R)."""
    d = DS(f)
    k = cost_vec(FEES[d.symbol], TF_MINUTES[d.tf])
    dev = int(d.n * .8)
    M, sess = [], []
    eq = INST[REG[d.symbol]["vest_symbol"]].asset_class == "equity"
    ny = pd.DatetimeIndex(pd.to_datetime(d.t, unit="s", utc=True)).tz_convert("America/New_York")
    hm = np.asarray(ny.hour + ny.minute / 60)
    rth = (hm >= 9.5) & (hm < 16) & np.asarray(ny.dayofweek < 5)
    for s in PUB[(PUB.symbol == d.symbol) & (PUB.tf == d.tf) & (PUB.verdict != "INSUFFICIENT")].setup:
        S = d.sig(s)
        m = d.sim(*S, 2, k, 0, dev)
        b = S[0][m[:, 0].astype(int)]
        blk = np.minimum(b * 10 // dev, 9)
        M.append((np.bincount(blk, m[:, 1], 10), np.bincount(blk, minlength=10)))
        if eq and d.tf in ("5m", "15m", "30m"):
            sess += [dict(rth=x, n=q.sum(), price=m[q, 2].sum(), cost=m[q, 3:7].sum()) for x, q in ((True, rth[b]), (False, ~rth[b]))]
    pbo = []
    if len(M) >= 5:
        S, N = np.array([x[0] for x in M]), np.array([x[1] for x in M])
        for c in combinations(range(10), 5):
            c, o = list(c), [x for x in range(10) if x not in c]
            a = S[:, c].sum(1) / np.maximum(N[:, c].sum(1), 1)
            z = S[:, o].sum(1) / np.maximum(N[:, o].sum(1), 1)
            w = a.argmax()
            pbo.append((z < z[w]).mean() + .5 * ((z == z[w]).mean() - 1 / len(z)))
    return dict(pbo=np.mean(np.array(pbo) < .5) if pbo else np.nan, ds=f.stem), sess


def md(df, fmt="{:.3f}"):
    df = df.reset_index() if df.index.name or isinstance(df.index, pd.MultiIndex) else df
    f = lambda v: fmt.format(v) if isinstance(v, (float, np.floating)) and np.isfinite(v) else "-" if isinstance(v, float) else str(v)
    return "\n".join(["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)] + ["| " + " | ".join(map(f, r)) + " |" for r in df.itertuples(index=False)]) + "\n"


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    e = pd.read_pickle(CACHE / "exp.pkl")
    T = []
    w = lambda title, df, fmt="{:.3f}": T.append(f"## {title}\n\n{md(df, fmt)}")
    part = ["price", "spread", "slip", "comm", "fund", "net"]
    oos, dev = e[e.exp == "attr_oos"], e[e.exp == "attr_dev"]
    a = pd.DataFrame({"published OOS": oos[part].mean(), "development": dev[part].mean()}).T.rename_axis("data")
    w("Cost attribution, average per judged test, in R", a, "{:.4f}")
    b = oos.groupby("tf")[part + ["unit_bps"]].mean().assign(tests=oos.groupby("tf").size()).loc[["5m", "15m", "30m", "1h", "4h", "1d"]]
    w("The same by timeframe (published OOS)", b)
    oos[["symbol", "tf", "setup", "n"] + part].to_csv(OUT / "cost_attribution_per_test.csv", index=False, float_format="%.5f")
    # setup ranking: gross and net, development at fixed 2R (no choice made) and published OOS
    f = e[(e.exp == "rr2") & ~e.setup.str.contains("|", regex=False)]
    s, r = f[f.src == "setup"], f[f.src.str.startswith("random")]
    q = pd.DataFrame(dict(tests=s.groupby("setup").size(), trades=s.groupby("setup").n.sum(), dev_gross=s.groupby("setup").price.mean(), dev_random=r.groupby("setup").price.mean(),
                          dev_net=s.groupby("setup").net.mean(), oos_gross=oos.groupby("setup").price.mean(), oos_net=oos.groupby("setup").net.mean()))
    q = q[q.tests >= 10]
    for c in ("dev_gross", "dev_net", "oos_gross", "oos_net"):
        q["rank_" + c] = q[c].rank(ascending=False).astype(int)
    q.sort_values("rank_oos_gross").to_csv(OUT / "ranking_setups_gross_and_net.csv", float_format="%.5f")
    w("Setups ranked by GROSS expectancy", q.sort_values("rank_oos_gross")[["rank_oos_gross", "oos_gross", "oos_net", "rank_oos_net", "dev_gross", "dev_random", "trades"]])
    w("Setups ranked by NET expectancy", q.sort_values("rank_oos_net")[["rank_oos_net", "oos_net", "oos_gross", "rank_oos_gross", "dev_net", "trades"]])
    o = oos[["symbol", "tf", "setup", "n", "price", "net"]].rename(columns=dict(price="gross"))
    w("Top 10 single tests by gross", o.sort_values("gross", ascending=False).head(10))
    w("Top 10 single tests by net", o.sort_values("net", ascending=False).head(10))
    # exits
    g = e[(e.src == "setup") | e.src.str.startswith("random")].assign(ctl=lambda x: x.src != "setup")
    names = {"rr1": "stop, target 1R", "rr2": "stop, target 2R (reference)", "rr3": "stop, target 3R", "breakeven at 1R": "2R, stop to breakeven at 1R", "stop x0.5": "stop half as wide", "stop x1.5": "stop 1.5x as wide",
             "stop x2": "stop 2x as wide", "stop x3": "stop 3x as wide", "trail 2 ATR": "trailing stop 2 ATR", "trail 4 ATR": "trailing stop 4 ATR", "hold 8 bars": "stop, exit after 8 bars",
             "hold 32 bars": "stop, exit after 32 bars", "delay1": "enter 1 bar later", "delay2": "enter 2 bars later", "delay4": "enter 4 bars later", "delay8": "enter 8 bars later"}
    y = g[g.exp.isin(names) & ~g.setup.str.contains("|", regex=False)].groupby(["exp", "ctl"])[["price", "net"]].mean().unstack("ctl")
    y = pd.DataFrame({"rule": names.values(), "gross setups": y["price"][False].reindex(names).values, "gross random": y["price"][True].reindex(names).values, "net setups": y["net"][False].reindex(names).values, "net random": y["net"][True].reindex(names).values})
    w("Exit, stop and entry-delay experiments (development data, costs charged, R)", y)
    n = pd.DataFrame([dict(cost=f"{m}x", **{f"{seg} mean net R": x.net.mean() for seg, x in z}, **{f"{seg} share positive": (x.net > 0).mean() for seg, x in z})
                      for m in (0, .25, .5, 1, 1.5, 2, 3) for z in [[(seg, e[(e.exp == f"sens_{seg}_{m}") & (e.n > 0)]) for seg in ("val", "oos")]]])
    w("Cost sensitivity, published R:R choices kept", n)
    with get_context("fork").Pool(4) as p:
        x = p.map(extra, sorted(CACHE.glob("BINANCE*.npz")))
    pb = pd.Series({a["ds"]: a["pbo"] for a, _ in x}).dropna()
    T.append(f"## Probability of backtest overfitting\n\n{len(pb)} datasets, mean {pb.mean():.3f}, median {pb.median():.3f}\n")
    z = pd.DataFrame(sum((s for _, s in x), [])).groupby("rth").sum()
    w("US stock contracts, trades entered inside / outside US regular hours (5m-30m)", pd.DataFrame({"regular hours": z.index, "trades": z.n.values, "gross R": (z.price / z.n).values, "cost R": (z.cost / z.n).values}))
    w("Data quality by class (medians)", pd.read_pickle(CACHE / "quality.pkl").groupby("cls").median(numeric_only=True).rename_axis("class"), "{:.4g}")
    pd.read_pickle(CACHE / "quality.pkl").to_csv(OUT / "data_quality_per_symbol.csv", index=False, float_format="%.6g")
    w("Independent price check", pd.read_pickle(CACHE / "match.pkl"), "{:.4g}")
    (OUT / "tables.md").write_text("# Diagnostic tables\n\nGenerated by `scripts/diagnostics/tables.py`. External (Binance) data, not Vest prices.\n\n" + "\n".join(T))
