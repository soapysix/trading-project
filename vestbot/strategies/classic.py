"""Wyckoff, VSA, price action, trend following, mean reversion, breakout/session
and Fibonacci setups, plus honest stubs for everything not yet built."""
from __future__ import annotations

import numpy as np

from ..core import ema, sma, rsi, adx, supertrend, rolling_std, prior_max, prior_min, rolling_min
from .base import setup, alias, stub, retest, session_range, prev_period_levels, level_sweep, range_break, session_vwap


def _atr_stop(b, i, p):
    return b.c[i] - p["atr_stop"] * b.atr[i]


def _cross_up(x, y, i):
    return x[i - 1] <= y[i - 1] and x[i] > y[i]


# ---------------------------------------------------------------- Wyckoff
def _wy(b, p):
    """Trading-range context: range = prior W bars whose height <= range_atr*ATR.
    `prior` = net move over the W bars before the range, in ATR units."""
    W = p["range_bars"]
    def build():
        hi, lo = prior_max(b.h, W), prior_min(b.l, W)
        c = b.c
        prior = np.full(b.n, np.nan)
        prior[2 * W:] = c[W:-W] - c[:-2 * W] if b.n > 2 * W else []
        is_range = (hi - lo) <= p["range_atr"] * b.atr
        return hi, lo, is_range, prior / b.atr, sma(b.v, 20)
    return b.cached(("wy", W, p["range_atr"]), build)


WY = dict(range_bars=40, range_atr=8.0, trend_atr=3.0, vol_mult=1.5)


@setup("wyckoff", "spring_utad", "range_sweep", "Spring: in a range after a decline, low breaks range support and closes back inside. Short side = UTAD.",
       experimental=True, labels=("spring (accumulation)", "UTAD (distribution)"), **WY)
def spring(b, p):
    hi, lo, rng, prior, _ = _wy(b, p)
    return [(i, b.l[i], "spring") for i in range(b.n) if rng[i] and prior[i] <= -p["trend_atr"] and b.l[i] < lo[i] < b.c[i]]


@setup("wyckoff", "sos_sow", "range_break", "Sign of Strength: wide-spread, high-volume close above an accumulation range. Short side = Sign of Weakness.",
       experimental=True, labels=("sign of strength", "sign of weakness"), **WY)
def sos(b, p):
    hi, lo, rng, prior, av = _wy(b, p)
    return [(i, (hi[i] + lo[i]) / 2, "SOS") for i in range(1, b.n)
            if rng[i] and prior[i] <= -p["trend_atr"] and b.c[i] > hi[i] and b.c[i - 1] <= hi[i]
            and b.v[i] > p["vol_mult"] * av[i] and b.h[i] - b.l[i] > b.atr[i]]


@setup("wyckoff", "lps_lpsy", "range_break", "Last Point of Support: lower-volume pullback that holds the broken range high after an SOS. Short side = LPSY.",
       experimental=True, labels=("last point of support", "last point of supply"), **WY)
def lps(b, p):
    hi = _wy(b, p)[0]
    out = []
    for s, _, _ in sos(b, p):
        lvl = hi[s]
        for j in range(s + 1, min(b.n, s + 1 + p["max_age"])):
            if b.c[j] < lvl - b.atr[j]:
                break
            if b.l[j] <= lvl + 0.5 * b.atr[j] and b.c[j] > lvl and b.v[j] < b.v[s]:
                out.append((j, min(b.l[j], lvl - 0.5 * b.atr[j]), "LPS"))
                break
    return out


@setup("wyckoff", "reaccum_redistrib", "range_break", "Re-accumulation: high-volume breakout above a range that followed an advance. Short side = re-distribution.",
       experimental=True, labels=("re-accumulation breakout", "re-distribution breakdown"), **WY)
