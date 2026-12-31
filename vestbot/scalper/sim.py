"""Tick-level fills for one market-day, with an execution delay on every order (entry, stop, target and time exit).

Long: buy at the ask, sell at the bid. Stop and target trigger on the side of the book that the exit would trade against.
quote mode: an order arriving at time T fills at the best quote standing at T.
trade mode: it fills at the first trade that really happened on that side at or after T (indicative only).
All orders are market orders and pay the taker fee; the maker fee is never assumed, because a resting order may not fill.

1R = distance from the fill to the stop plus both fees (the planned loss). Targets are multiples of the price distance."""
from __future__ import annotations

import math

import numpy as np

from .data import Day
from .engine import CFG, Signal


class Book:
    def __init__(self, d: Day):
        self.d, self.quote = d, d.mode == "quote"
        self.end = int(d.c["t"][-1]) + 5000

    def side(self, sell):
        return (self.d.bt, self.d.bp) if sell else (self.d.at, self.d.ap)

    def at(self, t):
        """(bid, ask) known at time t, or None when either side is older than the limit or the two are crossed by stale trades."""
        i, j = np.searchsorted(self.d.bt, t, "right") - 1, np.searchsorted(self.d.at, t, "right") - 1
        if i < 0 or j < 0:
            return None
        age = CFG["max_quote_age_ms"]
        if t - self.d.bt[i] > age or t - self.d.at[j] > age:
            if not self.quote or t - max(self.d.bt[i], self.d.at[j]) > 60_000:      # a standing quote is valid while unchanged
                return None
        return float(self.d.bp[i]), float(self.d.ap[j])

    def fill(self, t, sell):
        """(time, price) for a market order that reaches the book at t."""
        T, P = self.side(sell)
        if self.quote:
            i = np.searchsorted(T, t, "right") - 1
            return (t, float(P[i])) if i >= 0 else None
        i = np.searchsorted(T, t, "left")
        return (int(T[i]), float(P[i])) if i < len(T) else None


def plan_entry(b: Book, t, side, swing, tick, fee_bps, cfg=CFG):
    """Everything decided at signal time: stop, expected cost, accept or reject. Returns (dict, reason)."""
    q = b.at(t)
    if q is None:
        return None, "no fresh bid and ask"
    bid, ask = q
    spread = max(ask - bid, tick)                                    # trade prices can appear crossed; never count less than one tick
    px = ask if side > 0 else bid
    stop = swing - side * (cfg["stop_buffer_ticks"] * tick + cfg["stop_buffer_spreads"] * spread)
    dist = side * (px - stop)
    fee = 2 * fee_bps / 1e4 * px
    if dist < 2 * tick:
        return None, "invalid stop distance"
    slip = 2 * max(spread / 2, tick)                                 # expected: half a spread (at least a tick) on each side
    cost = spread + fee + slip
    p = dict(tick=tick, t=t, side=side, px=px, mid=(bid + ask) / 2, spread=spread, stop=stop, dist=dist, cost_r=cost / (dist + fee + slip))
    return p, None if p["cost_r"] <= cfg["max_cost_r"] else "expected cost too high"


