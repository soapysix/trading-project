"""System contract, signal generation and the trade simulator shared by the ten systems.

A system is a directory vestbot/systems/<name>/ with
  strategy.py  SYSTEM = System(...), its entry rules and its own exit rule
  config.json  timeframes, market/session/regime filters, risk, exit and entry parameters

Entry rule:  fn(bars, params) -> [(bar, raw_stop, reason)] or [(bar, raw_stop, reason, target_price)], long side only and causal.
             Shorts come from mirrored bars. The position opens at the next bar's open.
Exit rule:   fn(bars, params, entry_name) -> Exit, also long side only. Values at bar j may use bars <= j; a stop level
             computed at bar j applies from bar j+1, and an exit flag at bar j is filled at the open of bar j+1.
"""
from __future__ import annotations

import importlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from ..backtest import Costs, session_of
from ..core import TF_MINUTES, Bars, Direction
from ..data import regimes

SYSTEMS = ["ict", "smc", "wyckoff", "trend", "mean_reversion", "session", "momentum", "order_flow", "volatility", "stat_arb"]
DIR = Path(__file__).resolve().parents[1] / "systems"
GEOM = dict(atr_n=14, swing=3, stop_buffer_atr=0.1, min_stop_atr=0.25, max_stop_atr=10.0, warmup=60, disp_atr=1.0, max_age=30,
            sessions=None, session_tz="UTC")


@dataclass
class Exit:
    rr: float | None = None              # fixed target in R (ignored when the entry supplies a target price)
    min_rr: float = 0.0                  # skip the trade when the supplied target is closer than this
    trail: np.ndarray | None = None      # stop level per bar; the working stop only ever rises
    flag: np.ndarray | None = None       # rule-based exit at the next open
    max_bars: int | None = None
    breakeven_r: float | None = None


@dataclass
class Entry:
    name: str
    fn: Callable
    sides: tuple
    desc: str
    params: dict


@dataclass
class System:
    name: str
    title: str
    exit: Callable | None = None
    entries: dict = field(default_factory=dict)
    pairs: Callable | None = None        # two-legged systems generate their own trades
    needs: tuple = ()                    # "partner", "flow"
    config: dict = field(default_factory=dict)

    def entry(self, name, desc, sides=("long", "short"), **params):
        def deco(fn):
            self.entries[name] = Entry(name, fn, sides, desc, params)
            return fn
        return deco

    def use(self, name, fn, desc, sides=("long", "short"), **params):
        self.entries[name] = Entry(name, fn, sides, desc, params)

    def active_entries(self):
        off = set(self.config.get("disabled_entries", []))
        return [e for n, e in self.entries.items() if n not in off]


def load_system(name: str) -> System:
    s = importlib.import_module(f"vestbot.systems.{name}.strategy").SYSTEM
    s.config = json.loads((DIR / name / "config.json").read_text())
    unknown = set(s.config.get("entries", {})) - set(s.entries)
    if unknown:
        raise ValueError(f"{name}/config.json names unknown entries {sorted(unknown)}")
    return s


def load_all() -> dict[str, System]:
    return {n: load_system(n) for n in SYSTEMS}


def params_for(s: System, e: Entry) -> dict:
    return {**GEOM, **e.params, **s.config.get("geometry", {}), **s.config.get("exit", {}), **s.config.get("entries", {}).get(e.name, {})}


class Frame:
    """One market and timeframe, prepared once and shared by all systems (raw candles only, no signals are shared)."""

    def __init__(self, market, tf, df, partner=None, flow=None):
        self.market, self.tf, self.df, self.n = market, tf, df, len(df)
        self.b = {d: Bars(df, 14, mirrored=d is Direction.SHORT) for d in Direction}
        for d, b in self.b.items():
            b.partner = Bars(partner, 14, mirrored=d is Direction.SHORT) if partner is not None else None
            b.flow = _flow_view(flow, d) if flow is not None else None
        self._reg = None
        self.lists = {d: tuple(x.tolist() for x in (b.o, b.h, b.l, b.c)) for d, b in self.b.items()}

    @property
    def regime(self):
        if self._reg is None:
            self._reg = regimes(self.df)
        return self._reg


def _flow_view(f, d):
    g = {k: f[k].to_numpy(float) for k in f.columns}
    if d is Direction.LONG:
        return g
    return dict(buy=g["sell"], sell=g["buy"], buy_low=g["sell_high"], sell_low=g["buy_high"], buy_high=g["sell_low"], sell_high=g["buy_low"],
                stack_buy=g["stack_sell"], stack_buy_px=-g["stack_sell_px"], stack_sell=g["stack_buy"], stack_sell_px=-g["stack_buy_px"], poc=-g["poc"])