def reaccum(b, p):
    hi, lo, rng, prior, av = _wy(b, p)
    return [(i, (hi[i] + lo[i]) / 2, "re-accumulation") for i in range(1, b.n)
            if rng[i] and prior[i] >= p["trend_atr"] and b.c[i] > hi[i] and b.c[i - 1] <= hi[i] and b.v[i] > p["vol_mult"] * av[i]]


stub("wyckoff", ["selling_climax", "buying_climax", "secondary_test", "upthrust"], "not_implemented", "Rules not yet formalized.")

# -------------------------------------------------------------------- VSA
@setup("vsa", "no_supply_no_demand", "vsa", "No Supply: narrow-spread down bar on volume below the two prior bars, above EMA50. Short side = No Demand.",
       experimental=True, labels=("no supply", "no demand"))
def no_supply(b, p):
    spread, e = b.h - b.l, ema(b.c, 50)
    avg = sma(spread, 20)
    return [(i, b.l[i - 3:i + 1].min(), "no supply") for i in range(3, b.n)
            if b.c[i] < b.c[i - 1] and spread[i] < 0.7 * avg[i] and 0 < b.v[i] < min(b.v[i - 1], b.v[i - 2]) and b.c[i] > e[i]]


@setup("vsa", "stopping_volume", "vsa", "Stopping volume: N-bar low on >= 2x average volume closing in the upper half. Short side = climactic top.",
       experimental=True, labels=("stopping volume", "climactic volume top"))
def stopping_volume(b, p):
    av, lowest = sma(b.v, 20), rolling_min(b.l, 20)
    return [(i, b.l[i], "stopping volume") for i in range(b.n)
            if b.v[i] > 2 * av[i] and b.l[i] <= lowest[i] and b.c[i] > (b.h[i] + b.l[i]) / 2]


stub("vsa", ["effort_vs_result", "hidden_buying_selling", "upthrust_bar"], "not_implemented", "Rules not yet formalized.")

# ----------------------------------------------------------- price action
@setup("price_action", "pin_bar", "candle", "Pin bar: wick >= 2x body and >= 60% of range at an N-bar extreme.", n=10)
def pin_bar(b, p):
    lowest, out = rolling_min(b.l, p["n"]), []
    for i in range(b.n):
        rng, body = b.h[i] - b.l[i], abs(b.c[i] - b.o[i])
        wick = min(b.o[i], b.c[i]) - b.l[i]
        if rng > 0 and wick >= 2 * body and wick >= 0.6 * rng and b.l[i] <= lowest[i]:
            out.append((i, b.l[i], "pin bar"))
    return out


@setup("price_action", "engulfing", "candle", "Engulfing candle at an N-bar extreme.", n=10)
def engulfing(b, p):
    lowest = rolling_min(b.l, p["n"])
    return [(i, min(b.l[i], b.l[i - 1]), "engulfing") for i in range(1, b.n)
            if b.c[i - 1] < b.o[i - 1] and b.c[i] > b.o[i] and b.o[i] <= b.c[i - 1] and b.c[i] >= b.o[i - 1]
            and min(b.l[i], b.l[i - 1]) <= lowest[i]]


@setup("price_action", "inside_bar", "breakout", "Inside bar: close beyond the mother bar after a bar fully inside it.")
def inside_bar(b, p):
    return [(i, b.l[i - 2], "inside bar breakout") for i in range(2, b.n)
            if b.h[i - 1] < b.h[i - 2] and b.l[i - 1] > b.l[i - 2] and b.c[i] > b.h[i - 2]]


@setup("price_action", "breakout_retest", "breakout", "Close through a confirmed swing level, then a retest that holds it.")
def breakout_retest(b, p):
    s = b.swings(p["swing"])
    z = [(i, s.sh[i - 1] - 0.5 * b.atr[i], s.sh[i - 1] + 0.25 * b.atr[i], s.sh[i - 1] - 0.5 * b.atr[i], "breakout retest")
         for i in range(1, b.n) if b.c[i] > s.sh[i - 1] >= b.c[i - 1]]
    return retest(b, z, p["max_age"])


