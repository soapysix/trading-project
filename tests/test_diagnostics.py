import shutil
import sys

import numpy as np
import pytest

from vestbot import backtest as bt
from vestbot.config import ROOT
from vestbot.core import atr
from vestbot.strategies import detect

pytestmark = pytest.mark.skipif(not shutil.which("cc"), reason="needs a C compiler")


@pytest.fixture
def ds(tmp_path):
    sys.path.insert(0, str(ROOT / "scripts" / "diagnostics"))
    import common
    import pandas as pd
    rng = np.random.default_rng(3)
    c = 100 * np.exp(np.cumsum(rng.normal(0, .003, 4000)))
    o = np.r_[100, c[:-1]]
    h, l = np.maximum(o, c) * (1 + rng.random(4000) * .002), np.minimum(o, c) * (1 - rng.random(4000) * .002)
    df = pd.DataFrame(dict(open=o, high=h, low=l, close=c, volume=1.), index=pd.date_range("2026-01-01", periods=4000, freq="1h", tz="UTC"))
    f = tmp_path / "T_1h.npz"
    np.savez(f, o=o, h=h, l=l, c=c, v=np.ones(4000), atr=atr(h, l, c), t=df.index.as_unit("s").asi8)
    return common, common.DS(f), df


def test_engine_equals_simulator(ds):
    common, d, df = ds
    costs = dict(commission_bps=1., spread_bps=1., slippage_bps=1., funding_bps_per_8h=1.)
    s = detect("trend.donchian", df, "T", "1h")
    a = np.array([x.bar for x in s], np.int32), np.array([x.direction.sign for x in s], np.int32), np.array([x.stop for x in s])
    for ex, kw in ((None, {}), (bt.ExitRules(breakeven_at_r=1.), dict(be=1.)), (bt.ExitRules(trail_atr=2.), dict(trail=2.))):
        t = bt.simulate(df, s, 2., bt.Costs(**costs), "1h", ex)
        m = d.sim(*a, 2., common.cost_vec(costs, 60), **kw)
        assert len(t) == len(m) > 50 and np.allclose([x.r for x in t], m[:, 1])
        assert np.allclose(m[:, 2] - m[:, 3:7].sum(1), m[:, 1])            # the cost parts add up to the net result


def test_control_entries_are_always_later_and_keep_direction_mix(ds):
    common, d, _ = ds
    bar = np.arange(500, 600, dtype=np.int32)
    sg = np.ones(100, np.int32)
    b, g, st = d.shuffle(bar, sg, d.c[bar] - d.atr[bar], np.random.default_rng(1))
    assert b.min() >= 524 and b.max() <= 599 + 24 * 5 and (g == 1).all()
    assert np.allclose((d.c[b] - st) / d.atr[b], 1)
