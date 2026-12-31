"""The ten systems: independence, causality, simulator arithmetic, portfolio limits, freeze gate."""
import json
import re

import numpy as np
import pandas as pd
import pytest

from vestbot.backtest import Costs
from vestbot.config import ROOT, ConfigError
from vestbot.core import Direction
from vestbot.data import SyntheticFeed, resample
from vestbot.platform import evaluate as ev, flow, freeze, portfolio as pf
from vestbot.platform.base import SYSTEMS, Entry, Exit, Frame, System, frame_of, load_all, params_for, signals, simulate

T0 = pd.Timestamp("2026-07-01", tz="UTC")
ALL = load_all()
SINGLE = [(s, e) for s in ALL.values() if s.name != "stat_arb" for e in s.entries.values()]


def candles(sym="A", tf="15m", n=2500):
    df = SyntheticFeed().candles(sym, tf, pd.Timestamp("2026-08-20", tz="UTC"), n).copy()
    df["volume"] *= np.random.default_rng(len(sym) + ord(sym[0])).lognormal(0, .6, len(df))      # bursts, so volume rules fire too
    return df


def fake_flow(df, seed=0):
    r = np.random.default_rng(seed)
    f = pd.DataFrame({k: r.gamma(1.2, 100, len(df)) for k in ("buy", "sell", "buy_low", "sell_low", "buy_high", "sell_high")}, index=df.index)
    f["stack_buy"], f["stack_sell"] = r.integers(0, 5, len(df)), r.integers(0, 5, len(df))
    f["stack_buy_px"] = f["stack_sell_px"] = f["poc"] = df.low + (df.high - df.low) * r.random(len(df))
    return f


def frame(n=None):
    df, q = candles(), candles("B")
    f = fake_flow(df)
    return Frame("X", "15m", df[:n], q[:n], f[:n])


@pytest.fixture(scope="module")
def frames():
    return frame(), {c: frame(c) for c in (900, 1711, 2203)}


def test_ten_separate_systems():
    assert list(ALL) == SYSTEMS and len(SYSTEMS) == 10
    for n in SYSTEMS:
        d = ROOT / "vestbot" / "systems" / n
        assert (d / "strategy.py").exists() and (d / "config.json").exists()
        src = (d / "strategy.py").read_text()
        for other in SYSTEMS:                                   # no system imports, or waits for, another system
            assert not re.search(rf"systems[./ ]+(import )?{other}\b|from \.\.{other}\b", src)
        assert ALL[n].entries and ALL[n].config["risk"]["risk_per_trade"] <= 0.0025


@pytest.mark.parametrize("s,e", SINGLE, ids=[f"{s.name}.{e.name}" for s, e in SINGLE])
def test_entries_and_exits_are_causal(s, e, frames):
    full, cut = frames
    with np.errstate(all="ignore"):
        a = signals(s, e, full)
        for c, fr in cut.items():
            b = signals(s, e, fr)
            assert [x[:4] for x in a if x[0] < c] == [x[:4] for x in b]
            p = params_for(s, e)
            for d in Direction:
                x, y = s.exit(full.b[d], p, e.name), s.exit(fr.b[d], p, e.name)
                for k in ("trail", "flag"):
                    if getattr(x, k) is not None:
                        np.testing.assert_allclose(np.asarray(getattr(x, k)[:c], float), np.asarray(getattr(y, k), float), rtol=1e-7, atol=1e-7)


def test_every_rule_can_fire():
    with np.errstate(all="ignore"):
        frs = [frame()] + [Frame(k, tf, candles(k, tf, 12000), candles(k + "q", tf, 12000), fake_flow(candles(k, tf, 12000), 1)) for k, tf in (("C", "15m"), ("D", "1h"))]
        silent = [f"{s.name}.{e.name}" for s, e in SINGLE if not any(signals(s, e, f) for f in frs)]
    assert silent == []