alias("price_action", "false_breakout", "ict.liquidity_sweep", "False breakout of a confirmed swing level (close back inside).")


@setup("price_action", "double_bottom", "reversal_pattern", "Double bottom/top: two swings within tol*ATR, confirmed by a close through the neckline.",
       tol=0.5, labels=("double bottom", "double top"))
def double_bottom(b, p):
    s, out, used = b.swings(p["swing"]), [], None
    for i in range(1, b.n):
        a, c, ai, ci = s.sl[i - 1], s.psl[i - 1], s.sli[i - 1], s.psli[i - 1]
        if ci < 0 or (ci, ai) == used or abs(a - c) > p["tol"] * b.atr[i]:
            continue
        if b.c[i] > b.h[ci:ai + 1].max() >= b.c[i - 1]:
            out.append((i, min(a, c), "double bottom"))
            used = (ci, ai)
    return out


stub("price_action", ["trendline_bounce", "bull_bear_flag", "head_and_shoulders", "wedges", "reversal_123", "range_trading", "outside_bar"],
     "not_implemented", "Rules not yet formalized.")

# -------------------------------------------------------- trend following
TR = dict(atr_stop=2.0)


@setup("trend", "ema_cross", "ma_trend", "Fast EMA crosses the slow EMA. ATR stop.", fast=20, slow=50, **TR)
def ema_cross(b, p):
    f, s = ema(b.c, p["fast"]), ema(b.c, p["slow"])
    return [(i, _atr_stop(b, i, p), "EMA cross") for i in range(1, b.n) if _cross_up(f, s, i)]


@setup("trend", "sma_cross", "ma_trend", "SMA 50/200 golden cross (long) / death cross (short). ATR stop.", fast=50, slow=200, warmup=200,
       labels=("golden cross", "death cross"), **TR)
def sma_cross(b, p):
    f, s = sma(b.c, p["fast"]), sma(b.c, p["slow"])
    return [(i, _atr_stop(b, i, p), "SMA cross") for i in range(1, b.n) if _cross_up(f, s, i)]


@setup("trend", "supertrend", "ma_trend", "Supertrend(10, 3) flips direction. ATR stop.", st_n=10, st_mult=3.0, **TR)
def supertrend_flip(b, p):
    d = supertrend(b.h, b.l, b.c, p["st_n"], p["st_mult"])
    return [(i, _atr_stop(b, i, p), "supertrend flip") for i in range(1, b.n) if d[i] > 0 > d[i - 1]]


@setup("trend", "donchian", "channel_breakout", "Close above the prior N-bar high (Donchian / Turtle system 1). ATR stop.", n=20, **TR)
def donchian(b, p):
    hi = prior_max(b.h, p["n"])
    return [(i, _atr_stop(b, i, p), "Donchian breakout") for i in range(1, b.n) if b.c[i] > hi[i] and b.c[i - 1] <= hi[i - 1]]


alias("trend", "turtle_55", "trend.donchian", "Turtle system 2: close above the prior 55-bar high. ATR stop.", n=55)


@setup("trend", "adx_trend", "ma_trend", "+DI crosses above -DI while ADX >= threshold. ATR stop.", adx_min=25.0, **TR)
def adx_trend(b, p):
    a, pdi, ndi = adx(b.h, b.l, b.c, 14)
    return [(i, _atr_stop(b, i, p), "ADX trend") for i in range(1, b.n) if a[i] >= p["adx_min"] and _cross_up(pdi, ndi, i)]


@setup("trend", "pullback", "pullback", "EMA50 above EMA200; bar dips to EMA20 and closes back above it in trend direction.", warmup=200)
def trend_pullback(b, p):
    e20, e50, e200 = ema(b.c, 20), ema(b.c, 50), ema(b.c, 200)
    return [(i, b.l[i], "trend pullback") for i in range(b.n)
            if e50[i] > e200[i] and b.l[i] <= e20[i] < b.c[i] and b.c[i] > b.o[i]]


