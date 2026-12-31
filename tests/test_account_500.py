"""The shipped profile (config/paper.json): $500 Vest Instant Funded account."""
import math

import pandas as pd
import pytest

from vestbot.backtest import Costs
from vestbot.config import ROOT, Config, ConfigError, Instrument, RiskConfig
from vestbot.core import Direction, Signal
from vestbot.daemon import Bot
from vestbot.execution import ExecutionEngine, PaperBroker, S, trade_id_for
from vestbot.notify import Notifier
from vestbot.risk import Decision, RiskManager
from vestbot.vest_ui import live_lock_status

NOW = pd.Timestamp("2026-07-01 12:00", tz="UTC")
INST = Instrument("X", tick_size=0.01, tick_value=0.01, min_qty=0.0001, qty_step=0.0001)
FREE = Costs()


def sig(entry=100.0, stop=99.0, d=Direction.LONG, minute=0, inst="X"):
    return Signal("t.t", "g", inst, "5m", d, 1, NOW + pd.Timedelta(minutes=minute), entry, stop, "t")


@pytest.fixture
def cfg():
    return Config.load(ROOT / "config" / "paper.json")


@pytest.fixture
def rig(cfg, store):
    store.set("entries_enabled", True)
    b = PaperBroker(store, cfg.paper_start_balance, FREE, {"X": INST})
    rm, n = RiskManager(cfg.risk_config, store), Notifier([])
    return store, b, rm, ExecutionEngine(b, store, rm, n, {"X": INST}, FREE), n


def lose(rig, minute, now=NOW):
    """Open one trade at the default size and stop it out. Returns the P&L."""
    store, b, rm, eng, n = rig
    s = sig(minute=minute)
    d = rm.check(s, INST, b.equity(), FREE, now)
    assert d.approved, d.reasons
    assert eng.execute(s, d) is S.POSITION_MONITORING
    (pos, px, why, pnl), = b.on_bar("X", 100, 100.1, 98.9, 99)
    eng.on_closed(pos.trade_id, px, why, pnl)
    return pnl


def test_shipped_settings(cfg):
    c = cfg.risk_config
    assert cfg.paper_start_balance == c.account_start == 500 and cfg.profile == "paper"
    assert (c.risk_per_trade, c.max_risk_per_trade, c.max_open_risk, c.max_positions) == (0.0025, 0.005, 0.005, 1)
    assert (c.max_daily_loss_money, c.max_consecutive_losses, c.max_leverage) == (2.5, 2, 1.0)
    assert not c.drawdown_confirmed and cfg.account["drawdown_status"].startswith("UNVERIFIED")
    assert live_lock_status(cfg)                                     # live stays locked


def test_drawdown_floors(cfg):
    c = cfg.risk_config
    assert (c.platform_floor, c.internal_floor, c.floor) == (490.0, 492.5, 492.5)
    with pytest.raises(ConfigError, match="above the platform floor"):
        RiskConfig(account_start=500, max_total_drawdown=0.02, internal_max_loss=10).validate()
    assert RiskConfig(account_start=500, max_total_drawdown=0.02, drawdown_method="trailing").floor is None


def test_default_risk_is_1_25_and_ceiling_2_50(rig):
    store, b, rm, eng, n = rig
    d = rm.check(sig(), INST, b.equity(), FREE, NOW)
    assert d.approved and d.risk_money == pytest.approx(1.25) and d.qty == pytest.approx(1.25)
    ok = rm.check(sig(), INST, 500, FREE, NOW, qty=2.5)              # exactly 0.5%
    assert ok.approved and ok.risk_money == pytest.approx(2.5)
    big = rm.check(sig(), INST, 500, FREE, NOW, qty=2.6)
    assert not big.approved and "ceiling (2.50)" in big.reasons[0]
    with pytest.raises(ConfigError):
        RiskConfig(risk_per_trade=0.006).validate()
    with pytest.raises(ConfigError):
        RiskConfig(max_risk_per_trade=0.01).validate()


