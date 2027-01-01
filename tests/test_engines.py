import ast

import numpy as np
import pandas as pd
import pytest

from vestbot.scalper.data import STEP, Day
from vestbot.scalper.sim import Book
from vestbot.scalpers import flow, kit, plan, sim

T0 = int(pd.Timestamp("2026-11-17", tz="UTC").timestamp() * 1000)


def market(seed, n=17280):
    """Random market with trends, ranges, bursts and sweeps, so that every engine has something to react to."""
    r = np.random.default_rng(seed)
    vol = 0.02 * np.exp(np.repeat(r.normal(0, 0.5, n // 240 + 1), 240)[:n])
    drift = np.repeat(r.choice([-0.25, 0, 0, 0, 0.25], n // 180 + 1), 180)[:n]
    z = r.standard_t(3, n)
    jump = np.zeros(n)
    for i in r.integers(0, n - 20, 400):
        s = r.choice([-1, 1])
        jump[i:i + 4] += s * r.uniform(1, 3)
        jump[i + 4:i + 10] -= s * r.uniform(0, 1.5)
    step = vol * (drift + z * 0.7 + jump)
    c = 100 + np.cumsum(step)
    o = np.r_[100, c[:-1]]
    w = np.abs(r.normal(0, 0.5, (2, n))) * vol
    act = np.exp(r.normal(0, 0.6, n)) * (1 + np.abs(step) / vol)
    share = np.clip(0.5 + 0.12 * step / vol + r.normal(0, 0.15, n), 0.02, 0.98)
    h, l = np.maximum(o, c) + w[0], np.minimum(o, c) - w[1]
    return dict(t=T0 + np.arange(n) * STEP, o=o, h=h, l=l, c=c, n=np.full(n, 9), buy=act * share, sell=act * (1 - share), pv=act * (h + l) / 2)


@pytest.fixture(scope="module")
def markets():
    return [market(s) for s in range(4)]


@pytest.fixture(scope="module")
def found(markets):
    S = kit.load_all()
    ctx = [kit.Context(c) for c in markets]
    return S, ctx, {n: [kit.signals(s, x) for x in ctx] for n, s in S.items()}


def cut(c, i):
    return {k: v[:i] for k, v in c.items()}


def test_twelve_engines_with_their_own_settings(found):
    S = found[0]
    assert len(S) == 12 and list(S) == kit.ORDER
    for n, s in S.items():
        g = s.config
        assert {"title", "idea", "regimes", "bias", "primary", "max_hold_s", "max_cost_r", "params"} <= set(g)
        assert set(g["regimes"]) <= set(kit.REGIMES[:5]) and len(g["regimes"]) < 5 and g["primary"] in ("1R", "1.5R", "2R")
        tree = ast.parse((kit.DIR / n / "strategy.py").read_text())
        froms = {(a.level, a.module) for a in ast.walk(tree) if isinstance(a, ast.ImportFrom)}
        assert froms <= {(3, "kit")}, n                              # no engine may use another one, ICT, SMC or Wyckoff


@pytest.mark.parametrize("name", kit.ORDER)
def test_engine_fires_in_its_regimes_with_valid_levels(found, name):
    S, ctx, R = found
    sig = [(x, k) for k, r in enumerate(R[name]) for x in r[0]]
    assert sig, name
    for s, k in sig:
        assert s.side * (s.close - s.stop) > 0 and s.side * (s.target - s.close) > 0
        i = (s.time - T0) // STEP - 1
        view = s.regime if s.side > 0 else {"trend_up": "trend_down", "trend_down": "trend_up"}.get(s.regime, s.regime)
        assert view in S[name].config["regimes"] and kit.REGIMES[ctx[k].regime[i]] == s.regime


@pytest.mark.parametrize("name", kit.ORDER)
def test_engine_never_uses_the_future(found, markets, name):
    """Cutting the data right after a signal, or at random places, changes nothing that was already known."""
    S, _, R = found
    for c, (sig, rule) in zip(markets[:2], R[name]):
        cuts = [(s.time - T0) // STEP for s in sig[:: max(1, len(sig) // 4)]][:4] + [9001, 15000]
        for i in cuts:
            a, ra = kit.signals(S[name], kit.Context(cut(c, int(i))))
            end = T0 + int(i) * STEP
            assert a == [s for s in sig if s.time <= end]
            for side in (1, -1):
                assert list(ra[side]) == [t for t in rule[side] if t <= end]


@pytest.mark.parametrize("name", kit.ORDER)
def test_shorts_mirror_longs(found, markets, name):
    S, _, R = found
    c = markets[0]
    m = dict(c, o=-c["o"], h=-c["l"], l=-c["h"], c=-c["c"], buy=c["sell"], sell=c["buy"], pv=-c["pv"])
    a = {(s.time, -s.side, round(-s.stop, 6), round(-s.target, 6)) for s in kit.signals(S[name], kit.Context(m))[0]}
    assert a == {(s.time, s.side, round(s.stop, 6), round(s.target, 6)) for s in R[name][0][0]}


def test_regime_classifier():
    def m(c, w):
        c = np.asarray(c, float)
        o = np.r_[c[0], c[:-1]]
        return dict(o=o, c=c, h=np.maximum(o, c) + w, l=np.minimum(o, c) - w)
    n = np.arange(200)
    last = lambda x: kit.REGIMES[kit.regime_1m(x)[0][-1]]
    assert last(m(100 + 0.1 * n, 0.05)) == "trend_up" and last(m(100 - 0.1 * n, 0.05)) == "trend_down"
    assert last(m(100 + 0.1 * (n % 2), 0.05)) == "range"
    assert last(m(100 + 0.1 * (n % 2), np.where(n > 185, 0.5, 0.05))) == "high_vol"
    assert kit.REGIMES[kit.regime_1m(m(100 + 0.1 * n, 0.05))[0][100]] == "unknown"


def test_higher_timeframes_use_completed_candles_only(markets):
    c = markets[0]
    x = kit.Context(c)
    for i in (5000, 5001, 5007, 5011):
        assert x.regime[i] == kit.Context(cut(c, i + 1)).regime[-1] and x.bias[i] == kit.Context(cut(c, i + 1)).bias[-1]
    d = {k: v.copy() for k, v in c.items()}
    d["h"][5004:5008] += 50                                          # inside a minute that is not complete at candle 5006
    assert x.a[5006] == kit.Context(d).a[5006] and x.a[5020] != kit.Context(d).a[5020]


def test_session_opens_follow_local_time():
    def opens(day):
        t = int(pd.Timestamp(day, tz="UTC").timestamp() * 1000) + np.arange(17280) * STEP
        z = np.ones(17280)
        x = kit.Context(dict(t=t, o=z, h=z, l=z, c=z, n=z, buy=z, sell=z, pv=z))
        return [(n, str(pd.Timestamp(t[i], unit="ms"))[11:16]) for n, i in x.opens]
    assert opens("2026-07-15") == [("London", "07:00"), ("New York", "13:30")]
    assert opens("2026-11-17") == [("London", "08:00"), ("New York", "14:30")] and opens("2026-11-15") == []


def test_volume_comes_from_trades():
    r = flow.aggregate([T0, T0 + 10, T0 + 6000, T0 + 99000], [10.0, 11.0, 12.0, 1.0], [1.0, 2.0, 3.0, 9.0], [True, False, False, True], T0, 3)
    assert list(r["sell"]) == [1, 0, 0] and list(r["buy"]) == [2, 3, 0] and list(r["pv"]) == [32, 36, 0]


def book(bids, spread=0.1, closes=None):
    """One quote per second; candle closes default to the last bid of each candle."""
    t = T0 + np.arange(len(bids)) * 1000
    b = np.asarray(bids, float)
    c = np.asarray(closes, float) if closes is not None else b[4::5]
    return Book(Day("X", "2026-11-17", "quote", t, b, t, b + spread, dict(t=T0 + np.arange(len(c)) * STEP, c=c)))


def go(b, target="1R", delay=500, fee=0, invalid=None, rule=(), hold=60, stop=99.0, tgt=103.0):
    p, why = sim.plan(b, kit.Signal(T0 + 1000, 1, stop, tgt, invalid, 100.0, "range"), 0.1, fee, 9)
    assert why is None
    return sim.trade(b, p, target, delay, fee, 0, hold, np.array(rule, "int64"))


def test_fills_targets_and_costs():
    up = book([100] * 5 + list(np.linspace(100, 110, 100)))
    a = go(up)
    assert a["entry"] == pytest.approx(100.1) and a["reason"] == "target" and a["goal"] == pytest.approx(101.2) and a["t_in"] == T0 + 1500
    assert go(up, "2R")["goal"] == pytest.approx(102.3) and go(up, "OWN")["goal"] == 103
    down = go(book([100] * 5 + [98] * 100))
    assert down["reason"] == "stop" and down["exit"] == 98 and down["net_r"] == pytest.approx(-2.1 / 1.1)   # a gap costs more than 1R
    for x in (a, down, go(up, fee=5)):
        assert x["gross_r"] - x["cost_r"] == pytest.approx(x["net_r"]) and x["cost_r"] == pytest.approx(x["fee_r"] + x["spread_slip_r"])
    assert go(up, fee=5)["net_r"] < a["net_r"]


def test_delay_applies_to_entry_and_exit():
    b = book(list(100 + 0.05 * np.arange(200)))
    x, y = go(b, delay=0), go(b, delay=1000)
    assert y["entry"] > x["entry"] and y["t_in"] - x["t_in"] == 1000


def test_exit_rule_invalidation_and_time():
    flat = book([100] * 200)
    assert go(flat)["reason"] == "time" and go(flat)["hold_s"] == pytest.approx(60.5)
    r = go(flat, rule=[T0 + 1000, T0 + 20_000])
    assert r["reason"] == "rule" and r["t_out"] == T0 + 20_500        # the firing before the entry does not count
    c = np.full(40, 100.0)
    c[5] = 99.4
    r = go(book([100] * 200, closes=c), invalid=99.5)
    assert r["reason"] == "invalidated" and r["t_out"] == T0 + 30_500
    assert go(book([100] * 30)) == "open at the end of the data"


def test_refusals():
    b = book([100] * 200)
    s = lambda **k: kit.Signal(**{**dict(time=T0 + 1000, side=1, stop=99.0, target=103.0, invalid=None, close=100.0, regime="range"), **k})
    assert sim.plan(b, s(), 0.1, 1, 0.15)[1] == "expected cost too high"
    assert sim.plan(b, s(stop=100.0), 0.1, 1, 9)[1] == "stop too close"
    assert sim.plan(b, s(target=100.05), 0.1, 1, 9)[1] == "own target already reached"


def fake(net, n=12, per=3, system="momentum_burst"):
    r = np.random.default_rng(1)
    rows = []
    for d in pd.date_range("2027-01-05", periods=90):
        for kind, mu, delay in (("signal", net, 500), ("signal", net, 1000), ("control", -0.2, 500)):
            rows += [dict(system=system, sample="filtered", target="1.5R", delay=delay, kind=kind, date=str(d.date()), t_out=d.value, net_r=mu + r.normal(0, 1), gross_r=0, cost_r=0, fee_r=0, spread_slip_r=0, hold_s=1) for _ in range(per)]
    return pd.DataFrame(rows)


def test_decision_rule():
    j = lambda x, now="2027-07-02": plan.judge(x, pd.Timestamp(now, tz="UTC"))["momentum_burst"]["verdict"]
    assert j(fake(1.0), "2027-06-30").startswith("WAIT") and j(fake(1.0)).startswith("PASSED ON TRADE PRICES")
    assert j(fake(-0.3)).startswith("REJECTED") and j(fake(0.05)) == "NOT CONFIRMED" and j(fake(1.0, per=1)) == "INSUFFICIENT DATA"
    old = fake(1.0).assign(date="2026-12-20")
    assert j(old) == "INSUFFICIENT DATA"                             # December never counts


def test_new_data_needs_the_freeze(monkeypatch, tmp_path):
    monkeypatch.setattr(plan, "FILE", tmp_path / "x.json")
    with pytest.raises(Exception, match="not frozen"):
        flow.build("BTCUSDT", "2026-12-01", out=tmp_path)


def test_report_ranking_and_record(monkeypatch, tmp_path):
    from click.testing import CliRunner

    from vestbot.cli import main
    from vestbot.scalpers import backtest as bt, report as er
    T = pd.concat([fake(0.3), fake(-0.3, system="fib_pullback").assign(target="2R")]).assign(t=T0, symbol="X", regime="range", reason="time")
    info = [dict(system=n, signals=5, rejected={"expected cost too high": 2}) for n in kit.ORDER]
    r = er.results((T, info, [], pd.DataFrame([dict(date="2026-12-01", **{k: 0.2 for k in kit.REGIMES})])), workers=1)
    D = {"december": r}
    k = er.ranking(r, plan.judge(T.iloc[:0], pd.Timestamp("2027-01-02", tz="UTC")), D)
    assert list(k.name[:2]) == ["momentum_burst", "fib_pullback"] and k.status[0] == "Not promoted: unproven" and "loses after costs" in k.status[1]
    monkeypatch.setattr(er, "HOME", tmp_path)
    monkeypatch.setattr(er, "DAYS", tmp_path / "days")
    er.save("december", r)
    out = tmp_path / "out"
    x = CliRunner().invoke(main, ["engines", "dashboard", "--out", str(out)])
    assert x.exit_code == 0, x.output
    assert len(list(out.glob("*.md"))) == 12 and "/*DATA*/" not in (out / "dashboard.html").read_text()
    assert CliRunner().invoke(main, ["engines", "status"]).exit_code == 0
    (tmp_path / "days").mkdir()
    (tmp_path / "days" / "BTCUSDT_2026-12-01.pkl.gz").write_bytes(b"x")
    monkeypatch.setattr(bt, "run_day", lambda a: pytest.fail("a stored day was recomputed"))
    assert er._day(("BTCUSDT", "2026-12-01")) == "kept"


def test_other_systems_are_untouched():
    from vestbot.platform import freeze
    from vestbot.retest import run as gold
    from vestbot.retest_silver import run as silver
    from vestbot.scalper import plan as scalp
    assert [m.changed() for m in (freeze, scalp, gold, silver, plan)] == [[]] * 5
