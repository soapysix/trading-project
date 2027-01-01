import json

import numpy as np
import pytest

from vestbot.config import ROOT
from vestbot.scalper import sim
from vestbot.scalper.account import Account, limits
from vestbot.scalper.data import Day, candles
from vestbot.scalper.engine import CFG, signals, to15
from vestbot.scalper.live import Engine

T0 = 1_800_000_000_000 // 86_400_000 * 86_400_000


def walk(seed=1, n=20_000, step=1000, drift=0.0, vol=0.02):
    r = np.random.default_rng(seed)
    t = T0 + 137 + np.arange(n) * step
    p = np.round(100 + np.cumsum(r.normal(drift, vol, n)) + 0.4 * np.sin(np.arange(n) / 400), 2)
    return t, p


def day(seed=1, mode="quote", half=0.01, **k):
    t, p = walk(seed, **k)
    return Day("SOLUSDT", "2020-01-01", mode, t, np.round(p - half, 2), t, np.round(p + half, 2), candles(t, p))


def cut(c, n):
    return {k: v[:n] for k, v in c.items()}


# ---------------------------------------------------------------- candles and signals
def test_candles_use_only_real_trades_and_mark_empty_intervals():
    c = candles(np.array([0, 100, 4999, 5000, 15001]), np.array([1.0, 3, 2, 5, 6]))
    assert list(c["t"]) == [0, 5000, 10000, 15000] and list(c["n"]) == [3, 1, 0, 1]
    assert (c["o"][0], c["h"][0], c["l"][0], c["c"][0]) == (1, 3, 1, 2)
    assert c["o"][2] == c["h"][2] == c["l"][2] == c["c"][2] == 5


def test_15s_candles_are_complete_groups_of_three():
    t = np.arange(5000, 50_000, 5000)                              # starts in the middle of a 15s candle, ends inside one
    p = np.arange(9.0)
    x = to15(dict(t=t, o=p, h=p + 1, l=p - 1, c=p, n=p * 0 + 1))
    assert list(x["end"]) == [30_000, 45_000] and list(x["o"]) == [2, 5] and list(x["h"]) == [5, 8] and list(x["l"]) == [1, 4]


def test_signals_are_causal():
    c = candles(*walk(3))
    full = signals(c)
    assert len(full) > 20 and {s.side for s in full} == {1, -1}
    for n in range(400, len(c["t"]), 97):
        end = c["t"][n - 1] + 5000
        assert signals(cut(c, n)) == [s for s in full if s.time <= end]


def test_live_evaluation_equals_batch():
    c = candles(*walk(4))
    full = {s.time: s for s in signals(c)}
    hit = 0
    for n in range(400, len(c["t"])):
        end = int(c["t"][n - 1]) + 5000
        if end in full or n % 50 == 0:
            g = signals(cut(c, n), only_last=True)
            assert g == ([full[end]] if end in full else [])
            hit += len(g)
    assert hit > 20


def test_rules_hold_on_every_long_signal_and_shorts_mirror():
    t, p = walk(5)
    c = candles(t, p)
    x = to15(c)
    from vestbot.scalper.engine import ema
    f, s = ema(x["c"], 9), ema(x["c"], 21)
    for g in [g for g in signals(c) if g.side > 0]:
        i = np.searchsorted(c["t"], g.time - 5000)
        k = np.searchsorted(x["end"], g.time, "right") - 1
        assert f[k] > s[k] and f[k] > f[k - 1] and s[k] > s[k - 1]
        assert c["c"][i] > f[k] and c["c"][i] > max(c["h"][i - 1], c["h"][i - 2])
        assert 2 <= g.pullback <= 5
        assert g.swing == c["l"][i - g.pullback:i + 1].min()
    m = candles(t, 200 - p)
    a, b = signals(c), signals(m)
    assert [(g.time, g.side) for g in a] == [(g.time, -g.side) for g in b]
    assert np.allclose([g.swing for g in a], [200 - g.swing for g in b])


# ---------------------------------------------------------------- fills
def book(bids, asks, mode="quote"):
    t = np.arange(len(bids)) * 1000
    c = dict(t=np.array([0, 2_000_000]), n=np.array([1, 1]))
    return sim.Book(Day("X", "d", mode, t, np.array(bids, float), t, np.array(asks, float), c))


def plan(**k):
    return dict(dict(t=0, side=1, px=100.0, mid=99.95, spread=0.1, stop=99.0, dist=1.0, cost_r=0.1, tick=0.01), **k)


