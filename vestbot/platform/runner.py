"""Runs all systems in parallel over the markets, in one of two strictly separate modes.

development   data/ only, up to 2026-11-30. This history is retired: its results describe the systems, they confirm nothing.
prospective   candles after 2026-11-30 in data/prospective/. Refused unless the frozen rules are unchanged (platform/freeze.py).
"""
from __future__ import annotations

import json
import time
import traceback
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

from ..config import ROOT, Config
from ..data import load_csv, resample
from ..registry import FeeBook, load_data_registry
from . import flow
from .base import SYSTEMS, Frame, frame_of, load_all, simulate

CUTOFF = pd.Timestamp("2026-12-01", tz="UTC")        # first unseen candle
WARMUP = pd.Timestamp("2026-08-01", tz="UTC")        # prospective runs start their indicators here, always at the same place
DATA = ROOT / "data"


class Markets:
    def __init__(self, mode: str, data=DATA):
        assert mode in ("development", "prospective")
        self.mode, self.dir = mode, Path(data)
        cfg = Config.load(ROOT / "config" / "research.json")
        reg, fees, inst = load_data_registry(), FeeBook(), cfg.instruments()
        self.names = [s for s in cfg.symbols if (self.dir / f"{s}_5m.csv").exists()]
        self.costs = {s: fees.costs(reg[s]["vest_symbol"]) for s in cfg.symbols}
        self.inst = {s: inst[reg[s]["vest_symbol"]] for s in cfg.symbols}
        self.classes = {reg[s]["classification"] for s in self.names}
        self._c = {}

    def base(self, m) -> pd.DataFrame:
        if m not in self._c:
            df = load_csv(self.dir / f"{m}_5m.csv")
            df = df[df.index < CUTOFF]
            if self.mode == "prospective":
                df = df[df.index >= WARMUP]
                f = self.dir / "prospective" / f"{m}_5m.csv"
                if f.exists():
                    new = load_csv(f)
                    df = pd.concat([df, new[new.index >= CUTOFF]])
            i = self.inst[m]
            self._c[m] = df[i.open_mask(df.index)] if i.trading_hours is not None else df
        return self._c[m]

    def get(self, m, tf):
        """Only complete candles: a higher-timeframe bar is used once its last 5-minute candle is inside the data."""
        b = self.base(m)
        if tf == "5m":
            return b
        r = resample(b, tf)
        return r[r.index + pd.Timedelta(tf.replace("m", "min")) <= b.index[-1] + pd.Timedelta(minutes=5)]

    def flow(self, m):
        dirs = [self.dir / "flow"] + ([self.dir / "prospective" / "flow"] if self.mode == "prospective" else [])
        f = flow.load(m.replace("BINANCE-", ""), *dirs)
        return f if f is None or self.mode == "prospective" else f[f.index < CUTOFF]


_M: Markets | None = None


def _keep(rows):
    return rows if _M.mode == "development" else [r for r in rows if r["signal_time"] >= CUTOFF]


def _market_job(m):
    out, err, info, sysms = [], [], [], load_all()
    frames = {}
    for name, s in sysms.items():
        if not s.config["enabled"] or s.name == "stat_arb":
            continue
        ms = s.config["filters"]["markets"]
        if ms != "all" and m not in ms:
            continue
        for tf in s.config["timeframes"]:
            try:
                partner = s.config.get("partners", {}).get(m)
                key = (tf, partner, "flow" in s.needs)
                if key not in frames:
                    df, q, f = _M.get(m, tf), None, None
                    if partner:
                        q = _M.get(partner, tf).reindex(df.index)
                    if "flow" in s.needs:
                        f = _M.flow(m)
                        if f is None:
                            info.append((name, m, tf, "no trade-level data"))
                            continue
                        df = df[df.index.isin(f.index)]            # a bar without trade data is left out, never filled in
                        f = f.reindex(df.index)
                    frames[key] = Frame(m, tf, df, q, f)
                fr = frames[key]
                info.append((name, m, tf, fr.n))
                with np.errstate(all="ignore"):
                    for e in s.active_entries():
                        out += simulate(s, e, fr, _M.costs[m])
            except Exception:                      # one system failing must not stop the others
                err.append((name, m, tf, traceback.format_exc(limit=4)))
    return _keep(out), err, info


def _pairs_job(only):
    from ..systems.stat_arb.strategy import run_pairs
    s = load_all()["stat_arb"]
    if not s.config["enabled"]:
        return [], [], []
    try:
        need = {m for p in s.config["pairs"] for m in p} | {m for g in s.config["groups"].values() for m in g}
        with np.errstate(all="ignore"):
            rows, sync = run_pairs({m: _M.get(m, "1h") for m in need if m in _M.names}, s.config, _M.costs, only)
        return _keep(rows), [], [("stat_arb", x["pair"], "1h", f"{x['bars']} bars, {x['synchronized']:.1%} synchronized") for x in sync] if "pairs_trading" in only else []
    except Exception:
        return [], [("stat_arb", "-", "1h", traceback.format_exc(limit=4))], []


def _job(a):
    return _pairs_job(a[1]) if a[0] == "pairs" else _market_job(a[1])


def run(mode="development", workers=4, markets=None, data=DATA, log=print):
    """Returns (trades, errors, coverage). Nothing is written here."""
    global _M
    if mode == "prospective":
        from .freeze import require_frozen
        require_frozen()
    _M = Markets(mode, data)
    ms = [m for m in _M.names if markets is None or m in markets]
    t0 = time.time()
    jobs = [("market", m) for m in sorted(ms, key=lambda m: -(Path(data) / f"{m}_5m.csv").stat().st_size)]
    if markets is None:
        jobs = [("pairs", (r,)) for r in ("pairs_trading", "cointegration", "zscore_spread", "spread_reversion")] + [("pairs", ("correlation_divergence", "relative_value"))] + jobs
    rows, errs, info = [], [], []
    with get_context("fork").Pool(workers) as pool:
        for a, b, c in pool.imap_unordered(_job, jobs):
            rows += a
            errs += b
            info += c
    log(f"{mode}: {len(ms)} markets, {len(rows)} trades, {len(errs)} errors, {time.time() - t0:.0f}s")
    return frame_of(rows), errs, sorted(info, key=str)
