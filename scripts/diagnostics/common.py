"""Shared helpers for the diagnostic study (docs/reports/<date>/diagnostics). Nothing here changes a strategy rule."""
import ctypes
import subprocess
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
CACHE = Path(tempfile.gettempdir()) / "vestbot_diag"        # derived, rebuildable
CACHE.mkdir(exist_ok=True)
RR = np.arange(19) * 0.25 + 0.5
COLS = ["sig", "net", "price", "spread", "slip", "comm", "fund", "gross_r", "gross_atr", "unit_bps", "bars", "reason"]
D, I = np.ctypeslib.ndpointer(np.float64, flags="C"), np.ctypeslib.ndpointer(np.int32, flags="C")


def lib():
    so = CACHE / "engine.so"
    src = HERE / "engine.c"
    if not so.exists() or so.stat().st_mtime < src.stat().st_mtime:
        subprocess.run(["cc", "-O2", "-shared", "-fPIC", "-o", str(so), str(src), "-lm"], check=True)
    L = ctypes.CDLL(str(so))
    i, d = ctypes.c_int, ctypes.c_double
    L.sim.argtypes = [i, D, D, D, D, D, i, I, I, D, d, i, i, D, i, d, d, i, i, D]
    L.pipeline.argtypes = [i, D, D, D, D, i, I, I, D, D, i, D]
    L.pipeline.restype = None
    return L


L = lib()


def cost_vec(c, tf_min, mult=1.0):
    return np.array([c["commission_bps"] / 1e4, c["spread_bps"] / 2e4, c["slippage_bps"] / 1e4, c["funding_bps_per_8h"] / 1e4 * tf_min / 480]) * mult


class DS:
    """One cached dataset: candles, ATR and the raw signals of every distinct setup."""

    def __init__(self, path):
        z = np.load(path, allow_pickle=False)
        self.symbol, self.tf = path.stem.rsplit("_", 1)
        self.o, self.h, self.l, self.c, self.v, self.atr, self.t = (z[k] for k in ("o", "h", "l", "c", "v", "atr", "t"))
        self.n, self.z = len(self.o), z
        self.keys = sorted({k.split("::")[0] for k in z.files if "::" in k})

    def sig(self, key, kept=True):
        a = self.z[key + "::i"]              # bar, sign, flag (0 kept, 1 warm-up, 2 stop too tight, 3 stop too wide)
        m = (a[:, 2] == 0) if kept else (a[:, 2] >= 2)
        return a[m, 0].astype(np.int32).copy(), a[m, 1].astype(np.int32).copy(), self.z[key + "::s"][m].copy()

    def sim(self, bar, sg, stop, rr, k, start=0, end=None, delay=0, be=0., trail=0., maxbars=0, onepos=1):
        out = np.empty((len(bar) + 1, 12))
        m = L.sim(self.n, self.o, self.h, self.l, self.c, self.atr, len(bar), bar, sg, stop, float(rr), start, self.n if end is None else end,
                  k, delay, be, trail, maxbars, onepos, out)
        return out[:m]

    def pipeline(self, bar, sg, stop, k, min_sample=100):
        out = np.empty(6 * 19 + 6)
        L.pipeline(self.n, self.o, self.h, self.l, self.c, len(bar), bar, sg, stop, k, min_sample, out)
        q = int(out[114])
        g = lambda s: (out[s * 38 + q], out[s * 38 + 19 + q]) if q >= 0 else (out[s * 38:s * 38 + 19].max(), np.nan)
        (tn, te), (vn, ve), (on, oe) = g(0), g(1), g(2)
        return dict(q=q, train_n=tn, train=te, val_n=vn, val=ve, oos_n=on, oos=oe, oos_sd=out[115], wf_n=out[116], wf=out[117], wfpos=out[118])

    def shuffle(self, bar, sg, stop, rng, days=5):
        """Control entries: same direction, stop size in ATR and hour of day, but 1..`days` days LATER.
        Never earlier: a signal is caused by the move before it, so an earlier entry in the same direction would profit from that
        move with hindsight. Bars whose ATR is under a quarter of the signal's (dead market) are not used."""
        hr = (self.t // 3600) % 24
        if not hasattr(self, "_pos"):
            self._order = np.argsort(hr, kind="stable")
            self._pos = np.argsort(self._order, kind="stable")
            self._hi = np.searchsorted(hr[self._order], np.arange(24), "right")
            self._per = max(1, int(round(3600 / np.median(np.diff(self.t)))))      # bars per hour of day
        nb = np.full(len(bar), -1, dtype=np.int64)
        for _ in range(8):
            todo = np.flatnonzero(nb < 0)
            if not len(todo):
                break
            p = self._pos[bar[todo]] + rng.integers(self._per, days * self._per + 1, len(todo))
            ok = p < self._hi[hr[bar[todo]]]
            c = self._order[np.where(ok, p, 0)]
            ok &= self.atr[c] >= .25 * self.atr[bar[todo]]
            nb[todo[ok]] = c[ok]
        k = nb >= 0
        nb, g, x = nb[k], sg[k], np.abs(self.c[bar[k]] - stop[k]) / self.atr[bar[k]]
        ns = self.c[nb] - g * x * self.atr[nb]
        s = np.argsort(nb, kind="stable")
        return nb[s].astype(np.int32), g[s].copy(), ns[s]


def verdict(r, seg_min=30):
    """Vectorised copy of research.evaluate_setup's rules. r: DataFrame of pipeline rows; adds t, p, verdict."""
    r = r.copy()
    r["t"] = r.oos / (r.oos_sd / np.sqrt(r.oos_n))
    bad = (r.q < 0) | (r.val_n < seg_min) | (r.oos_n < seg_min)
    r["verdict"] = np.select([bad, r.train <= 0, (r.val <= 0) | (r.oos <= 0), (r.wf_n >= 30) & (r.wf <= 0), ~(r.t >= 2)],
                             ["INSUFFICIENT", "no edge in training", "fails out of sample", "fails walk-forward", "WEAK"], "CANDIDATE")
    from math import erfc, sqrt
    r["p"] = [0.5 * erfc(x / sqrt(2)) if not b and np.isfinite(x) else np.nan for x, b in zip(r.t, bad)]
    return r


def bh(p, q=0.10):
    p = np.asarray(p, float)
    ok = np.flatnonzero(np.isfinite(p))
    s = ok[np.argsort(p[ok])]
    below = np.flatnonzero(p[s] <= q * np.arange(1, len(s) + 1) / len(s))
    out = np.zeros(len(p), bool)
    if below.size:
        out[s[:below[-1] + 1]] = True
    return out