def one(prices, exit_, stop, costs=Costs(), tgt=None, side=Direction.LONG):
    o, h, l, c = zip(*prices)
    df = pd.DataFrame(dict(open=o, high=h, low=l, close=c, volume=1.0), index=pd.date_range(T0, periods=len(o), freq="1h")).astype(float)
    s = System("t", "t", lambda b, p, n: exit_(b), config={"filters": {"max_cost_r": 1.0}})
    e = Entry("e", None, ("long", "short"), "", {})
    return simulate(s, e, Frame("M", "1h", df), costs, [(0, side, stop, tgt, "x")])


def test_simulator_fills():
    bars = [(100, 101, 99, 100), (100, 101, 99.5, 100), (100, 105, 97, 104), (104, 105, 103, 104)]
    t = one(bars, lambda b: Exit(rr=2), 98.0)[0]                    # stop and target in one bar: the stop counts
    assert t["exit_reason"] == "stop" and t["net_r"] == pytest.approx(-1)
    gap = [(100, 101, 99, 100), (100, 101, 99.5, 100), (95, 96, 94, 95)]
    assert one(gap, lambda b: Exit(rr=2), 98.0)[0]["net_r"] == pytest.approx(-2.5)
    t = one([(100, 101, 99, 100), (100, 103, 99, 102), (102, 105, 101, 104)], lambda b: Exit(rr=2), 98.0)[0]
    assert t["exit_reason"] == "target" and t["net_r"] == pytest.approx(2)
    t = one([(100, 101, 99, 100)] + [(100, 101, 99, 100)] * 6, lambda b: Exit(max_bars=3), 98.0)[0]
    assert t["exit_reason"] == "time" and t["bars"] == 4            # filled at the open of the bar after the third
    t = one([(100, 101, 99, 100), (100, 104, 100, 103), (103, 104, 101, 102)], lambda b: Exit(trail=b.c - 1.5), 98.0)[0]
    assert t["exit_reason"] == "trail" and t["exit"] == pytest.approx(101.5)
    assert one(bars, lambda b: Exit(rr=2), 98.0)[0]["status"] == "closed"
    assert one([(100, 101, 99, 100), (100, 101, 99.5, 100)], lambda b: Exit(rr=2), 98.0)[0]["status"] == "open"


def test_costs_add_up_and_short_mirrors_long():
    c = Costs(commission_bps=1, funding_bps_per_8h=1, spread_bps=2, slippage_bps=1)
    up = [(100, 101, 99, 100), (100, 103, 99, 102), (102, 109, 101, 108)]
    dn = [(100, 101, 99, 100), (100, 101, 97, 98), (98, 99, 91, 92)]
    a, b = one(up, lambda b: Exit(rr=2), 98.0, c)[0], one(dn, lambda b: Exit(rr=2), -102.0, c, side=Direction.SHORT)[0]
    for t in (a, b):
        assert t["net_r"] == pytest.approx(t["gross_r"] - t["spread_r"] - t["slippage_r"] - t["commission_r"] - t["funding_r"])
        assert t["net_r"] < t["gross_r"]
    assert a["net_r"] == pytest.approx(b["net_r"], abs=0.02)
    stop = one([(100, 101, 99, 100), (100, 100.5, 97, 97.5)], lambda b: Exit(rr=2), 98.0, c)[0]
    assert stop["net_r"] == pytest.approx(-1, abs=0.02)


def pair_frames(n=2500, seed=3):
    r = np.random.default_rng(seed)
    com, sp = np.cumsum(r.normal(0, .004, n)), np.zeros(n)
    for i in range(1, n):
        sp[i] = .95 * sp[i - 1] + r.normal(0, .003)
    ix = pd.date_range(T0, periods=n, freq="1h")
    mk = lambda x: pd.DataFrame(dict(open=np.r_[x[0], x[:-1]], high=x * 1.001, low=x * .999, close=x, volume=1.0), index=ix)
    return {"A": mk(100 * np.exp(com + sp)), "B": mk(50 * np.exp(com)), "C": mk(20 * np.exp(com + r.normal(0, .004, n).cumsum() * .5))}


PC = dict(pairs=[["A", "B"]], groups={"g": ["A", "B", "C"]}, exit={"stop_sd": 1.5}, disabled_entries=[], filters=dict(max_cost_r=.5, min_bars=1000, min_synchronized=.98))


