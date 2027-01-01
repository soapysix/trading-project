"""What the twelve systems share: candles, regime, bias, and the contract of a system. No trading rule lives here.

Everything at index i is known at the close of 5-second candle i: 15-second and 1-minute values come from candles already completed then.
Windows are finite (at most WINDOW candles), so the live service and the backtest see the same values.

A system supplies  entries(f, p) -> [(i, stop, target, invalid)]  and  exits(f, p) -> bool array (or None), both written for longs only.
f is a View; for shorts it holds negated prices, swapped buy/sell volume and swapped trend labels.
  stop     price of its own stop-loss        target   price of its own take-profit
  invalid  a 5-second close below this price ends the trade (or None)"""
from __future__ import annotations

import importlib
import json
from dataclasses import dataclass
from datetime import datetime, time as dtime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Callable
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from ..scalper.data import STEP
from ..scalper.engine import ema

ORDER = ["momentum_burst", "breakout_retest", "range_reversal", "liquidity_sweep", "vwap_reclaim", "order_flow_absorption", "trend_pullback",
         "volatility_squeeze", "micro_reversal", "opening_range", "momentum_exhaustion", "fib_pullback"]
DIR = Path(__file__).parent / "systems"
WINDOW = 2400                                                       # 200 minutes of 5-second candles
WARMUP = 1680                                                       # 140 minutes: the regime needs 134 completed minutes
REGIMES = ("trend_up", "trend_down", "range", "high_vol", "mixed", "unknown")
OPENS = (("London", "Europe/London", dtime(8, 0)), ("New York", "America/New_York", dtime(9, 30)))


# ------------------------------------------------------------ causal helpers
def roll(x, n, how):
    return getattr(pd.Series(x).rolling(n), how)().to_numpy()


def lag(x, k=1):
    return np.r_[np.full(k, np.nan), np.asarray(x, float)[:-k]]


def prior(x, n, how):
    """Over the n candles strictly before i."""
    return lag(roll(x, n, how))


def group(c, k):
    """Completed candles of k five-second candles, aligned to the clock. `end` is the closing time."""
    g = c["t"] // (k * STEP)
    first = np.r_[0, np.flatnonzero(np.diff(g)) + 1]
    last = np.r_[first[1:], len(g)] - 1
    full = (last - first) == k - 1
    return dict(o=c["o"][first[full]], h=np.maximum.reduceat(c["h"], first)[full], l=np.minimum.reduceat(c["l"], first)[full], c=c["c"][last[full]], end=c["t"][last[full]] + STEP)


def true_range(x):
    pc = np.r_[x["c"][0], x["c"][:-1]]
    return np.maximum(x["h"], pc) - np.minimum(x["l"], pc)


def regime_1m(m):
    """Per completed 1-minute candle. High volatility first (ATR14 at least 1.8 times its two-hour median), then direction by the
    efficiency ratio over 20 minutes: net move / sum of moves. 0.35 or more is a trend, 0.20 or less a range, in between mixed."""
    atr = roll(true_range(m), 14, "mean")
    med = roll(atr, 120, "median")
    d = np.abs(np.diff(m["c"], prepend=m["c"][0]))
    net = m["c"] - lag(m["c"], 20)
    with np.errstate(all="ignore"):
        er = np.abs(net) / roll(d, 20, "sum")
        out = np.where(er >= 0.35, np.where(net > 0, 0, 1), np.where(er <= 0.20, 2, 4))
        out = np.where(atr >= 1.8 * med, 3, out)
    return np.where(np.isfinite(med) & np.isfinite(er), out, 5), atr


