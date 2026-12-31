"""Step 4: could luck alone produce the published near-misses, and would the protocol notice a real edge?
null N   : the whole protocol on randomly timed entries, N times (all tests)
free     : the protocol on the real setups and on random entries with zero costs
planted p: entries whose direction is right about the next 12 bars with probability p (deliberate look-ahead; tests the protocol, not a strategy)
six      : 2000 random versions of each of the six near-misses"""
import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from common import CACHE, DS, bh, cost_vec, verdict
from verify import FEES
from vestbot.core import TF_MINUTES

R = int(sys.argv[1]) if len(sys.argv) > 1 else 40
PUB = pd.read_pickle(CACHE / "published.pkl")
SIX = PUB[PUB.verdict == "CANDIDATE"]


def job(f):
    d = DS(f)
    k = cost_vec(FEES[d.symbol], TF_MINUTES[d.tf])
    rng = np.random.default_rng(sum(map(ord, d.symbol + d.tf)) * 104729)
    rows = []
    add = lambda s, kind, rep, q: rows.append(dict(symbol=d.symbol, tf=d.tf, setup=s, kind=kind, rep=rep, **q))
    suff = set(PUB[(PUB.symbol == d.symbol) & (PUB.tf == d.tf) & (PUB.verdict != "INSUFFICIENT")].setup)
    for s in d.keys:
        if "|" in s:
            continue
        S = d.sig(s)
        if len(S[0]) < 100:
            continue
        add(s, "free", 0, d.pipeline(*S, k * 0))
        for r in range(R):
            add(s, "null", r, d.pipeline(*d.shuffle(*S, rng), k))
        for r in range(max(R // 4, 1)):
            add(s, "null_free", r, d.pipeline(*d.shuffle(*S, rng), k * 0))
    if "trend.donchian" in suff:
        b, g, st = d.shuffle(*d.sig("trend.donchian"), rng)
        ok = b + 13 < d.n
        b, g, st = b[ok], g[ok], st[ok]
        right = np.where(d.c[b + 12] >= d.o[b + 1], 1, -1).astype(np.int32)
        dist = np.abs(d.c[b] - st)
        for p in (.5, .55, .6, .65, .7, .8):
            g2 = np.where(rng.random(len(b)) < p, right, -right).astype(np.int32)
            q = d.pipeline(b, g2, d.c[b] - g2 * dist, k)
            m = d.sim(b, g2, d.c[b] - g2 * dist, 1, k)
            add("planted", f"planted {p:g}", 0, dict(q, gross1=m[:, 7].mean()))
    for _, x in SIX[(SIX.symbol == d.symbol) & (SIX.tf == d.tf)].iterrows():
        S = d.sig(x.setup)
        for r in range(2000):
            add(x.setup, "six", r, d.pipeline(*d.shuffle(*S, rng), k))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    fs = sorted(CACHE.glob("BINANCE*.npz"), key=lambda f: -f.stat().st_size)
    with get_context("fork").Pool(4) as p:
        r = pd.concat(p.imap_unordered(job, fs), ignore_index=True)
    r = verdict(r)
    r["fdr"] = False
    for (kd, rep), g in r[~r.kind.str.startswith("planted") & (r.kind != "six")].groupby(["kind", "rep"]):
        r.loc[g.index, "fdr"] = bh(g.p)
    base = PUB[PUB.verdict != "INSUFFICIENT"].p.to_numpy()
    for kd, g in r[r.kind.str.startswith("planted")].groupby("kind"):
        r.loc[g.index, "fdr"] = bh(np.concatenate([g.p.to_numpy(), base]))[:len(g)]
    r.to_pickle(CACHE / "bias.pkl")
