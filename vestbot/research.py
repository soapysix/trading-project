"""Real-data validation pipeline: every implemented setup x instrument x timeframe.

Selection protocol (fixed before looking at results):
* chronological split 60% train / 20% validation / 20% out-of-sample (OOS);
* the reward:risk target is chosen on TRAIN only (best expectancy with enough trades);
* validation and OOS are each evaluated once at that choice; OOS is the headline number;
* walk-forward re-chooses the target on rolling windows and trades the next unseen window;
* `oos_best_rr` (the target that happened to do best on OOS) is reported for
  description only: it is picked with hindsight and is biased upward.
"""
from __future__ import annotations

import json
import math
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

from . import backtest as bt
from .backtest import Costs, RR_GRID
from .data import regimes, resample
from .importer import import_csv
from .strategies import REGISTRY, detect

SEG_MIN = 30          # minimum trades in validation and in OOS
WF_MIN = 30


class FastSim:
    """R-multiples only, for sweeps. Same rules as backtest.simulate (tests assert
    equality); exits are memoised per (signal, target) and shared by all segments."""

    def __init__(self, df, sig, costs: Costs, tf: str):
        self.o, self.h, self.l, self.c, _, self.nh, self.nl = bt._prep(df)
        self.n, self.costs = len(df), costs
        self.bar = np.array([s.bar for s in sig], dtype=np.int64)
        self.sg = [s.direction.sign for s in sig]
        self.stop = [s.stop for s in sig]
        self.fund = costs.funding_bps_per_8h / 1e4 * bt.TF_MINUTES[tf] / 480
        self.js: dict = {}
        self.ex: dict = {}

    def _exit(self, k, rr, fill, dist):
        """(exit bar, price) ignoring the segment end; bar == n when never hit."""
        key = (k, rr)
        if key in self.ex:
            return self.ex[key]
        n, i, sg, stop = self.n, int(self.bar[k]) + 1, self.sg[k], self.stop[k]
        lo, hi = (self.l, self.nh) if sg > 0 else (self.nh, self.l)
        js = self.js.get(k)
        if js is None:
            js = self.js[k] = bt._first_le(lo, sg * stop, i, n)
        target = fill + sg * rr * dist
        jt = bt._first_le(hi, -sg * target, i, min(js + 1, n))
        if js < n and js <= jt:
            o = self.o[js]
            res = (js, float(o) if sg * o < sg * stop else stop)
        elif jt < n:
            res = (jt, target)
        else:
            res = (n, 0.0)
        self.ex[key] = res
        return res

    def r(self, rr, start, end) -> list[float]:
        out, k, m, costs, comm = [], int(np.searchsorted(self.bar, start)), len(self.bar), self.costs, self.costs.commission_bps / 1e4
        while k < m:
            i = int(self.bar[k]) + 1
            if i >= end:
                break
            sg, o = self.sg[k], float(self.o[i])
            half = costs.half(o)
            fill = o + sg * half
            dist = sg * (fill - self.stop[k])
            if dist <= 0:
                k += 1
                continue
            j, px = self._exit(k, rr, fill, dist)
            if j >= end:
                j, px = end - 1, float(self.c[end - 1])
            pnl = sg * (px - sg * costs.half(px) - fill) - comm * (abs(fill) + abs(px)) - self.fund * abs(fill) * (j - i + 1)
            out.append(pnl / (dist + comm * 2 * abs(fill) + half))
            k = max(k + 1, int(np.searchsorted(self.bar, j)))      # next signal at or after the exit bar
        return out


def _seg_stats(r):
    return dict(n=len(r), exp=float(np.mean(r)) if len(r) else np.nan)


def _walk_forward(fs: FastSim, train_bars: int, test_bars: int):
    trades, windows, s = [], [], 0
    while s + train_bars + test_bars <= fs.n:
        a, b = s + train_bars, s + train_bars + test_bars
        st = {rr: _seg_stats(fs.r(rr, s, a)) for rr in RR_GRID}
        ok = {k: v["exp"] for k, v in st.items() if v["n"] >= WF_MIN}
        w = fs.r(max(ok, key=ok.get), a, b) if ok else []
        windows.append(float(np.sum(w)))
        trades += w
        s += test_bars
    return trades, windows


