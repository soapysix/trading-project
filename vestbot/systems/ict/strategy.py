"""System 1: ICT. Intraday liquidity-and-displacement models. Exit: fixed 2R target, or out after 96 bars."""
import numpy as np

from ...platform.base import Exit, System
from ...strategies import ict as x
from ...strategies.base import prev_period_levels, session_range


def exit_rule(b, p, name):
    return Exit(rr=p["rr"], max_bars=p["max_bars"])


SYSTEM = S = System("ict", "ICT", exit_rule, needs=("partner",))
S.use("liquidity_sweep", x.liquidity_sweep, "Bar trades through the last confirmed swing low and closes back above it.")
S.use("fvg", x.fvg, "Retest of a fair value gap left by a displacement candle.")
S.use("ifvg", x.ifvg, "Opposing fair value gap closed through, then retested from the other side.")
S.use("market_structure_shift", x.mss, "Displacement close through the last swing high within 15 bars of a liquidity sweep.")
S.use("order_block", x.order_block, "Retest of the last opposing candle before a displacement break of structure.")
S.use("breaker_block", x.breaker, "Failed supply candle after a sweep, retested.")
S.use("silver_bullet", x.silver_bullet, "FVG formed and retested inside 03-04, 10-11 or 14-15 New York time.",
      tz="America/New_York", windows=((3, 4), (10, 11), (14, 15)))
S.use("ote", x.ote, "Retrace into 62-79% of an impulse leg that broke structure.", fib_lo=0.62, fib_hi=0.79)
S.use("power_of_three", x.power_of_three, "Asian accumulation, manipulation below the range, distribution above the day open and midpoint.", tz="UTC", asia=(0.0, 6.0))
S.use("judas_swing", x.judas_swing, "False move through the Asian range during 07-10 UTC.", tz="UTC", asia=(0.0, 6.0), kill_zone=(7.0, 10.0))
S.use("unicorn", x.unicorn, "Breaker block overlapping the FVG of the breaking displacement.")
S.use("model_2022", x.model_2022, "Sweep, structure shift by displacement, entry in the displacement FVG.")


@S.entry("kill_zone_reversal", "Inside the London (02-05) or New York (07-10) kill zone, New York time: the previous day's or the Asian session's low is "
         "swept, then a displacement candle closes above the last swing high within 12 bars.", zones=((2, 5), (7, 10)), window=12)
def kill_zone_reversal(b, p):
    s = b.swings(p["swing"])
    _, pdl, hrs, day = prev_period_levels(b, "America/New_York")
    _, asia, _, _ = session_range(b, "UTC", 0.0, 6.0)
    zone = np.zeros(b.n, bool)
    for lo, hi in p["zones"]:
        zone |= (hrs >= lo) & (hrs < hi)
    out, last, done = [], -10**9, None
    for i in range(1, b.n):
        if zone[i] and ((b.l[i] < pdl[i] and b.c[i - 1] > pdl[i]) or (b.l[i] < asia[i] and b.c[i - 1] > asia[i])):
            last = i
        if (zone[i] and day[i] != done and i - last <= p["window"] and b.c[i] > s.sh[i - 1] >= b.c[i - 1]
                and b.c[i] - b.o[i] >= p["disp_atr"] * b.atr[i]):
            out.append((i, b.l[last:i + 1].min(), "kill-zone reversal"))
            done = day[i]
    return out


@S.entry("smt_divergence", "Correlated pair: this market sweeps its last swing low while its partner holds its own; entry when a bar within 6 bars "
         "closes above the previous bar's high.", window=6)
def smt_divergence(b, p):
    q = b.partner
    if q is None:
        return []
    s, t = b.swings(p["swing"]), q.swings(p["swing"])
    out, last = [], -10**9
    for i in range(1, b.n):
        if b.l[i] < s.sl[i - 1] and q.l[max(i - 3, 0):i + 1].min() > t.sl[i - 1]:
            last = i
        if 0 < i - last <= p["window"] and b.c[i] > b.h[i - 1]:
            out.append((i, b.l[last:i + 1].min(), "SMT divergence"))
            last = -10**9
    return out