def test_pairs_are_causal_two_legged_and_find_a_planted_spread():
    from vestbot.systems.stat_arb.strategy import RULES, run_pairs
    f, c = pair_frames(), {k: Costs(commission_bps=1) for k in "ABC"}
    full, sync = run_pairs(f, PC, c)
    part, _ = run_pairs({k: v[:1800] for k, v in f.items()}, PC, c)
    end = f["A"].index[1799]
    key = lambda t: (t["setup"], t["market"], t["side"], t["entry_time"], round(t["net_r"], 9))
    assert {key(t) for t in full if t["exit_time"] <= end} == {key(t) for t in part if t["status"] == "closed"}
    assert sync[0]["synchronized"] == 1 and all("|" in t["market"] for t in full)
    x = frame_of(full)
    assert set(x.setup) >= set(RULES) - {"correlation_divergence"}
    assert x[x.setup == "spread_reversion"].net_r.mean() > 0.2      # this spread really does mean-revert


def test_unsynchronized_pairs_are_refused():
    from vestbot.systems.stat_arb.strategy import run_pairs
    f = pair_frames()
    f["B"] = f["B"][(f["B"].index.hour >= 13) & (f["B"].index.hour < 20)]
    out, sync = run_pairs(f, {**PC, "groups": {}, "filters": {**PC["filters"], "min_bars": 100}}, {k: Costs() for k in "ABC"})
    assert out == [] and sync[0]["synchronized"] < .5


def test_footprint_from_trades():
    t = T0.value // 10**6
    ms = np.array([0, 1, 2, 300_000 + 5]) + t
    f = flow.bars_from_trades(ms, np.array([100., 100.0, 101., 101.]), np.array([5., 2., 1., 4.]), np.array([True, False, False, True]))
    assert list(f.index) == [T0, T0 + pd.Timedelta("5min")]
    a = f.iloc[0]
    assert (a.buy, a.sell, a.sell_low, a.buy_low, a.buy_high) == (3, 5, 5, 2, 1)
    assert a.poc == pytest.approx(100, abs=.03)


# ------------------------------------------------------------------ portfolio
def mk(system, market, side, start, hours, r, unit=.01):
    s = T0 + pd.Timedelta(hours=start)
    return dict(system=system, setup="x", market=market, tf="1h", side=side, signal_time=s - pd.Timedelta(hours=1), entry_time=s, exit_time=s + pd.Timedelta(hours=hours),
                unit=unit, gross_r=r, net_r=r, bars=hours, status="closed", session="asia", regime="range_lowvol")


LIM = pf.Limits.load()


def test_limits_come_from_the_paper_profile():
    assert (LIM.start, LIM.risk, LIM.max_risk, LIM.max_open_risk, LIM.max_positions, LIM.daily_loss, LIM.floor, LIM.leverage) == (500, .0025, .005, .005, 1, 2.5, 492.5, 1)
    assert drawdown_unverified()


def drawdown_unverified():
    r = json.loads((ROOT / "config" / "paper.json").read_text())
    return r["risk"]["drawdown_confirmed"] is False and r["account"]["drawdown_status"].startswith("UNVERIFIED")


def test_ten_systems_cannot_multiply_exposure():
    x = frame_of([mk(n, f"M{i}", "long", 0, 5, -1) for i, n in enumerate(SYSTEMS)])
    r = pf.replay(x, LIM)
    assert len(r["taken"]) == 1 and r["end"] == pytest.approx(498.75) and r["rejected"]["position limit"] == 9
    two = pf.replay(x, pf.Limits(**{**vars(LIM), "max_positions": 10}))
    assert len(two["taken"]) == 2 and two["max_open_risk"] <= .005 + 1e-6


