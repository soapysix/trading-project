"""Step 3: controlled experiments on the DEVELOPMENT data only (first 80% of each dataset). Settings are fixed in advance; none is selected.
The already-seen last 20% is used only to take apart results that were published before this study (`attr_oos`, `sens`)."""
import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from common import CACHE, COLS, DS, RR, cost_vec
from verify import FEES
from vestbot.core import TF_MINUTES

PUB = pd.read_pickle(CACHE / "published.pkl")
HOR = [1, 2, 4, 8, 16, 32, 64]
C = {c: i for i, c in enumerate(COLS)}
Z = np.zeros(4)
NREP = 5


def summ(m):
    if not len(m):
        return dict(n=0)
    x = m[:, 1:11].mean(0)
    r = m[:, C["reason"]]
    return dict(n=len(m), **dict(zip(COLS[1:11], x)), sd=m[:, 1].std(), win=(m[:, 1] > 0).mean(), p_target=(r == 1).mean(), p_stop=((r == 0) | (r == 3)).mean(),
                p_ambig=(r == 3).mean(), p_time=(r == 2).mean())


def events(d, bar, sg, stop, end):
    """Forward and prior moves in ATR, signed by trade direction, and the path after the stop."""
    ok = (bar + 1 + HOR[-1] < end) & (bar >= HOR[-1])
    b, s, st = bar[ok], sg[ok], stop[ok]
    out = dict(ne=len(b))
    if not len(b):
        return out
    a = d.atr[b]
    for h in HOR:
        out[f"f{h}"] = np.mean(s * (d.c[b + h] - d.o[b + 1]) / a)
        out[f"p{h}"] = np.mean(s * (d.c[b] - d.c[b - h]) / a)
    out["f64sd"] = np.std(s * (d.c[b + 64] - d.o[b + 1]) / a)
    # excursions over 32 bars, and stopped trades that still reach +2R within 64 bars of entry
    w = np.lib.stride_tricks.sliding_window_view
    H, Lw = w(d.h, 64)[b + 1], w(d.l, 64)[b + 1]
    e = d.o[b + 1][:, None]
    s2 = s[:, None]
    up = np.where(s2 > 0, H - e, e - Lw)
    dn = np.where(s2 > 0, e - Lw, H - e)
    risk = (s * (d.o[b + 1] - st))[:, None]
    good = risk[:, 0] > 0
    up, dn, risk = up[good], dn[good], risk[good]
    out["mfe32"], out["mae32"] = (up[:, :32].max(1) / a[good]).mean(), (dn[:, :32].max(1) / a[good]).mean()
    out["stop_atr"] = np.mean(risk[:, 0] / a[good])
    hs, ht = dn >= risk, up >= 2 * risk
    js = np.where(hs.any(1), hs.argmax(1), 99)
    jt = np.where(ht.any(1), ht.argmax(1), 99)
    stopped = (js < 99) & (js <= jt)
    out["stopped64"], out["stopped_then_2R"] = stopped.mean(), (stopped & (jt < 99)).sum() / max(stopped.sum(), 1)
    return out


def job(f):
    d = DS(f)
    tfm = TF_MINUTES[d.tf]
    k = cost_vec(FEES[d.symbol], tfm)
    a, dev = int(d.n * .6), int(d.n * .8)
    rng = np.random.default_rng(sum(map(ord, d.symbol + d.tf)) * 7919)
    pub = PUB[(PUB.symbol == d.symbol) & (PUB.tf == d.tf)].set_index("setup")
    rows = []
    add = lambda s, exp, src, q: rows.append(dict(symbol=d.symbol, tf=d.tf, setup=s, exp=exp, src=src, **q))
    for s in d.keys:
        S = d.sig(s)
        if "|" in s:
            add(s, "events", "setup", events(d, *S, dev))
            add(s, "rr2", "setup", summ(d.sim(*S, 2, k, 0, dev)))
            continue
        p = pub.loc[s]
        n_all = d.z[s + "::i"]
        add(s, "counts", "setup", dict(n=len(S[0]), tight=int((n_all[:, 2] == 2).sum()), wide=int((n_all[:, 2] == 3).sum()), bars=d.n))
        if len(d.sig(s, False)[0]):
            add(s, "events", "rejected", events(d, *d.sig(s, False), dev))
        if p.verdict == "INSUFFICIENT":
            add(s, "events_small", "setup", events(d, *S, dev))
            add(s, "rr2_small", "setup", summ(d.sim(*S, 2, k, 0, dev)))
            continue
        # published choice, taken apart
        add(s, "attr_dev", "setup", summ(d.sim(*S, p.rr, k, 0, dev)))
        add(s, "attr_oos", "setup", summ(d.sim(*S, p.rr, k, dev, d.n)))
        for mult in (0, .25, .5, 1, 1.5, 2, 3):
            for seg, x, y in (("val", a, dev), ("oos", dev, d.n), ("train", 0, a)):
                add(s, f"sens_{seg}_{mult}", "setup", summ(d.sim(*S, p.rr, k * mult, x, y)))
        srcs = [("setup", S)] + [(f"random{i}", d.shuffle(*S, rng)) for i in range(NREP)]
        for src, (b, g, st) in srcs:
            add(s, "events", src, events(d, b, g, st, dev))
            go = lambda exp, rr, stp=st, kk=k, **kw: add(s, exp, src, summ(d.sim(b, g, stp, rr, kk, 0, dev, **kw)))
            for rr in (1, 2, 3):
                go(f"rr{rr}", rr)
            go("nocost_rr2", 2, kk=Z)
            for q in (1, 2, 4, 8):
                go(f"delay{q}", 2, delay=q)
            for m in (.5, 1.5, 2., 3.):
                go(f"stop x{m:g}", 2, stp=d.c[b] - m * (d.c[b] - st))
            for h in (8, 32):
                go(f"hold {h} bars", 1e6, maxbars=h)
            go("breakeven at 1R", 2, be=1.)
            go("trail 2 ATR", 1e6, trail=2.)
            go("trail 4 ATR", 1e6, trail=4.)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    fs = sorted(CACHE.glob("BINANCE*.npz"), key=lambda f: -f.stat().st_size)
    with get_context("fork").Pool(4) as p:
        pd.concat(p.imap_unordered(job, fs), ignore_index=True).to_pickle(CACHE / "exp.pkl")