def trade(b: Book, p, exit_name, delay, fee_bps, fund_bps_8h, cfg=CFG):
    """Plays one planned entry. Returns a dict, or a string saying why nothing was filled."""
    side, stop = p["side"], p["stop"]
    e = b.fill(p["t"] + delay, side < 0)
    if e is None or e[0] - p["t"] - delay > cfg["max_fill_wait_ms"]:
        return "missed: no fill in time"
    te, pe = e
    dist = side * (pe - stop)
    if dist <= 0:
        return "missed: price already through the stop"
    rr = cfg["exits"][exit_name]
    limit = te + 1000 * (cfg["time_exit_s"] if rr is None else cfg["safety_exit_s"])
    T, P = b.side(side > 0)
    i, j = np.searchsorted(T, te, "right"), np.searchsorted(T, limit, "right")
    if b.quote:
        i = max(i - 1, 0)                                            # the quote already standing at the fill counts too
    w = P[i:j] * side
    ks = np.flatnonzero(w <= stop * side)
    kt = np.flatnonzero(w >= (pe + side * rr * dist) * side) if rr else ks[:0]
    a, c = ks[0] if ks.size else math.inf, kt[0] if kt.size else math.inf
    if a is math.inf and c is math.inf:
        if limit > b.end:
            return "open at the end of the data"
        why, tt, level = "time", limit, None
    else:
        k = int(min(a, c))
        why, tt, level = ("stop", max(int(T[i + k]), te), stop) if a <= c else ("target", max(int(T[i + k]), te), pe + side * rr * dist)
    x = b.fill(tt + delay, side > 0)
    if x is None:
        return "open at the end of the data"
    tx, pxx = x
    q1 = b.at(tt)
    s1 = max(q1[1] - q1[0], p["tick"]) if q1 else p["spread"]
    fee = fee_bps / 1e4 * (pe + pxx)
    fund = fund_bps_8h / 1e4 * pe * (tx - te) / 28_800_000
    unit = dist + 2 * fee_bps / 1e4 * pe
    pnl = side * (pxx - pe)
    slip_in = side * (pe - p["px"])
    ref = level if level is not None else (q1[0] if side > 0 else q1[1]) if q1 else pxx
    slip_out = side * (ref - pxx)
    spread = (p["spread"] + s1) / 2
    return dict(t=p["t"], side=side, t_in=te, t_out=tx, entry=pe, exit=pxx, stop=stop, reason=why, unit=unit / pe, net_r=(pnl - fee - fund) / unit,
                gross_r=(pnl + spread + slip_in + slip_out) / unit, spread_r=spread / unit, slip_r=(slip_in + slip_out) / unit, slip_in_r=slip_in / unit, slip_out_r=slip_out / unit,
                fee_r=fee / unit, fund_r=fund / unit, spread_bps=p["spread"] / pe * 1e4, slip_bps=(slip_in + slip_out) / pe * 1e4, hold_s=(tx - te) / 1000,
                fill_delay_ms=te - p["t"], cost_r=p["cost_r"], risk_bps=unit / pe * 1e4)


def sequence(b, plans, exit_name, delay, fee, fund, cfg=CFG):
    """One position at a time and at most three entries per 15 minutes in this market. Returns (trades, reasons for skipping)."""
    out, free, recent, skip = [], -1, [], {}

    def no(r):
        skip[r] = skip.get(r, 0) + 1
    for p in plans:
        if p["t"] < free:
            no("position already open")
            continue
        recent = [t for t in recent if p["t"] - t < 900_000]
        if len(recent) >= cfg["max_entries_per_15min"]:
            no("three entries in 15 minutes")
            continue
        r = trade(b, p, exit_name, delay, fee, fund, cfg)
        if isinstance(r, str):
            no(r)
            continue
        out.append({**r, **{k: p[k] for k in ("structure", "vol_high", "pullback") if k in p}})
        free = r["t_out"]
        recent.append(p["t"])
    return out, skip


def controls(b: Book, p, tick, fee_bps, vol_t, vol, rng, k=3, cfg=CFG):
    """Matched random entries: same market, day, side and stop distance, 10-120 minutes later, with similar volatility and the same cost filter.
    Later only, so that no control can profit from the move that created the signal."""
    out, base = [], np.interp(p["t"], vol_t, vol)
    for _ in range(12 * k):
        if len(out) == k:
            break
        t = p["t"] + int(rng.integers(120, 1441)) * 5000
        if t + 1_000_000 > b.end or not 0.67 <= np.interp(t, vol_t, vol) / base <= 1.5:
            continue
        q = b.at(t)
        if q is None:
            continue
        px = q[1] if p["side"] > 0 else q[0]
        s = max(q[1] - q[0], tick)
        fee = 2 * fee_bps / 1e4 * px
        dist = p["dist"] / p["px"] * px
        slip = 2 * max(s / 2, tick)
        cr = (s + fee + slip) / (dist + fee + slip)
        if cr <= max(cfg["max_cost_r"], p["cost_r"]):
            out.append(dict(tick=tick, t=t, side=p["side"], px=px, mid=sum(q) / 2, spread=s, stop=px - p["side"] * dist, dist=dist, cost_r=cr))
    return out
