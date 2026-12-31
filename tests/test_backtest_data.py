import numpy as np
import pandas as pd
import pytest

from vestbot import backtest as bt
from vestbot.backtest import Costs, ExitRules, simulate, metrics
from vestbot.core import Direction, Signal
from vestbot.data import validate, resample, htf_bias, normalize, DataError, closed_only
from vestbot.strategies import detect
from conftest import candles


def sig(d, bar, direction=Direction.LONG, entry=100.0, stop=99.0):
    return Signal("t.t", "g", "X", "5m", direction, bar, d.index[bar], entry, stop, "test")


def test_fill_at_next_open_and_target():
    d = candles([(100, 100, 100, 100), (100, 100.5, 99.5, 100.2), (100.2, 102.5, 100.1, 102.3), (102, 103, 101, 102)])
    t = simulate(d, [sig(d, 0)], 2.0, Costs(), "5m")[0]
    assert (t.entry, t.exit, t.reason, t.r) == (100.0, 102.0, "target", 2.0) and t.entry_time == d.index[1]


def test_stop_first_when_both_hit_and_gap_through_stop():
    d = candles([(100, 100, 100, 100), (100, 103, 98.5, 101), (101, 101, 101, 101)])
    t = simulate(d, [sig(d, 0)], 2.0, Costs(), "5m")[0]
    assert t.reason == "stop" and t.r == -1.0
    d2 = candles([(100, 100, 100, 100), (100, 100.2, 99.5, 99.8), (97, 97.5, 96.5, 97)])
    t2 = simulate(d2, [sig(d2, 0)], 2.0, Costs(), "5m")[0]
    assert t2.exit == 97.0 and t2.r == pytest.approx(-3.0)      # gap fills at the open, worse than the stop


def test_costs_make_stop_out_about_minus_one_r_and_reduce_wins():
    d = candles([(100, 100, 100, 100), (100, 100.5, 99.5, 100.2), (100.2, 104, 100.1, 103)])
    c = Costs(commission_bps=5, spread=0.04, slippage=0.01, funding_bps_per_8h=1)
    win = simulate(d, [sig(d, 0)], 2.0, c, "5m")[0]
    assert win.entry == pytest.approx(100.03) and 1.5 < win.r < 2.0
    d2 = candles([(100, 100, 100, 100), (100, 100.2, 98.5, 99), (99, 99, 99, 99)])
    lose = simulate(d2, [sig(d2, 0)], 2.0, c, "5m")[0]
    assert lose.r == pytest.approx(-1.0, abs=0.02)


def test_short_side_and_no_overlapping_trades():
    d = candles([(100, 100, 100, 100), (100, 100.5, 99.5, 99.8), (99.8, 100, 97.5, 98), (98, 98, 98, 98)])
    s1, s2 = sig(d, 0, Direction.SHORT, 100, 101), sig(d, 0, Direction.SHORT, 100, 101)
    tr = simulate(d, [s1, s2], 2.0, Costs(), "5m")
    assert len(tr) == 1 and tr[0].reason == "target" and tr[0].r == 2.0


def test_breakeven_and_partial_only_tighten():
    rows = [(100, 100, 100, 100), (100, 101.2, 99.8, 101), (101, 101.1, 99.9, 100.2), (100, 100, 100, 100)]
    d = candles(rows)
    t = simulate(d, [sig(d, 0)], 3.0, Costs(), "5m", ExitRules(breakeven_at_r=1.0))[0]
    assert t.reason == "trailed_stop" and t.r == 0.0
    p = simulate(d, [sig(d, 0)], 3.0, Costs(), "5m", ExitRules(breakeven_at_r=1.0, partial_at_r=1.0))[0]
    assert p.r == pytest.approx(0.5)


def test_metrics_and_min_sample(df):
    tr = simulate(df, detect("trend.donchian", df, "X", "5m"), 2.0, Costs(1, 0.02, 0.01), "5m")
    m = metrics(tr, min_sample=10_000)
    assert m["status"] == "INSUFFICIENT DATA"
    m = metrics(tr, min_sample=30, start_balance=10_000)
    r = np.array([t.r for t in tr])
    assert m["trades"] == len(tr) and m["expectancy_r"] == pytest.approx(r.mean()) and m["win_rate"] == pytest.approx((r > 0).mean())
    assert m["max_drawdown_r"] >= 0 and 0 <= m["max_drawdown_pct"] < 1 and "INSUFFICIENT" not in m["status"]
    assert metrics([], 5)["status"] == "INSUFFICIENT DATA"
    assert sum(v["trades"] for v in bt.breakdown(tr, "session").values()) == len(tr)