def test_long_buys_at_the_ask_sells_at_the_bid_and_costs_add_up():
    bids = [99.9] * 3 + [101.2] * 5
    b = book(bids, [x + 0.1 for x in bids])
    r = sim.trade(b, plan(), "1R", 0, 1.0, 0.0)
    assert r["entry"] == 100.0 and r["exit"] == 101.2 and r["reason"] == "target" and r["t_out"] == 3000
    assert r["net_r"] == pytest.approx((1.2 - 1e-4 * 201.2) / 1.02)
    assert r["gross_r"] - r["net_r"] == pytest.approx(r["spread_r"] + r["slip_r"] + r["fee_r"] + r["fund_r"])


def test_stop_slips_through_a_gap_and_delay_worsens_it():
    bids = [99.9, 99.9, 98.9, 98.0, 97.0]
    b = book(bids, [x + 0.1 for x in bids])
    a, d = sim.trade(b, plan(), "2R", 0, 0, 0), sim.trade(b, plan(), "2R", 1000, 0, 0)
    assert a["reason"] == d["reason"] == "stop" and (a["exit"], d["exit"]) == (98.9, 98.0) and d["net_r"] < a["net_r"]


def test_delay_uses_the_later_price_and_missed_entries_are_not_invented():
    bids = [99.9, 100.4, 100.4, 98.0]
    b = book(bids, [x + 0.1 for x in bids])
    assert sim.trade(b, plan(), "TIME90", 1000, 0, 0)["entry"] == 100.5
    assert "through the stop" in sim.trade(b, plan(t=2500), "1R", 500, 0, 0)
    empty = book([99.9], [100.0], "trade")
    assert "no fill" in sim.trade(empty, plan(t=5000), "1R", 0, 0, 0)


def test_time_exit_is_90_seconds():
    b = book([99.9] * 200, [100.0] * 200)
    r = sim.trade(b, plan(), "TIME90", 500, 0, 0)
    assert r["reason"] == "time" and r["hold_s"] == pytest.approx(90.5)


def test_cost_filter_and_invalid_stop():
    b = book([99.9] * 3, [100.0] * 3)
    assert sim.plan_entry(b, 1000, 1, 90.0, 0.01, 1.0)[1] is None
    assert sim.plan_entry(b, 1000, 1, 99.5, 0.01, 1.0)[1] == "expected cost too high"
    assert sim.plan_entry(b, 1000, 1, 100.5, 0.01, 1.0)[1] == "invalid stop distance"
    assert sim.plan_entry(book([99.9], [100.0], "trade"), 9000, 1, 90.0, 0.01, 1.0)[1] == "no fresh bid and ask"


def test_three_entries_per_15_minutes_and_one_position():
    b = book([99.9] * 1500, [100.0] * 1500)
    out, skip = sim.sequence(b, [plan(t=i * 100_000) for i in range(6)] + [plan(t=505_000)], "TIME90", 0, 0, 0)
    assert len(out) == 3 and skip["three entries in 15 minutes"] == 4
    assert sim.sequence(b, [plan(t=0), plan(t=50_000)], "TIME90", 0, 0, 0)[1] == {"position already open": 1}


def test_controls_match_side_and_stop_and_come_later():
    d = day(7)
    b = sim.Book(d)
    vol = np.full(len(d.c["t"]), 1.0)
    p = sim.plan_entry(b, int(d.c["t"][500]), -1, b.at(int(d.c["t"][500]))[0] + 1, 0.01, 1.0)[0]
    q = sim.controls(b, p, 0.01, 1.0, d.c["t"], vol, np.random.default_rng(0))
    assert len(q) == 3 and all(x["side"] == -1 and x["t"] >= p["t"] + 600_000 and x["dist"] / x["px"] == pytest.approx(p["dist"] / p["px"]) for x in q)


# ---------------------------------------------------------------- account
def test_limits_are_the_owners():
    L = limits()
    assert (L["start"], L["risk"], L["cap"], L["open_cap"], L["daily"], L["streak"], L["floor"], L["lev"], L["hard"]) == (500, .0025, .005, .005, 2.5, 2, 492.5, 1, 10)
    assert L["drawdown_confirmed"] is False