def evaluate_setup(key, df, symbol, tf, costs: Costs, min_sample: int, reg, cache=None) -> dict:
    with np.errstate(all="ignore"):
        sig = detect(key, df, symbol, tf, cache=cache)
    n = len(df)
    a, b = int(n * 0.6), int(n * 0.8)
    segs = {"train": (0, a), "validation": (a, b), "oos": (b, n)}
    sim = lambda rr, s, e: bt.simulate(df, sig, rr, costs, tf, None, s, e, reg, presorted=True)
    fs = FastSim(df, sig, costs, tf)
    sweep = []
    table = {name: {} for name in segs}
    for name, (s, e) in segs.items():
        for rr in RR_GRID:
            st = _seg_stats(fs.r(rr, s, e))
            table[name][rr] = st
            sweep.append(dict(symbol=symbol, tf=tf, setup=key, segment=name, rr=rr, trades=st["n"], expectancy_r=st["exp"]))
    s_ = REGISTRY[key]
    row = dict(symbol=symbol, tf=tf, setup=key, family=s_.family, group=s_.group, experimental=s_.experimental,
               bars=n, signals=len(sig), train_n=max((v["n"] for v in table["train"].values()), default=0))
    ok = {rr: v for rr, v in table["train"].items() if v["n"] >= min_sample}
    extra = dict(breakdown=[], daily=None)
    if not ok:
        row.update(verdict="INSUFFICIENT DATA", chosen_rr=None)
        return dict(row=row, sweep=sweep, **extra)
    rr = max(ok, key=lambda k: ok[k]["exp"])
    tr, va = table["train"][rr], table["validation"][rr]
    oos_trades = sim(rr, b, n)
    val_trades = sim(rr, a, b)
    m = bt.metrics(oos_trades, SEG_MIN)
    r = np.array([t.r for t in oos_trades]) if oos_trades else np.array([])
    tstat = float(r.mean() / (r.std(ddof=1) / math.sqrt(len(r)))) if len(r) > 2 and r.std(ddof=1) > 0 else np.nan
    # walk-forward: 40% train window, 10% test window -> 6 unseen windows
    wf_r, wf_windows = _walk_forward(fs, int(n * 0.4), int(n * 0.1))
    wst = _seg_stats(wf_r)
    best_oos = {k: v for k, v in table["oos"].items() if v["n"] >= SEG_MIN}
    obr = max(best_oos, key=lambda k: best_oos[k]["exp"]) if best_oos else None
    row.update(chosen_rr=rr, train_n=tr["n"], train_exp_r=tr["exp"], val_n=va["n"], val_exp_r=va["exp"],
               oos_n=m["trades"], oos_exp_r=m.get("expectancy_r"), oos_gross_exp_r=float(np.mean([t.gross_r for t in oos_trades])) if oos_trades else np.nan,
               oos_win_rate=m.get("win_rate"), oos_profit_factor=m.get("profit_factor"), oos_max_dd_r=m.get("max_drawdown_r"),
               oos_sharpe=m.get("sharpe"), oos_sortino=m.get("sortino"), oos_tstat=tstat,
               oos_max_consec_losses=m.get("max_consecutive_losses"), oos_trades_per_day=m.get("trades_per_day"),
               wf_n=wst["n"], wf_exp_r=wst["exp"], wf_windows_positive=sum(1 for w in wf_windows if w > 0),
               wf_windows=len(wf_windows), oos_best_rr=obr, oos_best_rr_exp_r=best_oos[obr]["exp"] if obr else np.nan)
    if va["n"] < SEG_MIN or m["trades"] < SEG_MIN:
        v = "INSUFFICIENT DATA"
    elif tr["exp"] <= 0:
        v = "REJECTED: no edge in training"
    elif va["exp"] <= 0 or m["expectancy_r"] <= 0:
        v = "REJECTED: fails out of sample"
    elif wst["n"] >= WF_MIN and wst["exp"] <= 0:
        v = "REJECTED: fails walk-forward"
    elif not tstat >= 2.0:
        v = "WEAK: positive but not distinguishable from zero"
    else:
        v = "CANDIDATE"
    row["verdict"] = v
    unseen = val_trades + oos_trades
    for attr in ("session", "regime", "direction"):
        for k, st in bt.breakdown(unseen, attr).items():
            extra["breakdown"].append(dict(symbol=symbol, tf=tf, setup=key, family=s_.family, by=attr, value=k, **st))
    if oos_trades:
        d = pd.Series(r, index=pd.DatetimeIndex([t.exit_time for t in oos_trades])).resample("1D").sum()
        extra["daily"] = d
    return dict(row=row, sweep=sweep, **extra)


_HOURS: dict = {}   # {symbol: Instrument} schedule to trim proxies to (set by run, inherited by workers)
_DF: dict = {}      # per-worker cache of the last dataset