def test_duplicates_conflicts_and_correlation():
    lim = pf.Limits(**{**vars(LIM), "max_positions": 5})
    rej = lambda rows, corr=None: pf.replay(frame_of(rows), lim, corr)["rejected"]
    assert rej([mk("ict", "M", "long", 0, 5, 1), mk("smc", "M", "long", 1, 5, 1)]) == {"duplicate of an open position": 1}
    assert rej([mk("ict", "M", "long", 0, 5, 1), mk("smc", "M", "short", 0, 5, 1)]) == {"conflict: systems disagree on this market": 2}
    assert rej([mk("ict", "M", "long", 0, 5, 1), mk("smc", "M", "short", 1, 5, 1)]) == {"conflict with an open position": 1}
    assert rej([mk("ict", "M", "long", 0, 5, 1), mk("stat_arb", "Q|M", "long", 1, 5, 1)]) == {"conflict with an open position": 1}
    w = np.random.default_rng(0).normal(0, .01, 90).cumsum()
    c = pd.DataFrame({"A": np.exp(w), "B": np.exp(w * 1.1), "C": np.exp(np.random.default_rng(1).normal(0, .01, 90).cumsum())}, index=pd.date_range("2026-04-01", periods=90, tz="UTC"))
    assert rej([mk("ict", "A", "long", 0, 5, 1), mk("smc", "B", "long", 1, 5, 1)], pf.Correlations(c)) == {"correlated with an open position": 1}
    assert rej([mk("ict", "A", "long", 0, 5, 1), mk("smc", "C", "long", 1, 5, 1)], pf.Correlations(c)) == {}


def test_loss_limits_and_floor():
    r = pf.replay(frame_of([mk("ict", "M", "long", 2 * i, 0, -1) for i in range(6)]), LIM)
    assert len(r["taken"]) == 2                                     # two losses: nothing more that day
    r = pf.replay(frame_of([mk("ict", "M", "long", 24 * i, 1, -1) for i in range(30)]), LIM)
    assert r["halted"] is not None and r["end"] >= LIM.floor and r["max_drawdown"] <= 7.5
    r = pf.replay(frame_of([mk("ict", "M", "long", 0, 2, 1, unit=.001)]), LIM)
    assert r["taken"].money.iloc[0] == pytest.approx(.5)            # a very tight stop: size is cut to 1x exposure, risk falls below 0.25%


def test_manager_pauses_but_never_edits():
    rows = [mk("ict", "M", "long", 6 * i, 1, -.5 if i % 4 else .4) for i in range(200)] + [mk("smc", "M", "long", 6 * i, 1, 1 if i % 2 else -.5) for i in range(200)]
    x, before = frame_of(rows), freeze.fingerprint()
    pp = pf.Manager(LIM).pause_points(x)
    assert "ict" in pp and "smc" not in pp
    st = pf.Manager(LIM).status(x, ["ict", "smc", "trend"], [("ict", "M", "1h", 5), ("smc", "M", "1h", 5)], T0).set_index("system").status
    assert list(st) == ["PAUSED", "ACTIVE", "NO DATA"]
    r = pf.replay(x, LIM, paused={k: v[0] for k, v in pp.items()})
    late = r["taken"][r["taken"].entry_time >= pp["ict"][0]]
    assert "ict" not in set(late.system) and freeze.fingerprint() == before


# ------------------------------------------------------------------ statistics and freeze
def test_statistics():
    assert ev.t_sf(2.0, 10) == pytest.approx(.03669, abs=1e-4) and ev.t_sf(-2.0, 10) == pytest.approx(.96331, abs=1e-4)
    assert ev.max_dd([1, -2, 1, -1.5]) == pytest.approx(2.5)
    h = ev.holm({"a": .004, "b": .03, "c": .5}, .05)
    assert h["a"]["passed"] and not h["b"]["passed"] and h["b"]["needed"] == pytest.approx(.025)
    r = np.random.default_rng(5)                                    # false-positive rate of the day test on noise that clusters by day
    hits = 0
    for _ in range(300):
        d = np.repeat(r.normal(0, 1, 60), 4) + r.normal(0, 1, 240)
        x = frame_of([mk("ict", "M", "long", 6 * i, 1, v) for i, v in enumerate(d)])
        hits += ev.day_test(x)["p"] < .05
    assert hits / 300 < .11


