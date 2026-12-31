"""Common strategy interface.

A *setup* is a long-side detector `fn(bars, params) -> [(bar_index, raw_stop, reason)]`.
`detect()` runs it on the real bars (longs) and on mirrored bars (shorts), applies
the stop buffer / validity checks and optional filters, and returns `Signal`s.

Contract (enforced by tests/test_strategies.py): detectors are causal. Running a
detector on a prefix of the data yields exactly the signals of the full run that
fall inside that prefix, i.e. no look-ahead and no repainting.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np
import pandas as pd

from ..core import Bars, Direction, Signal

COMMON = dict(
    atr_n=14,
    swing=3,              # fractal half-width for swing highs/lows
    stop_buffer_atr=0.1,  # stop is placed this many ATR beyond the structural level
    min_stop_atr=0.25,    # reject stops tighter than this (invalid / noise)
    max_stop_atr=10.0,    # reject stops wider than this
    warmup=60,            # ignore signals before this bar (indicator warm-up)
    sessions=None,        # optional [(start_h, end_h), ...] filter in `session_tz`
    session_tz="UTC",
    pd_filter=False,      # premium/discount: longs only below equilibrium of the dealing range
    disp_atr=1.0,         # displacement candle body >= disp_atr * ATR
    max_age=30,           # bars a zone stays valid waiting for a retest
)


@dataclass
class Setup:
    family: str
    name: str
    group: str
    desc: str
    fn: Callable | None = None
    params: dict = field(default_factory=dict)
    default_rr: float = 2.0
    experimental: bool = False
    status: str = "implemented"   # implemented | not_implemented | unsupported_data | filter
    labels: tuple[str, str] | None = None  # (long label, short label)

    @property
    def key(self) -> str:
        return f"{self.family}.{self.name}"


REGISTRY: dict[str, Setup] = {}


def setup(family, name, group, desc, rr=2.0, experimental=False, labels=None, **params):
    def deco(fn):
        REGISTRY[f"{family}.{name}"] = Setup(family, name, group, desc, fn, params, rr, experimental, "implemented", labels)
        return fn
    return deco


def alias(family, name, source_key, desc=None, **params):
    s = REGISTRY[source_key]
    REGISTRY[f"{family}.{name}"] = Setup(family, name, s.group, desc or s.desc, s.fn, {**s.params, **params},
                                         s.default_rr, s.experimental, "implemented", s.labels)


def stub(family, names, status, desc):
    for name in names:
        REGISTRY[f"{family}.{name}"] = Setup(family, name, f"{family}.{name}", desc, None, {}, 2.0, True, status)


def families() -> list[str]:
    return sorted({s.family for s in REGISTRY.values()})


def resolve(spec: str) -> list[str]:
    """'ict' -> all implemented ict setups; 'ict.fvg' -> that setup."""
    if spec in REGISTRY:
        return [spec]
    keys = [k for k, s in REGISTRY.items() if s.family == spec and s.fn is not None]
    if not keys:
        raise KeyError(f"unknown strategy or family: {spec!r}")
    return keys


def detect(key: str, df: pd.DataFrame, instrument: str = "?", timeframe: str = "?",
           params: dict | None = None, directions=(Direction.LONG, Direction.SHORT),
           cache: dict | None = None) -> list[Signal]:
    """`cache`: optional dict reused across calls ON THE SAME df to share indicators."""
    s = REGISTRY[key]
    if s.fn is None:
        raise NotImplementedError(f"{key}: {s.status} - {s.desc}")
    p = {**COMMON, **s.params, **(params or {})}
    out: list[Signal] = []
    for d in directions:
        ck = (p["atr_n"], d)
        b = cache.get(ck) if cache is not None else None
        if b is None:
            b = Bars(df, p["atr_n"], mirrored=(d is Direction.SHORT))
            if cache is not None:
                cache[ck] = b
        hrs = b.local(p["session_tz"])[0] if p["sessions"] else None
        sw = b.swings(p["swing"]) if p["pd_filter"] else None
        seen = set()
        for i, stop, reason in s.fn(b, p):
            a = b.atr[i]
            if i < p["warmup"] or i in seen or not (np.isfinite(stop) and np.isfinite(a) and a > 0):
                continue
            entry = b.c[i]
            stop = stop - p["stop_buffer_atr"] * a
            if not (p["min_stop_atr"] * a <= entry - stop <= p["max_stop_atr"] * a):
                continue
            if hrs is not None and not any(lo <= hrs[i] < hi for lo, hi in p["sessions"]):
                continue
            if sw is not None and not entry < (sw.sh[i] + sw.sl[i]) / 2:
                continue
            seen.add(i)
            label = s.labels[0 if d is Direction.LONG else 1] if s.labels else reason
            out.append(Signal(key, s.group, instrument, timeframe, d, int(i), b.idx[i],
                              float(d.sign * entry), float(d.sign * stop), label, s.default_rr, s.experimental))
    out.sort(key=lambda x: (x.bar, x.direction.value))
    return out


# ------------------------------------------------------------ shared helpers
def retest(b: Bars, zones, max_age: int):
    """Long entry on the first bar that trades back into a zone and closes at or
    above its low. A close below the zone low before any touch invalidates it.
    zones: iterable of (start_bar, lo, hi, raw_stop, reason)."""
    out = []
    for z in zones:
        s, lo, hi, stop, why = z[:5]
        for j in range(s + 1, min(b.n, s + 1 + max_age)):
            if b.c[j] < lo:
                break
            if b.l[j] <= hi:
                out.append((j, stop, why))
                break
    return out


def session_range(b: Bars, tz: str, start: float, end: float):
    """High/low of the [start, end) hour window of each local day, available
    only on bars at/after `end` on the same day (NaN elsewhere)."""
    hrs, day, _ = b.local(tz)
    rhi, rlo = np.full(b.n, np.nan), np.full(b.n, np.nan)
    cur, hi, lo, cnt = None, -np.inf, np.inf, 0
    for i in range(b.n):
        if day[i] != cur:
            cur, hi, lo, cnt = day[i], -np.inf, np.inf, 0
        if start <= hrs[i] < end:
            hi, lo, cnt = max(hi, b.h[i]), min(lo, b.l[i]), cnt + 1
        elif hrs[i] >= end and cnt:
            rhi[i], rlo[i] = hi, lo
    return rhi, rlo, hrs, day


def prev_period_levels(b: Bars, tz: str, weekly: bool = False):
    """High/low of the previous completed local day (or ISO week)."""
    hrs, day, wk = b.local(tz)
    key = wk if weekly else day
    ph, pl = np.full(b.n, np.nan), np.full(b.n, np.nan)
    cur, hi, lo, lhi, llo = None, -np.inf, np.inf, np.nan, np.nan
    for i in range(b.n):
        if key[i] != cur:
            if cur is not None:
                lhi, llo = hi, lo
            cur, hi, lo = key[i], -np.inf, np.inf
        ph[i], pl[i] = lhi, llo
        hi, lo = max(hi, b.h[i]), min(lo, b.l[i])
    return ph, pl, hrs, day


def level_sweep(b: Bars, lvl, day, hrs=None, win=None, why="sweep"):
    """Once per day: bar trades below the level and closes back above it."""
    out, done = [], None
    for i in range(b.n):
        if day[i] == done or not np.isfinite(lvl[i]) or (win and not win[0] <= hrs[i] < win[1]):
            continue
        if b.l[i] < lvl[i] < b.c[i]:
            out.append((i, b.l[i], why))
            done = day[i]
    return out


def range_break(b: Bars, rhi, rlo, day, hrs=None, win=None, why="range breakout"):
    """Once per day: first close above the range high. Stop = range midpoint."""
    out, done = [], None
    for i in range(b.n):
        if day[i] == done or not np.isfinite(rhi[i]) or (win and not win[0] <= hrs[i] < win[1]):
            continue
        if b.c[i] > rhi[i]:
            out.append((i, (rhi[i] + rlo[i]) / 2, why))
            done = day[i]
    return out


def session_vwap(b: Bars, tz: str = "UTC"):
    """Volume-weighted average price anchored at each local day. NaN without volume."""
    _, day, _ = b.local(tz)
    tp = (b.h + b.l + b.c) / 3
    out = np.full(b.n, np.nan)
    cur, pv, vv = None, 0.0, 0.0
    for i in range(b.n):
        if day[i] != cur:
            cur, pv, vv = day[i], 0.0, 0.0
        pv += tp[i] * b.v[i]
        vv += b.v[i]
        if vv > 0:
            out[i] = pv / vv
    return out