def test_engine_rejects_oversized_order_even_if_decision_says_approved(rig):
    store, b, rm, eng, n = rig
    s = sig()
    assert eng.execute(s, Decision(True, qty=4.0, risk_money=1.25)) is S.REJECTED
    assert b.positions() == [] and "ceiling" in store.events(trade_id_for(s))[-1]["detail"]
    s2 = sig(stop=99.9, minute=1)                                    # tiny risk but 1.2x notional
    assert eng.execute(s2, Decision(True, qty=6.0, risk_money=0.6)) is S.REJECTED
    assert "leverage" in store.events(trade_id_for(s2))[-1]["detail"]


@pytest.mark.parametrize("d,stop,exit_bar", [(Direction.LONG, 99.0, (100, 100.1, 98.9, 99)), (Direction.SHORT, 101.0, (100, 101.1, 99.9, 101))])
def test_fees_slippage_and_funding_fit_inside_the_budget(store, cfg, d, stop, exit_bar):
    store.set("entries_enabled", True)
    c = Costs(commission_bps=1, spread_bps=1, slippage_bps=1, funding_bps_per_8h=1)
    b, rm = PaperBroker(store, 500, c, {"X": INST}), RiskManager(cfg.risk_config, store)
    eng = ExecutionEngine(b, store, rm, Notifier([]), {"X": INST}, c)
    s = sig(stop=stop, d=d)
    dec = rm.check(s, INST, 500, c, NOW)
    free = rm.size(INST, 500, 100, stop, FREE)[0]
    assert dec.approved and dec.qty < free and dec.risk_money <= 1.25 + 1e-9
    eng.execute(s, dec)
    (pos, px, why, pnl), = b.on_bar("X", *exit_bar)
    assert why == "stop" and -1.25 <= pnl < -dec.qty * 1.0            # real loss: more than the price move, within budget


def test_combined_risk_and_single_position(rig):
    store, b, rm, eng, n = rig
    s = sig()
    eng.execute(s, rm.check(s, INST, 500, FREE, NOW))
    assert "maximum of 1" in rm.check(sig(inst="Y"), Instrument("Y", min_qty=0.0001), 500, FREE, NOW).reasons[0]
    rm.cfg.max_positions = 5
    r = rm.check(sig(inst="Y"), Instrument("Y", min_qty=0.0001), 500, FREE, NOW, qty=1.5)     # 1.25 + 1.50 > 2.50
    assert "combined open risk" in r.reasons[0]


def test_two_losses_pause_until_reviewed(rig):
    store, b, rm, eng, n = rig
    assert lose(rig, 0) == pytest.approx(-1.25)
    assert not store.get("paused")
    lose(rig, 1)
    tomorrow = NOW + pd.Timedelta(days=1)
    r = rm.check(sig(minute=2), INST, b.equity(), FREE, tomorrow)     # a new day does not lift it
    assert not r.approved and "2 consecutive losses" in r.reasons[0]
    rm.resume()
    assert rm.check(sig(minute=2), INST, b.equity(), FREE, tomorrow).approved


def test_resume_requires_review(rig, cfg, tmp_path, monkeypatch):
    from click.testing import CliRunner
    from vestbot import cli
    store = rig[0]
    lose(rig, 0), lose(rig, 1)
    rig[2].monitor(rig[1].equity(), NOW)
    monkeypatch.setattr(cli, "ctx_objs", lambda: (cfg, store))
    r = CliRunner().invoke(cli.main, ["resume"])
    assert r.exit_code != 0 and store.get("paused")
    assert CliRunner().invoke(cli.main, ["resume", "--reviewed"]).exit_code == 0 and not store.get("paused")