@setup("trend", "momentum_breakout", "channel_breakout", "Close above the prior N-bar high on a body >= 1.5 ATR. ATR stop.", n=20, **TR)
def momentum_breakout(b, p):
    hi = prior_max(b.h, p["n"])
    return [(i, _atr_stop(b, i, p), "momentum breakout") for i in range(b.n)
            if b.c[i] > hi[i] and b.c[i] - b.o[i] >= 1.5 * b.atr[i]]


# --------------------------------------------------------- mean reversion
def _recent_low(b, i):
    return b.l[max(i - 3, 0):i + 1].min()


@setup("mean_reversion", "rsi", "oscillator", "RSI(14) crosses back up through the oversold level (short: down through overbought).", rr=1.0, level=30.0)
def rsi_reversal(b, p):
    r = rsi(b.c, 14)
    return [(i, _recent_low(b, i), "RSI reversal") for i in range(1, b.n) if r[i - 1] < p["level"] <= r[i]]


def _band_reentry(b, lower, why):
    return [(i, _recent_low(b, i), why) for i in range(1, b.n) if b.c[i - 1] < lower[i - 1] and b.c[i] > lower[i]]


@setup("mean_reversion", "bollinger", "band", "Close back inside the Bollinger band (20, 2) after closing outside.", rr=1.0, k=2.0)
def bollinger(b, p):
    return _band_reentry(b, sma(b.c, 20) - p["k"] * rolling_std(b.c, 20), "Bollinger re-entry")


@setup("mean_reversion", "keltner", "band", "Close back inside the Keltner channel (EMA20 +/- 2 ATR) after closing outside.", rr=1.0, k=2.0)
def keltner(b, p):
    return _band_reentry(b, ema(b.c, 20) - p["k"] * b.atr, "Keltner re-entry")


@setup("mean_reversion", "zscore", "band", "Z-score of close vs SMA(n) crosses back above -z.", rr=1.0, n=50, z=2.0)
def zscore(b, p):
    z = (b.c - sma(b.c, p["n"])) / rolling_std(b.c, p["n"])
    return [(i, _recent_low(b, i), "z-score reversion") for i in range(1, b.n) if z[i - 1] < -p["z"] <= z[i]]


@setup("mean_reversion", "ma_reversion", "band", "Close >= k ATR below SMA50 followed by a close above the prior bar's high.", rr=1.0, k=2.5)
def ma_reversion(b, p):
    m = sma(b.c, 50)
    return [(i, _recent_low(b, i), "MA reversion") for i in range(1, b.n)
            if m[i - 1] - b.c[i - 1] >= p["k"] * b.atr[i - 1] and b.c[i] > b.h[i - 1]]


@setup("mean_reversion", "vwap", "vwap", "Deviation from session VWAP crosses back inside -z standard deviations. Needs real volume.", rr=1.0, z=2.0)
def vwap_reversion(b, p):
    dev = b.c - session_vwap(b)
    z = dev / rolling_std(dev, 50)
    return [(i, _recent_low(b, i), "VWAP reversion") for i in range(1, b.n) if z[i - 1] < -p["z"] <= z[i]]


stub("mean_reversion", ["pairs_trading"], "unsupported_data", "Needs a synchronized feed for a second instrument.")

# ------------------------------------------------------ breakout / session
@setup("breakout", "opening_range", "session_break", "Opening range breakout/breakdown: first close beyond the first `minutes` of the session.",
       tz="America/New_York", open=9.5, minutes=30, close=16.0)
def opening_range(b, p):
    end = p["open"] + p["minutes"] / 60
    rhi, rlo, hrs, day = session_range(b, p["tz"], p["open"], end)
    return range_break(b, rhi, rlo, day, hrs, (end, p["close"]), "opening range breakout")