def test_optimize_selects_on_train_only_and_walk_forward(df):
    s = detect("trend.donchian", df, "X", "5m")
    c = Costs(1, 0.02, 0.01)
    res = bt.optimize(df, s, c, "5m", min_sample=20)
    assert res["chosen_rr"] in bt.RR_GRID and len(res["train_table"]) == 19 and bt.RR_GRID[0] == 0.5 and bt.RR_GRID[-1] == 5.0
    # the choice must not change when everything after the training slice is altered
    cut = int(len(df) * 0.6)
    res2 = bt.optimize(df, [x for x in s if x.bar < cut - 1], c, "5m", min_sample=20)
    assert res2["chosen_rr"] == res["chosen_rr"]
    seg = res["segments"]
    assert seg["train"]["trades"] + seg["validation"]["trades"] + seg["out_of_sample"]["trades"] > 0
    wf = bt.walk_forward(df, s, c, "5m", 2000, 500, min_train_trades=10)
    assert len(wf["windows"]) == 6 and all(t.entry_time >= df.index[2000] for t in wf["trades"])


def test_validation_gaps_bad_rows_stale():
    d = candles([(1, 2, 0.5, 1.5)] * 10)
    q = validate(d.drop(d.index[[3, 4]]), "5m")
    assert q.missing == 2 and len(q.gaps) == 1 and q.ok
    bad = d.copy()
    bad.iloc[2, bad.columns.get_loc("high")] = 0.1
    assert validate(bad, "5m").bad_rows == 1 and not validate(bad, "5m").ok
    now = d.index[-1] + pd.Timedelta(minutes=5)
    assert not validate(d, "5m", now).stale and validate(d, "5m", now + pd.Timedelta(minutes=30)).stale
    assert len(closed_only(d, "5m", d.index[-1] + pd.Timedelta(minutes=2))) == 9   # forming candle dropped


def test_normalize_and_resample_and_htf_bias_is_causal(df):
    raw = pd.DataFrame({"Timestamp": [1767571200000, 1767571500000], "Open": [1, 2], "High": [2, 3], "Low": [0, 1], "Close": [1.5, 2.5]})
    n = normalize(raw)
    assert str(n.index.tz) == "UTC" and list(n.columns) == ["open", "high", "low", "close", "volume"]
    with pytest.raises(DataError):
        normalize(pd.DataFrame({"time": [1], "open": [1]}))
    h = resample(df, "1h")
    assert h["high"].iloc[1] == df["high"].iloc[12:24].max() if df.index[0].minute == 0 else True
    full = htf_bias(df, "5m", "1h")
    part = htf_bias(df.iloc[:3000], "5m", "1h")
    assert (full[:3000] == part).all() and set(np.unique(full)) <= {-1, 0, 1}


def test_fast_path_equals_bar_by_bar_loop(df):
    c = Costs(commission_bps=4, spread_bps=2, slippage_bps=1, funding_bps_per_8h=1)
    for key in ("ict.fvg", "trend.donchian", "mean_reversion.rsi"):
        s = detect(key, df, "X", "5m")
        for rr in (0.5, 2.0, 5.0):
            fast = simulate(df, s, rr, c, "5m", start=500, end=4500)
            slow = simulate(df, s, rr, c, "5m", start=500, end=4500, _force_slow=True)
            assert len(fast) == len(slow) > 10
            assert [(t.entry_time, t.exit_time, t.reason, round(t.r, 9)) for t in fast] == \
                   [(t.entry_time, t.exit_time, t.reason, round(t.r, 9)) for t in slow]


def test_relative_costs():
    c = Costs(commission_bps=4, spread_bps=2, slippage_bps=1)
    assert c.half(50_000) == pytest.approx(10.0) and c.round_trip(50_000) == pytest.approx(60.0)   # 12 bps round trip