def test_daily_loss_limit_counts_unrealized_and_latches(rig):
    store, b, rm, eng, n = rig
    rm.day_start_equity(500, NOW)
    chk = lambda eq, now=NOW: rm.check(sig(), INST, eq, FREE, now)
    assert chk(498.76).approved                                       # 1.24 lost + 1.247 at risk <= 2.50
    assert "would break the daily loss limit" in chk(498.0).reasons[0]
    assert "daily loss limit of 2.50 reached" in chk(497.5).reasons[0]
    assert "reached" in chk(500).reasons[0]                           # rebound the same day: still stopped
    assert chk(497.5, NOW + pd.Timedelta(hours=11, minutes=59)).reasons and chk(497.5, NOW + pd.Timedelta(hours=12)).approved   # UTC midnight
    # unrealized: an open position moving against us is part of equity
    b.submit_entry("t", "X", "long", 2, 100)
    b._set_price("X", 98.9)
    assert b.balance() == 500 and b.equity() == pytest.approx(497.8)


def test_emergency_stop_at_7_50(rig):
    store, b, rm, eng, n = rig
    assert not rm.monitor(492.51, NOW)["emergency"] and not rm.killed
    late = NOW + pd.Timedelta(days=3)
    assert "safety floor of 492.50" in rm.check(sig(), INST, 493.0, FREE, late).reasons[0]     # one more loss would breach it
    assert rm.monitor(492.50, late)["emergency"] and rm.killed and "492.50" in store.get("kill_reason")
    store.set("kill_switch", False)                                   # clearing it does not help while equity is under the floor
    assert "kill switch" in rm.check(sig(), INST, 492.0, FREE, late).reasons[0]


def test_daemon_flattens_open_position_at_emergency_floor(cfg, tmp_path, monkeypatch):
    monkeypatch.setenv("VESTBOT_HOME", str(tmp_path / "v"))
    bot = Bot(cfg, notifier=Notifier([]), clock=lambda: NOW)
    bot.startup()
    s = sig(inst="SIM-PERP")
    d = bot.risk.check(s, bot.instruments["SIM-PERP"], bot.broker.equity(), bot.costs, NOW)
    assert bot.engine.execute(s, d) is S.POSITION_MONITORING
    bot.broker._set_price("SIM-PERP", 90)                             # gap far beyond the stop
    bot.protect_account(NOW)
    t = bot.store.trade(trade_id_for(s))
    assert t["state"] == "EMERGENCY_CLOSED" and t["pnl"] < -7.5 and bot.broker.positions() == [] and bot.risk.killed
    assert any(e == "emergency_stop" for e, _ in bot.notifier.sent)


def test_rejections_for_missing_information(rig, cfg):
    store, b, rm, eng, n = rig
    chk = lambda s=None, i=INST, eq=500, **k: rm.check(s or sig(), i, eq, FREE, NOW, **k).reasons
    assert any("equity" in x for x in chk(eq=None)) and any("equity" in x for x in chk(eq=math.nan))
    assert any("stale" in x for x in chk(data_ok=False))
    assert any("invalid stop" in x for x in chk(sig(stop=100.5)))
    assert "below the minimum" in chk(i=Instrument("X", min_qty=5, qty_step=1))[0]
    assert "unknown" in chk(i=Instrument("X"))[0]                     # minimum size not known
    assert "contradict" in chk(i=Instrument("X", tick_size=0.01, tick_value=1.0, min_qty=0.001))[0]
    assert any("not been confirmed" in x for x in chk(live=True))
    for k in ("account_start", "max_total_drawdown"):
        rm2 = RiskManager(Config.load(ROOT / "config" / "paper.json").risk_config, store)
        setattr(rm2.cfg, k, None)
        assert any("drawdown information is missing" in x for x in rm2.check(sig(), INST, 500, FREE, NOW).reasons)
    b.submit_entry("t", "X", "long", 1, 100)
    store.set("paper_price:X", None)
    assert b.equity() is None                                         # open position without a price: equity unverifiable


def test_contract_multiplier_and_tick_rounding(rig):
    rm = rig[2]
    i = Instrument("K", tick_size=0.25, tick_value=0.5, contract_multiplier=2, min_qty=0.01, qty_step=0.01)
    assert rm.loss_per_unit(i, 100, 98.9, FREE)[0] == pytest.approx(2.5)      # 1.10 rounds up to 5 ticks x 0.50
    assert rm.size(i, 500, 100, 98.9, FREE)[:2] == (pytest.approx(0.5), pytest.approx(1.25))