def signals(s: System, e: Entry, fr: Frame):
    """[(bar, direction, stop, target or None, reason)] in the mirrored frame of each direction."""
    p, out = params_for(s, e), []
    reg_ok = s.config["filters"].get("regimes")
    for d in Direction:
        if d.value not in e.sides:
            continue
        b, seen = fr.b[d], set()
        hrs = b.local(p["session_tz"])[0] if p["sessions"] else None
        for sig in e.fn(b, p):
            i, stop, why = sig[0], sig[1], sig[2]
            a = b.atr[i]
            if i < p["warmup"] or i in seen or not (np.isfinite(stop) and np.isfinite(a) and a > 0):
                continue
            stop = stop - p["stop_buffer_atr"] * a
            if not p["min_stop_atr"] * a <= b.c[i] - stop <= p["max_stop_atr"] * a:
                continue
            if hrs is not None and not any(x <= hrs[i] < y for x, y in p["sessions"]):
                continue
            if reg_ok and fr.regime[i] not in reg_ok:
                continue
            seen.add(i)
            out.append((int(i), d, float(stop), float(sig[3]) if len(sig) > 3 and np.isfinite(sig[3]) else None, why))
    out.sort(key=lambda x: (x[0], x[1].value))
    return out


def simulate(s: System, e: Entry, fr: Frame, costs: Costs, sigs=None) -> list[dict]:
    """One position at a time per entry rule, market and timeframe. Pessimistic: the stop is assumed to fill before the target
    inside one bar, gaps fill at the open, funding is always paid. A trade with no exit yet is returned with status 'open'."""
    sigs = signals(s, e, fr) if sigs is None else sigs
    p, max_cost = params_for(s, e), s.config["filters"]["max_cost_r"]
    ex = {d: s.exit(fr.b[d], p, e.name) for d in {x[1] for x in sigs}}
    n, idx, out, free = fr.n, fr.df.index, [], -1
    comm, fund = costs.commission_bps / 1e4, costs.funding_bps_per_8h / 1e4 / 8
    for bar, d, stop0, tgt0, why in sigs:
        if bar < free:
            continue
        i, x = bar + 1, ex[d]
        if i >= n:
            break
        o, h, l, c = fr.lists[d]
        half = costs.half(o[i])
        fill, stop = o[i] + half, stop0
        dist = fill - stop
        if dist <= 0:
            continue
        tgt = tgt0 if tgt0 is not None else fill + x.rr * dist if x.rr else np.inf
        if tgt <= fill or (tgt0 is not None and tgt - fill < x.min_rr * dist):
            continue
        unit = dist + 2 * comm * abs(fill) + half
        if 2 * (comm * abs(fill) + half) > max_cost * unit:        # known before entry: too small a stop for the costs
            continue
        j, px, reason = i, None, None
        while j < n:
            if j > i and x.flag is not None and x.flag[j - 1]:
                px, reason = o[j], "rule"
                break
            if j > i and x.max_bars and j - i >= x.max_bars:
                px, reason = o[j], "time"
                break
            if l[j] <= stop:
                px, reason = (o[j] if o[j] < stop else stop), ("stop" if stop == stop0 else "trail")
                break
            if h[j] >= tgt:
                px, reason = tgt, "target"
                break
            if x.breakeven_r and h[j] >= fill + x.breakeven_r * dist:
                stop = max(stop, fill)
            if x.trail is not None and x.trail[j] > stop and x.trail[j] < c[j]:
                stop = float(x.trail[j])
            j += 1
        status = "closed"
        if px is None:
            j, px, reason, status = n - 1, c[n - 1], "open", "open"
        sp, sl = (costs.spread_bps / 2e4) * (abs(o[i]) + abs(px)), (costs.slippage_bps / 1e4) * (abs(o[i]) + abs(px))
        cm, fu = comm * (abs(fill) + abs(px)), fund * abs(fill) * ((idx[j] - idx[i]).total_seconds() / 3600 + TF_MINUTES[fr.tf] / 60)
        g = px - o[i]
        out.append(dict(system=s.name, setup=e.name, market=fr.market, tf=fr.tf, side=d.value, signal_time=idx[bar], entry_time=idx[i], exit_time=idx[j],
                        entry=abs(fill), exit=abs(px), stop=abs(stop0), unit=unit / abs(o[i]), gross_exposure=1.0, gross_r=g / unit, spread_r=sp / unit,
                        slippage_r=sl / unit, commission_r=cm / unit, funding_r=fu / unit, net_r=(g - sp - sl - cm - fu) / unit, bars=j - i + 1,
                        exit_reason=reason, note=why, session=session_of(idx[i]), regime=str(fr.regime[bar]), status=status))
        free = j
    return out


COLUMNS = ["system", "setup", "market", "tf", "side", "signal_time", "entry_time", "exit_time", "entry", "exit", "stop", "unit", "gross_exposure", "gross_r",
           "spread_r", "slippage_r", "commission_r", "funding_r", "net_r", "bars", "exit_reason", "note", "session", "regime", "status"]


def frame_of(rows) -> pd.DataFrame:
    d = pd.DataFrame(rows, columns=COLUMNS)
    for c in ("signal_time", "entry_time", "exit_time"):
        d[c] = pd.to_datetime(d[c], utc=True)
    return d.sort_values(["entry_time", "system", "setup", "market", "tf"], kind="stable").reset_index(drop=True)