@setup("breakout", "asian_range", "session_break", "First close beyond the Asian range after it completes.", tz="UTC", asia=(0.0, 6.0))
def asian_range_breakout(b, p):
    rhi, rlo, hrs, day = session_range(b, p["tz"], *p["asia"])
    return range_break(b, rhi, rlo, day, why="Asian range breakout")


@setup("breakout", "london", "session_break", "London breakout: first close beyond the pre-London range inside the London window.",
       tz="UTC", pre=(0.0, 7.0), window=(7.0, 10.0))
def london_breakout(b, p):
    rhi, rlo, hrs, day = session_range(b, p["tz"], *p["pre"])
    return range_break(b, rhi, rlo, day, hrs, p["window"], "London breakout")


@setup("breakout", "prev_day_sweep", "session_sweep", "Sweep of the previous day's low/high with a close back inside.", tz="UTC")
def prev_day_sweep(b, p):
    ph, pl, hrs, day = prev_period_levels(b, p["tz"])
    return level_sweep(b, pl, day, why="previous day low sweep")


@setup("breakout", "prev_week_sweep", "session_sweep", "Sweep of the previous week's low/high with a close back inside.", tz="UTC")
def prev_week_sweep(b, p):
    ph, pl, hrs, day = prev_period_levels(b, p["tz"], weekly=True)
    return level_sweep(b, pl, day, why="previous week low sweep")


@setup("breakout", "vwap_reclaim", "vwap", "VWAP reclaim (short: rejection): close back above session VWAP after >= m closes below. Needs real volume.", m=5)
def vwap_reclaim(b, p):
    vw, out, below = session_vwap(b), [], 0
    for i in range(b.n):
        if b.c[i] > vw[i] and below >= p["m"]:
            out.append((i, b.l[max(i - 5, 0):i + 1].min(), "VWAP reclaim"))
        below = below + 1 if b.c[i] < vw[i] else 0
    return out


@setup("breakout", "volatility", "channel_breakout", "Range expansion: bar range >= k x prior ATR, close in the top quarter and above the prior 10-bar high.", k=2.0)
def volatility_breakout(b, p):
    hi = prior_max(b.h, 10)
    return [(i, (b.h[i] + b.l[i]) / 2, "volatility breakout") for i in range(1, b.n)
            if b.h[i] - b.l[i] >= p["k"] * b.atr[i - 1] and b.c[i] >= b.h[i] - 0.25 * (b.h[i] - b.l[i]) and b.c[i] > hi[i]]


stub("breakout", ["london_reversal", "new_york_reversal"], "not_implemented", "Covered partly by ict.judas_swing; own rules not yet formalized.")

# -------------------------------------------------------------- Fibonacci
alias("fibonacci", "retracement", "ict.ote", "Retrace into the 50-61.8% zone of a confirmed impulse leg.", fib_lo=0.5, fib_hi=0.618)
stub("fibonacci", ["extensions", "confluence"], "not_implemented", "Rules not yet formalized.")

# ------------------------------------------------- not built / unsupported
stub("amt", ["value_area", "point_of_control", "initial_balance", "naked_poc", "volume_nodes", "failed_auction"],
     "not_implemented", "Market-profile engine not built yet.")
stub("orderflow", ["absorption", "stacked_imbalance", "delta_divergence", "cvd", "trapped_traders", "iceberg", "dom_imbalance", "footprint"],
     "unsupported_data", "Needs tick-level bid/ask or depth data; candle volume cannot provide it.")
stub("elliott", ["impulse", "corrective", "triangles", "diagonals"], "not_implemented", "Experimental wave counting not built yet.")
stub("harmonic", ["gartley", "bat", "butterfly", "crab", "shark", "cypher", "abcd", "three_drives"], "not_implemented", "Not built yet.")
stub("gann", ["angles", "square_of_nine", "time_cycles"], "not_implemented", "Not built yet.")
stub("statarb", ["pairs"], "unsupported_data", "Needs synchronized multi-instrument data.")
