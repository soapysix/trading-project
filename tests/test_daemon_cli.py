import pandas as pd
import pytest
from click.testing import CliRunner

from vestbot.cli import main
from vestbot.daemon import Bot, enabled_setups
from vestbot.data import SyntheticFeed, Feed
from vestbot.execution import S
from vestbot.notify import Notifier
from vestbot.storage import Store

START = pd.Timestamp("2026-07-10 00:00:30", tz="UTC")


class Clock:
    def __init__(self, t):
        self.t = t

    def __call__(self):
        return self.t


def make(cfg, clock, **kw):
    return Bot(cfg, notifier=Notifier([]), clock=clock, **kw)


def test_paper_bot_runs_end_to_end(cfg):
    clock = Clock(START)
    bot = make(cfg, clock)
    bot.startup()
    assert bot.store.get("entries_enabled") is True
    for _ in range(400):
        bot.tick()
        clock.t += pd.Timedelta(minutes=5)
        assert len(bot.store.open_trades()) <= 1
    trades = bot.store.q("SELECT * FROM trades")
    closed = [t for t in trades if t["state"] == "CLOSED"]
    assert len(closed) >= 3, "expected the paper loop to open and close trades"
    for t in closed:
        assert t["exit_reason"] in ("stop", "target") and t["pnl"] is not None
        assert t["risk_money"] <= 0.0025 * 10_500       # never above the default 0.25% of equity
        states = [e["state"] for e in bot.store.events(t["trade_id"])]
        assert states.index("STOP_LOSS_VERIFIED") < states.index("POSITION_MONITORING") < states.index("CLOSED")
    realized = sum(t["pnl"] for t in trades if t["pnl"] is not None)
    assert bot.broker.balance() == pytest.approx(10_000 + realized)
    sigs = bot.store.q("SELECT outcome, count(*) n FROM signals GROUP BY outcome")
    assert {s["outcome"] for s in sigs} <= {"taken", "skipped"}
    assert any(e == "signal" for e, _ in bot.notifier.sent) and any(e == "trade_closed" for e, _ in bot.notifier.sent)


def test_restart_reconciles_and_replays_missed_candles(cfg):
    clock = Clock(START)
    bot = make(cfg, clock)
    bot.startup()
    while not bot.store.open_trades():
        bot.tick()
        clock.t += pd.Timedelta(minutes=5)
    open_before = bot.store.open_trades()[0]
    clock.t += pd.Timedelta(hours=12)                    # bot was down for 12 hours
    bot2 = make(cfg, clock, store=Store(cfg.path("bot.sqlite")))
    bot2.startup()
    assert bot2.store.get("entries_enabled") is True     # db and broker agree
    bot2.tick()
    t = bot2.store.trade(open_before["trade_id"])
    assert t["state"] == "CLOSED" and t["exit_reason"] in ("stop", "target")   # resolved on the missed bars


def test_reconciliation_mismatch_blocks_entries(cfg):
    clock = Clock(START)
    bot = make(cfg, clock)
    bot.broker.submit_entry("ghost", "SIM-PERP", "long", 1, 100)     # position the bot has no record of
    bot.startup()
    assert bot.store.get("entries_enabled") is False
    assert "not known to the bot" in bot.store.get("reconcile_problems")[0]
    for _ in range(60):
        bot.tick()
        clock.t += pd.Timedelta(minutes=5)
    assert bot.store.q("SELECT count(*) n FROM trades WHERE state != 'REJECTED'")[0]["n"] == 0


def test_stale_data_and_kill_switch_block_entries(cfg):
    class Frozen(Feed):
        def candles(self, symbol, tf, now, limit=1500):
            return SyntheticFeed().candles(symbol, tf, START, limit)     # never advances
    clock = Clock(START)
    bot = make(cfg, clock, feed=Frozen())
    bot.startup()
    bot.tick()
    clock.t += pd.Timedelta(hours=2)
    bot.tick()
    assert bot.store.get("quality:SIM-PERP")["ok"] is False
    assert any(e == "stale_data" for e, _ in bot.notifier.sent)
    bot2 = make(cfg, Clock(START), store=Store(cfg.path("k.sqlite")))
    bot2.startup()
    bot2.risk.kill("test")
    for _ in range(80):
        bot2.tick()
        bot2.clock.t += pd.Timedelta(minutes=5)
    assert bot2.store.q("SELECT count(*) n FROM trades")[0]["n"] == 0


def test_disconnect_pauses_then_reconciles(cfg):
    clock = Clock(START)
    bot = make(cfg, clock)
    bot.startup()
    bot.broker.is_connected = lambda: False
    bot.tick()
    assert bot.store.get("entries_enabled") is False and any(e == "connection" for e, _ in bot.notifier.sent)
    bot.broker.is_connected = lambda: True
    bot.tick()
    assert bot.store.get("entries_enabled") is True


def test_market_hours(cfg):
    from vestbot.config import Instrument
    i = Instrument("X", trading_hours=[[0, "08:00", "16:00"]])
    assert i.is_open(pd.Timestamp("2026-07-06 09:00", tz="UTC")) and not i.is_open(pd.Timestamp("2026-07-06 17:00", tz="UTC"))
    assert not i.is_open(pd.Timestamp("2026-07-07 09:00", tz="UTC")) and not i.live_ready()


def test_cli(cfg, tmp_path, monkeypatch):
    import json
    p = tmp_path / "cfg.json"
    p.write_text(json.dumps({"symbols": ["SIM-PERP"], "feed": {"type": "synthetic"}, "min_sample": 30}))
    monkeypatch.setenv("VESTBOT_CONFIG", str(p))
    r = CliRunner()
    run = lambda *a: r.invoke(main, list(a), catch_exceptions=False)
    assert "ict.fvg" in run("strategies").output and "orderflow.cvd" in run("strategies", "--all").output
    assert "disabled 8" in run("strategy", "disable", "smc").output or "disabled" in run("strategy", "disable", "smc").output
    store = Store(tmp_path / "var" / "bot.sqlite")
    assert not any(k.startswith("smc.") for k in store.get("enabled"))
    assert run("strategy", "enable", "wyckoff").exit_code == 0 and "wyckoff.sos_sow" in store.get("enabled")
    assert run("strategy", "enable", "orderflow.cvd").exit_code != 0
    out = run("backtest", "-s", "trend.donchian", "--synthetic", "--bars", "3000").output
    assert "SIMULATED" in out and "trend.donchian" in out and "costs are zero" in out
    assert store.backtest("trend.donchian", "SIM-PERP", "5m") is None      # synthetic results are never stored as evidence
    assert run("backtest", "-s", "trend").exit_code != 0                     # no real data -> refuses, does not invent
    out = run("optimize", "-s", "trend.donchian", "--synthetic", "--bars", "6000", "--train-bars", "2000", "--test-bars", "500").output
    assert "TRAINING slice" in out and "oos_exp_r" in out.lower()
    assert "trend" in run("compare", "trend", "mean_reversion", "--synthetic", "--bars", "3000", "--rr", "2", "--rr", "3").output
    assert "KILL SWITCH ON" in run("kill").output and store.get("kill_switch") is True
    assert r.invoke(main, ["health"]).exit_code == 1
    for cmd in ("status", "risk", "positions", "signals", "report", "instruments", "live-check", "pause", "resume"):
        assert run(cmd).exit_code == 0, cmd
    assert "LOCKED" in run("status").output
