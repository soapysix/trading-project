import numpy as np
import pandas as pd
import pytest

from vestbot.core import Bars, Direction, swing_points
from vestbot.data import SyntheticFeed
from vestbot.strategies import REGISTRY, detect, resolve
from vestbot.strategies.ict import fvg_zones
from conftest import candles

IMPLEMENTED = [k for k, s in REGISTRY.items() if s.fn]


def run(key, d):
    with np.errstate(all="ignore"):
        return detect(key, d, "SIM-PERP", "5m")


@pytest.mark.parametrize("key", IMPLEMENTED)
def test_setup_is_causal_and_valid(key, df):
    """No look-ahead / repainting: signals on a prefix equal the full run's signals inside that prefix."""
    full = run(key, df)
    assert full, f"{key} never fires on 5000 bars - definition is probably broken"
    for cut in (2500, 3777):
        a = [(s.bar, s.direction, s.entry, s.stop) for s in full if s.bar < cut]
        b = [(s.bar, s.direction, s.entry, s.stop) for s in run(key, df.iloc[:cut])]
        assert a == b
    for s in full:
        assert s.direction.sign * (s.entry - s.stop) > 0, "stop must be on the losing side of entry"
        assert s.entry == df["close"].iloc[s.bar] and s.time == df.index[s.bar]


def test_both_directions_fire(df):
    for key in ("ict.fvg", "trend.ema_cross", "mean_reversion.rsi", "breakout.asian_range"):
        dirs = {s.direction for s in run(key, df)}
        assert dirs == {Direction.LONG, Direction.SHORT}, key


def test_stubs_are_not_claimed_implemented():
    for key in ("orderflow.cvd", "ict.smt_divergence", "elliott.impulse", "harmonic.gartley"):
        assert REGISTRY[key].fn is None and REGISTRY[key].status != "implemented"
        with pytest.raises(NotImplementedError):
            detect(key, pd.DataFrame())
    assert "orderflow.cvd" not in resolve("ict") and resolve("ict.fvg") == ["ict.fvg"]
    with pytest.raises(KeyError):
        resolve("nonsense")


def test_swings_only_known_after_confirmation():
    h = np.array([1, 2, 5, 2, 1, 1, 1, 1.0])
    l = h - 0.5
    s = swing_points(h, l, 2)
    assert np.isnan(s.sh[3]) and s.sh[4] == 5 and s.shi[4] == 2   # pivot at bar 2 known only at bar 4


def test_fvg_zone_hand_built():
    flat = [(100, 100.5, 99.5, 100)] * 20
    rows = flat + [(100, 100.4, 99.8, 100.2),      # i-2: high 100.4
                   (100.2, 103.2, 100.1, 103.0),   # displacement candle
                   (103.0, 103.5, 101.5, 103.2)]   # i: low 101.5 > 100.4 -> gap [100.4, 101.5]
    b = Bars(candles(rows))
    z = fvg_zones(b, {"disp_atr": 1.0})
    assert [(i, lo, hi, st) for i, lo, hi, st, _ in z] == [(22, 100.4, 101.5, 100.1)]


def test_fvg_retest_signal_and_mirror():
    flat = [(100, 100.5, 99.5, 100)] * 20
    up = flat + [(100, 100.4, 99.8, 100.2), (100.2, 103.2, 100.1, 103.0), (103.0, 103.5, 101.5, 103.2),
                 (103.2, 103.4, 101.2, 102.0)]      # trades back into the gap, closes above its low
    sig = detect("ict.fvg", candles(up), params={"warmup": 0})
    assert len(sig) == 1 and sig[0].direction is Direction.LONG and sig[0].bar == 23
    assert sig[0].entry == 102.0 and sig[0].stop < 100.1
    down = [(200 - o, 200 - l, 200 - h, 200 - c) for o, h, l, c in up]   # mirror image -> short
    s2 = detect("ict.fvg", candles(down), params={"warmup": 0})
    assert len(s2) == 1 and s2[0].direction is Direction.SHORT and s2[0].entry == 98.0 and s2[0].stop > 99.9


def test_session_filter_and_synthetic_feed_is_stable(df):
    s = run("ict.liquidity_sweep", df)
    f = detect("ict.liquidity_sweep", df, params={"sessions": [(7, 10)]})
    assert 0 < len(f) < len(s) and all(7 <= x.time.hour < 10 for x in f)
    t = pd.Timestamp("2026-06-20", tz="UTC")
    a = SyntheticFeed().candles("X", "5m", t, 300)
    b = SyntheticFeed().candles("X", "5m", t + pd.Timedelta(hours=5), 5000)
    pd.testing.assert_frame_equal(a, b.loc[a.index])   # history never changes as time advances
