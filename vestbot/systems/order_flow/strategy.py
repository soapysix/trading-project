"""System 8: order flow, from executed trades with their aggressor side (Binance's tape, see platform/flow.py). Runs only on markets whose
trade-level data has been built. Exit: 1.5R target, two bars of strong opposite delta, or 24 bars."""
import numpy as np

from ...core import rolling_min, sma
from ...platform.base import Exit, System
from ...strategies.base import retest


def delta_ratio(f):
    return (f["buy"] - f["sell"]) / np.maximum(f["buy"] + f["sell"], 1e-12)


def exit_rule(b, p, name):
    d = delta_ratio(b.flow)
    bad = d < -p["exit_delta"]
    return Exit(rr=p["rr"], flag=bad & np.r_[False, bad[:-1]], max_bars=p["max_bars"])


SYSTEM = S = System("order_flow", "Order Flow", exit_rule, needs=("flow",))
L, SH = ("long",), ("short",)


def _absorption(b, p):
    """Aggressive selling into the lowest quarter of the bar at a 20-bar low is at least 2x normal, yet the bar closes in its upper half."""
    f = b.flow
    av, low = sma(f["sell_low"], 20), rolling_min(b.l, 20)
    return [(i, b.l[i], "absorption") for i in range(1, b.n)
            if b.l[i] <= low[i] and f["sell_low"][i] >= 2 * av[i - 1] and f["sell"][i] > f["buy"][i] and b.c[i] > (b.h[i] + b.l[i]) / 2]


def _trapped(b, p):
    """A bar sets a new 20-bar low on heavy net selling, and within 3 bars price closes above that bar's high: those sellers are losing."""
    f = b.flow
    av, low = sma(f["sell"], 20), rolling_min(b.l, 20)
    d, out, last = delta_ratio(f), [], -10**9
    for i in range(1, b.n):
        if 0 < i - last <= 3 and b.c[i] > b.h[last]:
            out.append((i, b.l[last:i + 1].min(), "trapped sellers"))
            last = -10**9
        if b.l[i] <= low[i] and f["sell"][i] >= 1.5 * av[i - 1] and d[i] < -0.1:
            last = i
    return out


S.use("bid_absorption", _absorption, "Heavy aggressive selling at a 20-bar low is absorbed.", L)
S.use("ask_absorption", _absorption, "Heavy aggressive buying at a 20-bar high is absorbed.", SH)


@S.entry("cvd_divergence", "Price makes a lower confirmed swing low while cumulative volume delta makes a higher one; entry on a close above the prior high within 8 bars.", window=8)
def cvd_divergence(b, p):
    cvd = np.cumsum(np.nan_to_num(b.flow["buy"] - b.flow["sell"]))
    s, out, seen, armed = b.swings(p["swing"]), [], -1, -10**9
    for i in range(1, b.n):
        a, q = s.sli[i], s.psli[i]
        if a >= 0 and a != seen:
            seen = a
            armed = i if q >= 0 and b.l[a] < b.l[q] and cvd[a] > cvd[q] and a - q <= 60 else -10**9
        if 0 <= i - armed <= p["window"] and b.c[i] > b.h[i - 1]:
            out.append((i, b.l[seen:i + 1].min(), "CVD divergence"))
            armed = -10**9
    return out


@S.entry("stacked_imbalance", "At least 3 stacked buy imbalances (3:1 diagonal) in an up bar; first retest of the stack.")
def stacked_imbalance(b, p):
    f = b.flow
    z = [(i, f["stack_buy_px"][i], f["stack_buy_px"][i] + 0.25 * b.atr[i], b.l[i], "stacked imbalance") for i in range(1, b.n)
         if f["stack_buy"][i] >= 3 and b.c[i] > b.o[i] and b.l[i] <= f["stack_buy_px"][i] < b.c[i]]
    return retest(b, z, 12)


S.use("trapped_buyers", _trapped, "Buyers at a new high are under water within 3 bars.", SH)
S.use("trapped_sellers", _trapped, "Sellers at a new low are under water within 3 bars.", L)


@S.entry("footprint_reversal", "At a 20-bar low, strong net selling flips to strong net buying in the next bar, which closes above the previous bar's midpoint with "
         "its point of control in the lower half.")
def footprint_reversal(b, p):
    f, low = b.flow, rolling_min(b.l, 20)
    d = delta_ratio(f)
    return [(i, min(b.l[i], b.l[i - 1]), "footprint reversal") for i in range(1, b.n)
            if b.l[i - 1] <= low[i - 1] and d[i - 1] < -0.2 and d[i] > 0.2 and b.c[i] > (b.h[i - 1] + b.l[i - 1]) / 2 and f["poc"][i] <= (b.h[i] + b.l[i]) / 2]