class Context:
    """One market, 5-second candles on a full grid: dict t,o,h,l,c,n plus real aggressor volume buy, sell and pv."""

    def __init__(self, c):
        self.c, self.n = c, len(c["t"])
        close = c["t"] + STEP
        m, q = group(c, 12), group(c, 3)
        pick = lambda x, end, fill=np.nan: (lambda k: np.where(k >= 0, np.asarray(x)[np.maximum(k, 0)], fill))(np.searchsorted(end, close, "right") - 1) if len(end) else np.full(self.n, fill)
        reg, atr = regime_1m(m) if len(m["c"]) else (np.array([5]), np.array([np.nan]))
        self.regime = pick(reg, m["end"], 5).astype(int)
        self.a = pick(atr, m["end"])
        e9, e21 = ema(q["c"], 9), ema(q["c"], 21)
        up = np.r_[False, (e9[1:] > e21[1:]) & (e9[1:] > e9[:-1]) & (e21[1:] > e21[:-1])]
        dn = np.r_[False, (e9[1:] < e21[1:]) & (e9[1:] < e9[:-1]) & (e21[1:] < e21[:-1])]
        self.bias = pick(up.astype(int) - dn.astype(int), q["end"], 0).astype(int)
        self.e9, self.e21 = pick(e9, q["end"]), pick(e21, q["end"])
        sma, sd, tr15 = roll(q["c"], 20, "mean"), roll(q["c"], 20, "std"), roll(true_range(q), 20, "mean")
        self.mid, self.sd = pick(sma, q["end"]), pick(sd, q["end"])
        squeezed = (2 * sd < 1.5 * tr15).astype(float)
        self.squeezed = pick(roll(squeezed, 8, "sum"), q["end"], 0.0)  # of the last eight 15s candles: Bollinger bands inside Keltner channel
        v = c["buy"] + c["sell"]
        with np.errstate(all="ignore"):
            self.vwap = roll(c["pv"], 1440, "sum") / roll(v, 1440, "sum")
        self.vsd = roll(c["c"] - self.vwap, 360, "std")
        self.ready = (self.regime != 5) & np.isfinite(self.a) & (self.a > 0)
        self.opens = self._opens()

    def _opens(self):
        """[(name, index of the first candle at or after the open)] on weekdays."""
        t0, t1 = (datetime.fromtimestamp(self.c["t"][k] / 1000, timezone.utc) for k in (0, -1))
        out, d = [], t0.date() - timedelta(days=1)
        while d <= t1.date() + timedelta(days=1):
            for name, tz, at in OPENS:
                ms = int(datetime.combine(d, at, ZoneInfo(tz)).timestamp() * 1000)
                if d.weekday() < 5 and self.c["t"][0] <= ms <= self.c["t"][-1]:
                    out.append((name, int((ms - self.c["t"][0]) // STEP)))
            d += timedelta(days=1)
        return out

    def view(self, side):
        c, s = self.c, side
        x = SimpleNamespace(n=self.n, t=c["t"], trades=c["n"], a=self.a, sd=self.sd, vsd=self.vsd, squeezed=self.squeezed, opens=self.opens, side=side, v=c["buy"] + c["sell"])
        x.o, x.c = s * c["o"], s * c["c"]
        x.h, x.l = (c["h"], c["l"]) if s > 0 else (-c["l"], -c["h"])
        x.buy, x.sell = (c["buy"], c["sell"]) if s > 0 else (c["sell"], c["buy"])
        x.e9, x.e21, x.mid, x.vwap, x.bias = s * self.e9, s * self.e21, s * self.mid, s * self.vwap, s * self.bias
        x.regime = self.regime if s > 0 else np.array([1, 0, 2, 3, 4, 5])[self.regime]
        return x


# ------------------------------------------------------------ systems
@dataclass
class System:
    name: str
    entries: Callable
    exits: Callable | None
    config: dict


@dataclass(frozen=True)
class Signal:
    time: int
    side: int
    stop: float
    target: float
    invalid: float | None
    close: float
    regime: str


def load(name) -> System:
    m = importlib.import_module(f"vestbot.scalpers.systems.{name}.strategy")
    return System(name, m.entries, getattr(m, "exits", None), json.loads((DIR / name / "config.json").read_text()))


def load_all():
    return {n: load(n) for n in ORDER}


def signals(s: System, ctx: Context, views=None, only_last=False):
    """(signals in time order, {side: times at which the system's own exit rule fires})."""
    g, out, rule = s.config, [], {}
    allowed = [REGIMES.index(r) for r in g["regimes"]]
    for side in (1, -1):
        f = views[side] if views else ctx.view(side)
        with np.errstate(all="ignore"):
            x = s.exits(f, g["params"]) if s.exits else None
            rule[side] = f.t[np.flatnonzero(x)] + STEP if x is not None else np.empty(0, "int64")
            seen = set()
            for i, stop, target, invalid in s.entries(f, g["params"]):
                i = int(i)
                if only_last and i != f.n - 1 or i in seen or not ctx.ready[i] or f.regime[i] not in allowed or f.trades[i] == 0:
                    continue
                if g["bias"] is not None and f.bias[i] < g["bias"]:  # 1: with the 15-second bias, 0: not against it
                    continue
                if not (np.isfinite(stop) and np.isfinite(target) and stop < f.c[i] < target):
                    continue
                seen.add(i)
                out.append(Signal(int(f.t[i] + STEP), side, float(side * stop), float(side * target), float(side * invalid) if invalid is not None else None, float(side * f.c[i]),
                                  REGIMES[ctx.regime[i]]))
    return sorted(out, key=lambda q: (q.time, -q.side)), rule