def _load(path, base_tf, tf, symbol=None):
    if (path, tf) not in _DF:
        df, rep = import_csv(path, base_tf)
        if not rep.ok:
            raise ValueError(f"{path}: {rep.errors}")
        inst = _HOURS.get(symbol)
        if inst is not None:             # drop candles printed while the Vest market is locked
            df = df[inst.open_mask(df.index)]
        df = resample(df, tf) if tf != base_tf else df
        _DF.clear()
        _DF[(path, tf)] = (df, regimes(df), {})
    return _DF[(path, tf)]


def _job(args):
    symbol, tf, path, base_tf, costs, min_sample, keys = args
    out = dict(symbol=symbol, tf=tf, rows=[], sweep=[], breakdown=[], daily={}, data=None, error=None)
    try:
        df, reg, cache = _load(path, base_tf, tf, symbol)
    except (ValueError, OSError) as e:
        out["error"] = str(e)
        return out
    out["data"] = dict(symbol=symbol, tf=tf, bars=len(df), first=str(df.index[0]), last=str(df.index[-1]),
                       derived_from=base_tf if tf != base_tf else "native")
    for k in keys:
        res = evaluate_setup(k, df, symbol, tf, costs, min_sample, reg, cache)
        out["rows"].append(res["row"])
        out["sweep"] += res["sweep"]
        out["breakdown"] += res["breakdown"]
        if res["daily"] is not None:
            out["daily"][k] = res["daily"]
    return out


def run(datasets: list[tuple], costs, min_sample: int, out_dir, keys=None, workers: int = 4, log=print, hours=None, classification="UNREGISTERED") -> dict:
    """datasets: [(symbol, tf, csv_path, base_tf)]. costs: one Costs, or {symbol: Costs}. Writes CSVs into out_dir and returns the frames."""
    _HOURS.clear()
    _HOURS.update(hours or {})
    keys = keys or [k for k, s in REGISTRY.items() if s.fn]
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cost_of = lambda s: costs[s] if isinstance(costs, dict) else costs
    parts = [keys[i::4] for i in range(4) if keys[i::4]]
    jobs = [(s, tf, str(p), base, cost_of(s), min_sample, part) for s, tf, p, base in datasets for part in parts]
    jobs.sort(key=lambda j: -Path(j[2]).stat().st_size / bt.TF_MINUTES[j[1]])
    rows, sweep, brk, corr, data, daily, errors = [], [], [], [], {}, {}, {}
    with get_context("fork").Pool(workers) as pool:
        for n_done, res in enumerate(pool.imap_unordered(_job, jobs), 1):
            key = (res["symbol"], res["tf"])
            if res["error"]:
                errors[key] = res["error"]
                continue
            rows += res["rows"]
            sweep += res["sweep"]
            brk += res["breakdown"]
            data[key] = res["data"]
            daily.setdefault(key, {}).update(res["daily"])
            if n_done % 10 == 0 or n_done == len(jobs):
                log(f"{n_done}/{len(jobs)} jobs done")
    for key, e in errors.items():
        log(f"NOT TESTED {key}: {e}")
    order = {k: i for i, k in enumerate(keys)}
    rows.sort(key=lambda r: (r["symbol"], bt.TF_MINUTES[r["tf"]], order[r["setup"]]))
    for (sym, tf), dd in sorted(daily.items()):
        d = pd.DataFrame({k: dd[k] for k in keys if k in dd}).fillna(0.0)
        elig = [r["setup"] for r in rows if (r["symbol"], r["tf"]) == (sym, tf) and (r.get("oos_n") or 0) >= SEG_MIN and r["setup"] in d]
        if len(elig) > 1:
            c = d[elig].corr()
            for i, x in enumerate(elig):
                for y in elig[i + 1:]:
                    if np.isfinite(c.loc[x, y]):
                        corr.append(dict(symbol=sym, tf=tf, a=x, b=y, corr=float(c.loc[x, y]), same_group=REGISTRY[x].group == REGISTRY[y].group))
    data = [data[k] for k in sorted(data, key=lambda k: (k[0], bt.TF_MINUTES[k[1]]))]
    frames = dict(results=pd.DataFrame(rows), rr_sweep=pd.DataFrame(sweep), breakdown=pd.DataFrame(brk),
                  datasets=pd.DataFrame(data), correlation=pd.DataFrame(corr))
    for name, f in frames.items():
        f.to_csv(out_dir / f"{name}.csv", index=False)
    (out_dir / "run.json").write_text(json.dumps(dict(classification=classification, costs={k: vars(v) for k, v in costs.items()} if isinstance(costs, dict) else vars(costs), errors=[str(e) for e in errors.values()], min_sample=min_sample, seg_min=SEG_MIN,
                                                      split="60/20/20", rr_grid=RR_GRID, setups=len(keys)), indent=1))
    return frames