def test_account_limits():
    a = Account()
    n, risk = a.approve(T0, 0.01, 3)
    assert (n, risk) == (125, 1.25)
    assert a.approve(T0, 0.0005, 3) == (500, 0.25)                 # 1x cap, risk shrinks
    assert a.approve(T0, 0.0005, 3, min_qty=10, price=100) == "size below the minimum"
    for i in range(3):
        a.opened(T0 + i)
    assert a.approve(T0 + 10, 0.01, 3) == "three entries in 15 minutes"
    assert isinstance(a.approve(T0 + 900_002, 0.01, 3), tuple)
    a.closed(T0, -1.0), a.closed(T0, -1.0)
    assert "two losses" in a.approve(T0 + 86_400_000, 0.01, 3)     # stays paused the next day without a review
    b = Account(auto_resume=True)
    b.closed(T0, -1.0), b.closed(T0, 0.5), b.closed(T0, -2.0)
    assert b.approve(T0 + 1, 0.01, 3) == "daily loss limit"
    b.closed(T0 + 86_400_000, -5.0)
    assert b.s["stopped"] and "emergency" in b.approve(T0 + 9 * 86_400_000, 0.01, 3)


# ---------------------------------------------------------------- live engine
def feed(d, exit_name="1R", delay=500, latency=0, lim=None):
    ev, now = [], [0]
    e = Engine(["SOLUSDT"], {"SOLUSDT": (0.0, 0.0)}, exit_name, delay, lambda k, **v: ev.append((k, v)), lambda: now[0], Account(lim=lim))
    k = d.c["t"][0]
    for t, b, a in zip(d.bt, d.bp, d.ap):
        while t >= k + 5000:                                       # the candle is known once its end has passed
            k += 5000
            now[0] = int(k) + latency
            e.step(now[0])
            e.candle_close(int(k))
        now[0] = max(int(t), now[0])
        e.on_trade("SOLUSDT", int(t), round((a + b) / 2, 2))
        e.on_quote("SOLUSDT", int(t), b, a)
    return ev, e


LOOSE = limits() | dict(streak=10**9, daily=1e9, floor=-1e9)


@pytest.mark.parametrize("exit_name", list(CFG["exits"]))
def test_live_engine_reproduces_the_backtest(exit_name):
    d = day(11, half=0.005, n=16_000, vol=0.1)
    b = sim.Book(d)
    plans = [p for s in signals(d.c) for p, why in [sim.plan_entry(b, s.time, s.side, s.swing, 0.01, 0.0)] if p and why is None]
    want, _ = sim.sequence(b, plans, exit_name, 500, 0.0, 0.0)
    ev, _ = feed(d, exit_name, lim=LOOSE)
    got = [v for k, v in ev if k == "exit"]
    assert len(want) > 10
    n = min(len(want), len(got))
    assert abs(len(want) - len(got)) <= 1
    assert [(w["t"], w["side"], w["reason"], w["entry"], w["exit"]) for w in want[:n]] == [(g["time"], g["side"], g["reason"], g["entry"], g["price"]) for g in got[:n]]
    assert [w["net_r"] for w in want[:n]] == pytest.approx([g["net_r"] for g in got[:n]], abs=0.02)


def test_live_engine_measures_latency_ignores_duplicates_and_respects_limits():
    ev, e = feed(day(11, half=0.005, n=16_000, vol=0.1), latency=300)
    sig, ent, ex = ([v for k, v in ev if k == n] for n in ("signal", "entry", "exit"))
    assert ent and all(v["signal_latency_ms"] == 300 for v in sig) and all(v["fill_delay_ms"] == 800 and v["submit_ms"] == 500 for v in ent)
    assert all(v["confirm_ms"] == 500 for v in ex)
    assert e.acc.s["paused"] and len([v for v in sig if v["reason"] and "two losses" in v["reason"]]) > 0      # stops until reviewed
    from vestbot.scalper.engine import Signal
    g = Signal(5, 1, 1.0, 1.0, 2, "mixed", 0.1, False)
    n = len(ev)
    e.signal("SOLUSDT", g, 5), e.signal("SOLUSDT", g, 5)
    assert [k for k, _ in ev[n:]] == ["signal", "duplicate"]


def test_live_engine_misses_instead_of_inventing_a_fill():
    ev, now = [], [0]
    e = Engine(["SOLUSDT"], {"SOLUSDT": (0.0, 0.0)}, "1R", 500, lambda k, **v: ev.append((k, v)), lambda: now[0])
    e.on_quote("SOLUSDT", 1000, 99.99, 100.0)
    e.order = dict(symbol="SOLUSDT", side=1, signal_t=1000, sent=1000, due=9000, stop=99.0, px=100.0, notional=100.0, risk=1.0)
    e.step(9000), e.step(20_000)
    assert ev[-1][0] == "missed" and e.pos is None


