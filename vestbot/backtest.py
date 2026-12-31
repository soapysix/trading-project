"""Event-driven backtester, metrics, R:R sweep, chronological split and walk-forward.

Fill model (deliberately conservative):
* a signal confirmed on the close of bar i is filled at the OPEN of bar i+1,
  adjusted by half the spread plus slippage;
* if stop and target are both inside one bar, the STOP is assumed hit first;
* a gap through the stop fills at the bar open (worse than the stop);
* a target never gets price improvement;
* funding is always charged as a cost;
* one position at a time per setup/instrument (no duplicate entries, no adds).

Results are in R. 1R = the money lost when the stop is hit *including* costs,
so sizing matches risk.RiskManager and a plain stop-out is about -1.00R.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict

import numpy as np
import pandas as pd

from .core import Signal, TF_MINUTES, atr as _atr
from .data import regimes

RR_GRID = [round(0.5 + 0.25 * i, 2) for i in range(19)]  # 0.5R .. 5R


@dataclass
class Costs:
    commission_bps: float = 0.0       # per side, of notional
    spread: float = 0.0               # full bid/ask spread in price units
    slippage: float = 0.0             # per side, price units
    funding_bps_per_8h: float = 0.0   # charged on notional while holding
    spread_bps: float = 0.0           # full spread as a fraction of price (added to `spread`)
    slippage_bps: float = 0.0         # per side, fraction of price (added to `slippage`)

    @property
    def is_zero(self) -> bool:
        return not any(asdict(self).values())

    def half(self, price: float) -> float:
        """Half spread plus slippage paid on one side, in price units."""
        return self.spread / 2 + self.slippage + (self.spread_bps / 2 + self.slippage_bps) / 1e4 * abs(price)

    def round_trip(self, price: float) -> float:
        """Estimated per-unit cost of entering and exiting at `price`."""
        return 2 * self.commission_bps / 1e4 * abs(price) + 2 * self.half(price)


@dataclass
class ExitRules:
    breakeven_at_r: float | None = None   # move stop to entry once this many R is reached
    trail_atr: float | None = None        # trail stop at close - k*ATR
    partial_at_r: float | None = None     # take `partial_frac` off at this many R
    partial_frac: float = 0.5


@dataclass
class Trade:
    setup: str
    instrument: str
    direction: str
    entry_time: pd.Timestamp
    exit_time: pd.Timestamp
    entry: float
    exit: float
    stop: float
    target: float
    rr: float
    r: float
    bars: int
    reason: str
    session: str
    regime: str
    gross_r: float = 0.0   # before all costs, in units of the price-only stop distance


def session_of(ts: pd.Timestamp) -> str:
    h = ts.hour
    return "asia" if h < 7 else "london" if h < 13 else "new_york" if h < 21 else "late"


_PREP: dict = {}


def _prep(df):
    """Arrays for a frame, cached (the research pipeline simulates the same frame thousands of times)."""
    k = id(df)
    if k not in _PREP or _PREP[k][0] is not df:
        if len(_PREP) > 4:
            _PREP.clear()
        o, h, l, c = (np.ascontiguousarray(df[x].to_numpy(float)) for x in ("open", "high", "low", "close"))
        _PREP[k] = (df, o, h, l, c, _atr(h, l, c), -h, -l)
    return _PREP[k][1:]


def _first_le(a, x, i, n):
    """First j in [i, n) with a[j] <= x, else n."""
    w = 16
    while i < n:
        hit = np.flatnonzero(a[i:min(i + w, n)] <= x)
        if hit.size:
            return i + int(hit[0])
        i += w
        w = min(w * 4, 8192)
    return n


def simulate(df: pd.DataFrame, signals: list[Signal], rr: float | None, costs: Costs, tf: str,
             exits: ExitRules | None = None, start: int = 0, end: int | None = None, regime=None,
             presorted: bool = False, _force_slow: bool = False) -> list[Trade]:
    """Simulate signals whose bar is in [start, end). Open trades are closed at the last bar before `end`."""
    ex = exits or ExitRules()
    managed = _force_slow or bool(ex.breakeven_at_r or ex.trail_atr or ex.partial_at_r)
    o, h, l, c, a, nh, nl = _prep(df)
    n = len(df) if end is None else min(end, len(df))
    reg = regime if regime is not None else regimes(df)
    idx = df.index
    trades, free_at = [], -1
    for s in (signals if presorted else sorted(signals, key=lambda x: x.bar)):
        i = s.bar + 1
        if s.bar < start or s.bar < free_at:
            continue
        if i >= n:
            break
        sg = s.direction.sign
        half = costs.half(o[i])
        fill = o[i] + sg * half
        dist = sg * (fill - s.stop)
        if dist <= 0:           # gapped through the invalidation level: no trade
            continue
        r_mult = rr or s.default_rr
        target, stop = fill + sg * r_mult * dist, s.stop
        comm = costs.commission_bps / 1e4
        risk_unit = dist + comm * 2 * abs(fill) + half
        remaining, realized, partial_done = 1.0, 0.0, False

        def net(px, j):
            fund = costs.funding_bps_per_8h / 1e4 * abs(fill) * ((j - i + 1) * TF_MINUTES[tf] / 480)
            return sg * (px - sg * costs.half(px) - fill) - comm * (abs(fill) + abs(px)) - fund

        exit_px = reason = None
        if not managed:
            # vectorised search; identical rules to the managed loop below
            lo_arr, hi_arr = (l, nh) if sg > 0 else (nh, l)          # stop when lo_arr <= sg*stop ; target when hi_arr <= -sg*target
            js = _first_le(lo_arr, sg * stop, i, n)
            jt = _first_le(hi_arr, -sg * target, i, min(js + 1, n))
            if js < n and js <= jt:
                j = js
                exit_px, reason = (o[j] if sg * o[j] < sg * stop else stop), "stop"
            elif jt < n:
                j, exit_px, reason = jt, target, "target"
        else:
            j = i
            while j < n:
                hi, lo = (h[j], l[j]) if sg > 0 else (-l[j], -h[j])   # direction-normalised extremes
                if lo <= sg * stop:
                    gap = sg * o[j] < sg * stop
                    exit_px, reason = (o[j] if gap else stop), ("stop" if stop == s.stop else "trailed_stop")
                    break
                if ex.partial_at_r and not partial_done and hi >= sg * (fill + sg * ex.partial_at_r * dist):
                    realized += ex.partial_frac * net(fill + sg * ex.partial_at_r * dist, j)
                    remaining, partial_done = 1 - ex.partial_frac, True
                if hi >= sg * target:
                    exit_px, reason = target, "target"
                    break
                # stop management takes effect from the next bar; stops only ever tighten
                if ex.breakeven_at_r and hi >= sg * (fill + sg * ex.breakeven_at_r * dist):
                    stop = sg * max(sg * stop, sg * fill)
                if ex.trail_atr:
                    stop = sg * max(sg * stop, sg * c[j] - ex.trail_atr * a[j])
                j += 1
        if exit_px is None:
            j, exit_px, reason = n - 1, c[n - 1], "end_of_data"
        realized += remaining * net(exit_px, j)
        raw_dist = sg * (o[i] - s.stop)
        trades.append(Trade(s.setup, s.instrument, s.direction.value, idx[i], idx[j], float(fill), float(exit_px),
                            float(s.stop), float(target), r_mult, float(realized / risk_unit), j - i + 1, reason,
                            session_of(idx[i]), str(reg[s.bar]), float(sg * (exit_px - o[i]) / raw_dist) if raw_dist > 0 else 0.0))
        free_at = j
    return trades


def metrics(trades: list[Trade], min_sample: int = 100, start_balance: float | None = None, risk_pct: float = 0.005) -> dict:
    n = len(trades)
    m = {"trades": n, "status": "INSUFFICIENT DATA" if n < min_sample else "OK", "min_sample": min_sample}
    if n == 0:
        return m
    r = np.array([t.r for t in trades])
    wins, losses = r[r > 0], r[r <= 0]
    eq = np.cumsum(r)
    dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())
    streak = best = 0
    for x in r:
        streak = streak + 1 if x <= 0 else 0
        best = max(best, streak)
    days = pd.Series(r, index=pd.DatetimeIndex([t.exit_time for t in trades])).resample("1D").sum()
    span_days = max((trades[-1].exit_time - trades[0].entry_time) / pd.Timedelta(days=1), 1e-9)
    sd, down = days.std(ddof=0), np.sqrt((np.minimum(days, 0) ** 2).mean())
    m.update({
        "win_rate": float(len(wins) / n),
        "avg_win_r": float(wins.mean()) if len(wins) else 0.0,
        "avg_loss_r": float(losses.mean()) if len(losses) else 0.0,
        "expectancy_r": float(r.mean()),
        "net_r": float(r.sum()),
        "profit_factor": float(wins.sum() / -losses.sum()) if losses.sum() < 0 else float("inf"),
        "max_drawdown_r": dd,
        "sharpe": float(days.mean() / sd * np.sqrt(365)) if sd > 0 else 0.0,
        "sortino": float(days.mean() / down * np.sqrt(365)) if down > 0 else 0.0,
        "recovery_factor": float(r.sum() / dd) if dd > 0 else float("inf"),
        "max_consecutive_losses": best,
        "avg_holding_bars": float(np.mean([t.bars for t in trades])),
        "trades_per_day": float(n / span_days),
    })
    if start_balance:
        bal = start_balance * np.cumprod(1 + r * risk_pct)
        peak = np.maximum.accumulate(np.concatenate([[start_balance], bal]))[1:]
        m.update({"net_profit": float(bal[-1] - start_balance), "max_drawdown_pct": float(((peak - bal) / peak).max())})
    if n >= min_sample:
        m["status"] = "POSITIVE EXPECTANCY (in-sample only)" if m["expectancy_r"] > 0 else "NEGATIVE EXPECTANCY"
    return m


def breakdown(trades: list[Trade], attr: str) -> dict:
    out = {}
    for t in trades:
        out.setdefault(getattr(t, attr), []).append(t.r)
    return {k: {"trades": len(v), "win_rate": float(np.mean(np.array(v) > 0)), "expectancy_r": float(np.mean(v)),
                "net_r": float(np.sum(v))} for k, v in sorted(out.items())}


def rr_sweep(df, signals, costs, tf, grid=RR_GRID, exits=None, min_sample=100, start=0, end=None, regime=None) -> pd.DataFrame:
    rows = []
    for rr in grid:
        m = metrics(simulate(df, signals, rr, costs, tf, exits, start, end, regime), min_sample)
        rows.append({"rr": rr, **{k: m.get(k) for k in ("trades", "win_rate", "expectancy_r", "net_r", "profit_factor",
                                                        "max_drawdown_r", "sharpe", "status")}})
    return pd.DataFrame(rows)


def _best_rr(table: pd.DataFrame, min_trades: int):
    ok = table[(table["trades"] >= min_trades) & table["expectancy_r"].notna()]
    return None if ok.empty else float(ok.loc[ok["expectancy_r"].idxmax(), "rr"])


def optimize(df, signals, costs, tf, grid=RR_GRID, exits=None, min_sample=100, splits=(0.6, 0.2, 0.2)) -> dict:
    """Pick R:R on the training slice only; validation and out-of-sample slices
    are evaluated once with that choice and never used for selection."""
    n = len(df)
    a, b = int(n * splits[0]), int(n * (splits[0] + splits[1]))
    reg = regimes(df)
    train = rr_sweep(df, signals, costs, tf, grid, exits, min_sample, 0, a, reg)
    seg_min = max(int(min_sample * splits[1]), 1)
    rr = _best_rr(train, min_sample)
    res = {"train_table": train, "chosen_rr": rr, "verdict": "INSUFFICIENT DATA", "segments": {}}
    if rr is None:
        return res
    for name, (s, e) in {"train": (0, a), "validation": (a, b), "out_of_sample": (b, n)}.items():
        res["segments"][name] = metrics(simulate(df, signals, rr, costs, tf, exits, s, e, reg), min_sample if name == "train" else seg_min)
    tr, va, oos = (res["segments"][k] for k in ("train", "validation", "out_of_sample"))
    if "INSUFFICIENT" in va["status"] or "INSUFFICIENT" in oos["status"]:
        res["verdict"] = "INSUFFICIENT DATA (validation / out-of-sample too small)"
    elif tr["expectancy_r"] <= 0:
        res["verdict"] = "REJECTED: no edge in training data"
    elif va["expectancy_r"] <= 0 or oos["expectancy_r"] <= 0:
        res["verdict"] = "REJECTED: edge does not hold out of sample (likely overfit)"
    elif oos["expectancy_r"] < 0.5 * tr["expectancy_r"]:
        res["verdict"] = "WEAK: out-of-sample expectancy under half of training"
    else:
        res["verdict"] = "PASSED out-of-sample check (still requires forward paper testing)"
    return res


def walk_forward(df, signals, costs, tf, train_bars, test_bars, grid=RR_GRID, exits=None, min_train_trades=30) -> dict:
    """Rolling re-optimisation: choose R:R on each training window, trade the
    following unseen test window with it, and stitch the test trades together."""
    reg, trades, windows, s = regimes(df), [], [], 0
    while s + train_bars + test_bars <= len(df):
        a, b = s + train_bars, s + train_bars + test_bars
        rr = _best_rr(rr_sweep(df, signals, costs, tf, grid, exits, min_train_trades, s, a, reg), min_train_trades)
        w = simulate(df, signals, rr, costs, tf, exits, a, b, reg) if rr is not None else []
        windows.append({"test_start": df.index[a], "rr": rr, "trades": len(w), "net_r": float(sum(t.r for t in w))})
        trades += w
        s += test_bars
    return {"windows": windows, "trades": trades}