def test_no_confirmation_before_the_decision_date():
    h = ev.hypotheses()
    good = frame_of([{**mk("ict", "M", "long", 0, 1, 1.0 + .1 * (i % 3)), "entry_time": pd.Timestamp("2026-12-01", tz="UTC") + pd.Timedelta(hours=2 * i), "exit_time": pd.Timestamp("2026-12-01", tz="UTC") + pd.Timedelta(hours=2 * i + 1)} for i in range(4000)])
    now = pd.Timestamp("2026-12-31", tz="UTC")
    assert ev.judge(good, now).set_index("system").verdict["ict"].startswith("WAIT")
    late = ev.judge(good, pd.Timestamp(h["looks"][-1]["date"], tz="UTC")).set_index("system").verdict
    assert late["ict"] == "CONFIRMED" and late["trend"] == "INSUFFICIENT DATA"


def test_freeze_gate(tmp_path, monkeypatch):
    from vestbot.platform import runner
    monkeypatch.setattr(freeze, "FILE", tmp_path / "f.json")
    with pytest.raises(ConfigError, match="not frozen"):
        runner.run("prospective")
    freeze.write()
    assert freeze.changed() == []
    with pytest.raises(ConfigError, match="already frozen"):
        freeze.write()
    x = json.loads(freeze.FILE.read_text())
    x["files"]["vestbot/systems/ict/strategy.py"] = "0"
    freeze.FILE.write_text(json.dumps(x))
    with pytest.raises(ConfigError, match="ict"):
        runner.run("prospective")


def test_development_never_reads_unseen_candles(tmp_path):
    from vestbot.platform.runner import CUTOFF, Markets
    df = resample(SyntheticFeed().candles("A", "5m", pd.Timestamp("2026-12-03", tz="UTC"), 2000), "5m")
    df.index.name = "time"
    df.to_csv(tmp_path / "BINANCE-BTCUSDT_5m.csv")
    assert Markets("development", tmp_path).get("BINANCE-BTCUSDT", "5m").index[-1] < CUTOFF


def test_split_adjustment():
    from vestbot import corporate as co
    ix = pd.date_range(T0, periods=6, freq="5min")
    df = pd.DataFrame({k: [800., 808, 800, 100, 101, 100] for k in ("open", "high", "low", "close")} | {"volume": 8.}, index=ix)
    act = [dict(data_symbol="S", time=str(ix[3]), ratio=8)]
    assert co.suspected(df)
    a, n = co.adjust(df, "S", act)
    assert n == 1 and list(a.close) == [100, 101, 100, 100, 101, 100] and a.volume.iloc[0] == 64 and not co.suspected(a)
    assert co.adjust(a, "S", act)[1] == 0 and co.adjust(df, "T", act)[1] == 0      # safe to repeat, other markets untouched
    b = co.adjust_new(df, "S", T0, act)
    assert list(b.close) == [800, 808, 800, 800, 808, 800]


def test_ledger_is_append_only(tmp_path):
    from vestbot.platform.update import ledger
    a = frame_of([mk("ict", "M", "long", 0, 1, .5), mk("ict", "M", "long", 5, 1, -1)])
    assert ledger(a, tmp_path) == [] and ledger(a, tmp_path) == []
    b = pd.concat([a, frame_of([mk("ict", "M", "long", 9, 1, 1)])], ignore_index=True)
    assert ledger(b, tmp_path) == [] and len(pd.read_csv(tmp_path / "ict" / "trades.csv")) == 3
    b.loc[b.index[0], "net_r"] = 9
    assert "1 changed" in ledger(b, tmp_path)[0]
    assert pd.read_csv(tmp_path / "ict" / "trades.csv").net_r.iloc[0] == .5


def test_stuck_account_is_reported_as_stopped():
    from vestbot.platform.report import stopped
    r = pf.replay(frame_of([mk("ict", "M", "long", 24 * i, 1, v) for i, v in enumerate([.45, -1, -1, -1, -1, -1, -1, -1, -1])]), LIM)
    assert stopped(r, LIM) is not None
    assert stopped(pf.replay(frame_of([mk("ict", "M", "long", 0, 1, 1)]), LIM), LIM) is None