def test_late_trades_never_change_a_closed_candle():
    e = Engine(["SOLUSDT"], {}, "1R", 0, lambda *a, **k: 0, lambda: 0)
    m = e.m["SOLUSDT"]
    m.trade(1000, 10.0), m.trade(6000, 11.0)
    assert m.trade(1500, 99.0) is False and m.done[0][2] == 10.0


# ---------------------------------------------------------------- independence and safety
def test_independent_of_other_systems_and_has_no_live_path():
    for f in (ROOT / "vestbot" / "scalper").glob("*.py"):
        s = f.read_text()
        for bad in ("vestbot.systems", "..systems", "..strategies", "..platform", "vest_ui", "..execution", "playwright", "api_key"):
            assert bad not in s, (f.name, bad)
    for f in (ROOT / "vestbot" / "systems").rglob("*.py"):
        assert "scalper" not in f.read_text()


def test_unseen_data_needs_the_freeze(monkeypatch, tmp_path):
    from vestbot.config import ConfigError
    from vestbot.scalper import data, plan
    monkeypatch.setattr(plan, "FILE", tmp_path / "none.json")
    with pytest.raises(ConfigError):
        data.build("SOLUSDT", "2026-12-01", "trade", tmp_path)
    (tmp_path / "none.json").write_text(json.dumps({"files": {"x": "y"}}))
    with pytest.raises(ConfigError):
        data.build("SOLUSDT", "2026-12-01", "trade", tmp_path)


