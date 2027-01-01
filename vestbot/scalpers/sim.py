"""Tick-level fills for the twelve engines. Every order, exits included, reaches the market after the delay and pays the taker fee.

Book sides come from vestbot/scalper/sim.Book: real best bid and ask on quote days, executed buy and sell prices otherwise (indicative only).
1R = distance from the fill to the stop plus both fees. R-multiple targets are multiples of the price distance; OWN is the system's own price.
An open trade ends at the first of: stop, target, the system's own exit rule or invalidation (known at a 5-second close), maximum holding time.
gross_r: mid price at the signal to mid price at the exit decision. Everything between that and net_r is cost: spread, slippage during the delay, fees, funding."""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from ..scalper.data import STEP

CFG = json.loads((Path(__file__).parent / "config.json").read_text())


def plan(b, s, tick, fee_bps, max_cost_r):
    """What is decided at signal time. Returns (plan or None, reason for refusal or None)."""
    q = b.at(s.time)
    if q is None:
        return None, "no fresh bid and ask"
    side, spread = s.side, max(q[1] - q[0], tick)
    px = q[1] if side > 0 else q[0]
    p = _costs(dict(t=s.time, side=side, px=px, mid=sum(q) / 2, spread=spread, tick=tick, stop=s.stop, target=s.target, invalid=s.invalid, regime=s.regime), fee_bps)
    if p["dist"] < 2 * tick:
        return None, "stop too close"
    if side * (s.target - px) <= 0:
        return None, "own target already reached"
    return p, None if p["cost_r"] <= max_cost_r else "expected cost too high"


def _costs(p, fee_bps):
    dist, fee, slip = p["side"] * (p["px"] - p["stop"]), 2 * fee_bps / 1e4 * p["px"], 2 * max(p["spread"] / 2, p["tick"])
    return p | dict(dist=dist, cost_r=(p["spread"] + fee + slip) / (dist + fee + slip) if dist > 0 else math.inf)


def trade(b, p, target, delay, fee_bps, fund_bps_8h, hold_s, rule):
    """Plays one plan. Returns a dict, or why nothing was filled. rule: times at which the system's exit rule turned on for this side."""
    side, stop = p["side"], p["stop"]
    e = b.fill(p["t"] + delay, side < 0)
    if e is None or e[0] - p["t"] - delay > CFG["max_fill_wait_ms"]:
        return "missed: no fill in time"
    te, pe = e
    dist = side * (pe - stop)
    if dist <= 0:
        return "missed: price already through the stop"
    rr = CFG["targets"][target]
    goal = pe + side * rr * dist if rr else p["target"]
    if side * (goal - pe) <= 0:
        return "missed: price already at the target"
    end, why = te + 1000 * hold_s, "time"
    k = np.searchsorted(rule, te, "right")
    if k < len(rule) and rule[k] < end:
        end, why = int(rule[k]), "rule"
    if p["invalid"] is not None:
        ct = b.d.c["t"]
        i, j = np.searchsorted(ct, te - STEP, "right"), np.searchsorted(ct, end - STEP, "left")
        bad = np.flatnonzero(side * (b.d.c["c"][i:j] - p["invalid"]) < 0)
        if bad.size:
            end, why = int(ct[i + bad[0]] + STEP), "invalidated"
    T, P = b.side(side > 0)
    i, j = np.searchsorted(T, te, "right"), np.searchsorted(T, end, "right")
    if b.quote:
        i = max(i - 1, 0)
    w = P[i:j] * side
    ks, kt = np.flatnonzero(w <= stop * side), np.flatnonzero(w >= goal * side)
    a, c = ks[0] if ks.size else math.inf, kt[0] if kt.size else math.inf
    if min(a, c) < math.inf:
        why, tt = "stop" if a <= c else "target", max(int(T[i + int(min(a, c))]), te)
    elif end > b.end:
        return "open at the end of the data"
    else:
        tt = end
    x = b.fill(tt + delay, side > 0)
    if x is None:
        return "open at the end of the data"
    tx, px = x
    q = b.at(tt)
    fee, fund = fee_bps / 1e4 * (pe + px), fund_bps_8h / 1e4 * pe * (tx - te) / 28_800_000
    unit = dist + 2 * fee_bps / 1e4 * pe
    gross = side * ((sum(q) / 2 if q else px) - p["mid"])
    net = side * (px - pe) - fee - fund
    return dict(t=p["t"], side=side, t_in=te, t_out=tx, entry=pe, exit=px, stop=stop, goal=goal, reason=why, unit=unit / pe, net_r=net / unit, gross_r=gross / unit,
                cost_r=(gross - net) / unit, fee_r=(fee + fund) / unit, spread_slip_r=(gross - net - fee - fund) / unit, hold_s=(tx - te) / 1000, regime=p["regime"], spread_bps=p["spread"] / pe * 1e4)


def sequence(b, plans, target, delay, fee, fund, hold_s, rules):
    """One position at a time and three entries per 15 minutes, per system and market."""
    out, free, recent, skip = [], -1, [], {}

    def no(r):
        skip[r] = skip.get(r, 0) + 1
    for p in plans:
        recent = [t for t in recent if p["t"] - t < 900_000]
        if p["t"] < free:
            no("position already open")
        elif len(recent) >= CFG["max_entries_per_15min"]:
            no("three entries in 15 minutes")
        else:
            r = trade(b, p, target, delay, fee, fund, hold_s, rules[p["side"]])
            if isinstance(r, str):
                no(r)
            else:
                out.append(r)
                free = r["t_out"]
                recent.append(p["t"])
    return out, skip


def controls(b, ctx, p, vol, fee_bps, max_cost_r, hold_s, rng):
    """Matched random entries: same market, day, side, regime, distances to stop, target and invalidation, similar volatility, same cost filter and
    the same exit rules, 10 to 120 minutes LATER, so none can profit from the move that made the signal."""
    out, t0 = [], int(ctx.c["t"][0])
    i0 = (p["t"] - STEP - t0) // STEP
    for _ in range(12 * CFG["controls_per_signal"]):
        if len(out) == CFG["controls_per_signal"]:
            break
        i = i0 + int(rng.integers(120, 1441))
        t = t0 + (i + 1) * STEP
        if i >= ctx.n or t + 1000 * hold_s + 60_000 > b.end or ctx.regime[i] != ctx.regime[i0] or not 0.67 <= vol[i] / vol[i0] <= 1.5:
            continue
        q = b.at(t)
        if q is None:
            continue
        px = q[1] if p["side"] > 0 else q[0]
        f = px / p["px"]
        c = _costs(p | dict(t=t, px=px, mid=sum(q) / 2, spread=max(q[1] - q[0], p["tick"]), stop=px - (p["px"] - p["stop"]) * f, target=px + (p["target"] - p["px"]) * f,
                            invalid=None if p["invalid"] is None else px + (p["invalid"] - p["px"]) * f), fee_bps)
        if c["cost_r"] <= max(max_cost_r, p["cost_r"]):
            out.append(c)
    return out