# ---------------------------------------------------------------- service
class FakeExchange:
    """Answers the three public REST calls the service uses."""

    def __init__(self):
        self.down, self.calls = False, 0

    def __call__(self, path):
        import time
        self.calls += 1
        if self.down:
            raise OSError("network down")
        now = int(time.time() * 1000)
        if "time" in path.split("/")[-1]:
            return {"serverTime": now}
        if "bookTicker" in path:
            return [{"symbol": s, "bidPrice": "99.99", "askPrice": "100.00", "time": now} for s in ("SOLUSDT", "OTHER")]
        if "fromId" in path:
            a = int(path.split("fromId=")[1])
        else:
            a = 1
        return [{"a": a, "p": "100.0", "T": now // 5000 * 5000 - 1, "m": False}]


@pytest.fixture
def service(tmp_path, monkeypatch):
    from vestbot.scalper import service as sv
    x = FakeExchange()
    monkeypatch.setattr(sv.Service, "_get", staticmethod(x))
    return lambda **k: sv.Service(["SOLUSDT"], "1.5R", 500, home=tmp_path, recorder=sv.Recorder(tmp_path / "live"), **k), x, sv, tmp_path


def test_service_collects_real_events_and_records_quotes(service):
    make, x, sv, tmp = service
    s = make()
    s.start("rest", 6.5)
    hb = s.db.get("heartbeat")
    assert hb["status"] == "stopped" and hb["error"] is None and s.n["quotes"] > 5 and s.n["trades"] >= 1 and s.e.m["SOLUSDT"].done
    import datetime
    d = sv.merge("SOLUSDT", str(datetime.datetime.now(datetime.UTC).date()), tmp / "live")
    assert d.mode == "quote" and d.bp[0] == 99.99 and d.ap[0] == 100.0


def test_service_reports_no_data_and_never_invents_any(service):
    make, x, sv, tmp = service
    x.down = True
    s = make()
    s.start("rest", 2.5)
    assert "network down" in s.db.get("heartbeat")["error"] and s.n["quotes"] == s.n["trades"] == 0 and not s.db.events()


def test_restart_keeps_the_account_and_flags_a_lost_position(service):
    make, x, sv, tmp = service
    s = make()
    s.e.acc.closed(s.clock(), -1.0), s.e.acc.closed(s.clock(), -1.0)
    s.emit("halt", reason="x")
    s.db.set("position", {"symbol": "SOLUSDT"})
    r = make()
    assert r.e.acc.s["equity"] == 498 and "two losses" in r.e.acc.s["paused"]
    r.db.set("resume", True)
    r.start("rest", 0.5)
    assert r.e.acc.s["paused"] is None and [e["kind"] for e in r.db.events()] == ["halt", "lost", "resumed"]


def test_shutdown_closes_an_open_position_at_the_real_quote(service):
    make, x, sv, tmp = service
    s = make()
    n = s.clock()
    s.e.on_quote("SOLUSDT", n, 99.99, 100.0)
    s.e.pos = dict(symbol="SOLUSDT", side=1, signal_t=n, px=100.0, entry=100.0, stop=99.0, dist=1.0, target=None, until=n + 90_000, t_in=n, spread_in=0.01, notional=100.0, risk=1.0, exit=None)
    s.shutdown()
    (e,) = s.db.events("exit")
    assert e["reason"] == "shutdown" and e["price"] == 99.99 and s.e.pos is None and e["pnl"] < 0


def test_gap_restarts_the_warm_up(service):
    make, *_ = service
    s = make()
    for i in range(5):
        s.e.on_trade("SOLUSDT", i * 5000, 100.0)
    s.reset_history()
    assert not s.e.m["SOLUSDT"].done and s.e.m["SOLUSDT"].bid is None and s.n["gaps"] == 1


def test_cli_commands_exist_and_status_says_paper(tmp_path, monkeypatch):
    from click.testing import CliRunner
    from vestbot import cli
    from vestbot.scalper import service as sv
    monkeypatch.setattr(sv.DB.__init__, "__defaults__", (tmp_path, "scalp.db"))
    monkeypatch.setattr(sv, "HOME", tmp_path)
    assert {"status", "start", "stop", "signals", "report", "backtest", "resume"} <= set(cli.scalp.commands)
    for c in ("status", "signals", "report", "stop"):
        r = CliRunner().invoke(cli.main, ["scalp", c])
        assert r.exit_code == 0, r.output
        if c == "status":
            assert "PAPER ONLY" in r.output and "UNVERIFIED" in r.output and "492.50" in r.output


def test_coinbase_source_backfills_with_real_trades_and_finds_every_new_one(service, monkeypatch):
    import time
    make, x, sv, tmp = service
    iso = lambda ms: str(np.datetime64(int(ms), "ms")) + "000Z"
    t0 = time.time() * 1000
    first = t0 - 40 * 60_000

    def fake(path):
        now = time.time() * 1000
        if path == "/time":
            return {"epoch": now / 1000}
        if "book" in path:
            return {"bids": [["99.99", "1", 1]], "asks": [["100.00", "1", 1]], "time": iso(now)}
        last = int((now - first) // 1000)                          # one trade per second; id = second
        if "after=" in path:
            last = int(path.split("after=")[1]) - 1
        return [dict(trade_id=i, side="buy" if i % 2 else "sell", price=str(100 + i % 7 / 100), time=iso(first + i * 1000)) for i in range(last, max(0, last - 1000), -1)]
    monkeypatch.setattr(sv.Service, "_cb", staticmethod(fake))
    s = make()
    s.start("coinbase", 8)
    m = s.e.m["SOLUSDT"]
    assert s.err is None and len(m.done) >= 35 * 12 - 1 and s.n["late_trades"] == 0
    assert all(c[5] == 5 for c in list(m.done)[2:])                # five trades in every 5-second candle: none lost, none twice


def test_polled_quotes_fill_only_after_the_order_arrived():
    ev, now = [], [0]
    e = Engine(["SOLUSDT"], {"SOLUSDT": (0.0, 0.0)}, "1R", 500, lambda k, **v: ev.append((k, v)), lambda: now[0])
    e.polled = True
    e.on_quote("SOLUSDT", 1000, 99.99, 100.0)
    e.order = dict(symbol="SOLUSDT", side=1, signal_t=1000, sent=1000, due=1500, stop=99.0, px=100.0, notional=100.0, risk=1.0)
    e.step(1600)
    assert e.pos is None and not ev                                # the last quote is older than the arrival
    e.on_quote("SOLUSDT", 1700, 100.09, 100.1)
    assert e.pos["entry"] == 100.1 and ev[-1][1]["fill_delay_ms"] == 700
    e.on_quote("SOLUSDT", 2400, 98.9, 98.91)                       # stop seen; the exit waits for a later quote too
    e.step(3000)
    assert e.pos is not None
    e.on_quote("SOLUSDT", 3100, 98.5, 98.51)
    assert e.pos is None and ev[-1][1]["price"] == 98.5 and ev[-1][1]["confirm_ms"] == 700
