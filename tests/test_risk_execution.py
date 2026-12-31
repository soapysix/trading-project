import pandas as pd
import pytest

from vestbot.backtest import Costs
from vestbot.config import Config, ConfigError, Instrument, RiskConfig, redact
from vestbot.core import Direction, Signal
from vestbot.execution import ExecutionEngine, PaperBroker, S, ALLOWED, IllegalTransition, trade_id_for
from vestbot.notify import Notifier
from vestbot.risk import RiskManager
from vestbot.vest_ui import VestUIAdapter, LiveLockedError, live_lock_status, AUTH_PHRASE

NOW = pd.Timestamp("2026-07-01 12:00", tz="UTC")


def sig(entry=100.0, stop=99.0, d=Direction.LONG, inst="SIM-PERP", minute=0, setup="t.t"):
    return Signal(setup, "g", inst, "5m", d, 10, NOW + pd.Timedelta(minutes=minute), entry, stop, "test")


@pytest.fixture
def rig(store, inst):
    store.set("entries_enabled", True)
    costs = Costs()
    insts = {"SIM-PERP": inst, "B": Instrument("B", min_qty=0.001, qty_step=0.001), "C": Instrument("C", min_qty=0.001, qty_step=0.001)}
    broker = PaperBroker(store, 10_000, costs, insts)
    risk = RiskManager(RiskConfig(), store)
    n = Notifier([])
    return store, broker, risk, ExecutionEngine(broker, store, risk, n, insts, costs), n, insts


def test_sizing_uses_half_percent_including_costs(store, inst):
    rm = RiskManager(RiskConfig(max_leverage=100), store)
    qty, risk, _ = rm.size(inst, 10_000, 100, 99, Costs())
    assert qty == 50 and risk == pytest.approx(50)                 # 0.5% of 10k over a 1.00 stop
    c = Costs(commission_bps=5, spread=0.04, slippage=0.01)        # round trip = 0.10 + 0.04 + 0.02
    qty, risk, _ = rm.size(inst, 10_000, 100, 99, c)
    assert qty == pytest.approx(43.103) and risk <= 50
    big = Instrument("K", contract_multiplier=10, min_qty=1, qty_step=1)
    assert rm.size(big, 10_000, 100, 99, Costs())[0] == 5          # contract multiplier respected
    assert rm.size(big, 1_000, 100, 99, Costs())[0] == 0           # below minimum order -> no trade


def test_leverage_cap_only_shrinks(store, inst):
    rm = RiskManager(RiskConfig(max_leverage=1.0), store)
    qty, risk, notes = rm.size(inst, 10_000, 100, 99.9, Costs())   # 0.1% stop would need 5x notional
    assert qty == 100 and risk == pytest.approx(10) and notes


def test_risk_rejections(rig):
    store, broker, risk, eng, n, insts = rig
    chk = lambda s, **k: risk.check(s, insts.get(s.instrument), broker.equity(), Costs(), NOW, **k)
    assert chk(sig()).approved
    assert "invalid stop" in chk(sig(stop=101)).reasons[0]
    assert not chk(sig(stop=float("nan"))).approved
    assert not chk(sig(), data_ok=False).approved
    assert "registry" in chk(sig(inst="NOPE")).reasons[0]
    assert "unknown" in risk.check(sig(), insts["SIM-PERP"], None, Costs(), NOW).reasons[0]
    store.set("entries_enabled", False)
    assert "reconciliation" in chk(sig()).reasons[0]
    store.set("entries_enabled", True)
    risk.kill("test")
    assert "kill switch" in chk(sig()).reasons[0]


def test_duplicates_max_positions_and_open_risk(rig):
    store, broker, risk, eng, n, insts = rig
    chk = lambda s: risk.check(s, insts[s.instrument], broker.equity(), Costs(), NOW)
    assert eng.execute(sig(), chk(sig())) is S.POSITION_MONITORING
    assert "already open" in chk(sig(minute=5)).reasons[0]                       # no duplicate / averaging down
    assert eng.execute(sig(), chk(sig(inst="B"))) is S.REJECTED                  # same trade id never re-enters
    s2 = sig(inst="B")
    assert eng.execute(s2, chk(s2)) is S.POSITION_MONITORING                     # 0.5% + 0.5% = 1% open risk
    assert "maximum of 2" in chk(sig(inst="C")).reasons[0]
    risk.cfg.max_positions = 5
    assert "combined open risk" in chk(sig(inst="C")).reasons[0]


def test_daily_loss_and_consecutive_loss_pause(rig):
    store, broker, risk, eng, n, insts = rig
    risk.cfg.max_daily_loss = 1.0
    for k in range(3):
        s = sig(minute=k)
        assert eng.execute(s, risk.check(s, insts["SIM-PERP"], broker.equity(), Costs(), NOW)) is S.POSITION_MONITORING
        (pos, px, reason, pnl), = broker.on_bar("SIM-PERP", 100, 100.2, 98.9, 99)
        eng.on_closed(pos.trade_id, px, reason, pnl)
        assert reason == "stop" and pnl == pytest.approx(-0.005 * (10_000 + k * -50), rel=0.02)
    d = risk.check(sig(minute=9), insts["SIM-PERP"], broker.equity(), Costs(), NOW)
    assert not d.approved and store.get("paused") and risk.loss_streak() == 3
    risk.resume()
    risk.cfg.max_daily_loss = 0.01
    d = risk.check(sig(minute=9), insts["SIM-PERP"], broker.equity(), Costs(), NOW.replace(year=2100))  # other day: fine
    assert d.approved
    store.update_trade(trade_id_for(sig(minute=0)), closed_at=str(NOW), pnl=-150.0)
    assert "daily loss" in risk.check(sig(minute=9), insts["SIM-PERP"], broker.equity(), Costs(), NOW).reasons[0]


def test_state_machine_happy_path_and_target(rig):
    store, broker, risk, eng, n, insts = rig
    s = sig()
    eng.execute(s, risk.check(s, insts["SIM-PERP"], broker.equity(), Costs(), NOW), rr=2.0)
    tid = trade_id_for(s)
    assert [e["state"] for e in store.events(tid)] == ["SIGNAL_GENERATED", "RISK_CHECK", "ORDER_PREPARED", "ORDER_SUBMITTED",
                                                       "ENTRY_VERIFIED", "STOP_LOSS_VERIFIED", "TAKE_PROFIT_VERIFIED", "POSITION_MONITORING"]
    assert store.trade(tid)["protected"] == 1
    assert broker.on_bar("SIM-PERP", 100, 101, 99.5, 100.5) == []
    (pos, px, reason, pnl), = broker.on_bar("SIM-PERP", 100.5, 102.5, 100.4, 102)
    eng.on_closed(pos.trade_id, px, reason, pnl)
    t = store.trade(tid)
    assert (t["state"], t["exit_reason"], t["exit_price"]) == ("CLOSED", "target", 102.0) and t["r"] == pytest.approx(2.0)
    assert broker.equity() == pytest.approx(10_100) and broker.positions() == []
    with pytest.raises(IllegalTransition):
        eng._go(tid, S.CLOSED, S.POSITION_MONITORING)
    assert S.POSITION_MONITORING not in ALLOWED[S.ENTRY_VERIFIED]     # cannot skip stop verification


def test_unconfirmed_stop_triggers_emergency_close(rig):
    store, broker, risk, eng, n, insts = rig
    broker.set_stop = lambda instrument, price: None        # broker silently ignores the stop
    s = sig()
    st = eng.execute(s, risk.check(s, insts["SIM-PERP"], broker.equity(), Costs(), NOW))
    t = store.trade(trade_id_for(s))
    assert st is S.EMERGENCY_CLOSED and broker.positions() == [] and t["protected"] == 0
    assert any(e == "emergency" for e, _ in n.sent) and not risk.killed


def test_unprotected_and_unclosable_engages_kill_switch(rig):
    store, broker, risk, eng, n, insts = rig
    broker.set_stop = lambda instrument, price: (_ for _ in ()).throw(RuntimeError("ui timeout"))
    broker.close = lambda instrument: None                  # close does not work either
    s = sig()
    st = eng.execute(s, risk.check(s, insts["SIM-PERP"], broker.equity(), Costs(), NOW))
    assert st is S.CRITICAL_UNPROTECTED and risk.killed and store.trade(trade_id_for(s))["protected"] == 0
    assert not risk.check(sig(inst="B"), insts["B"], broker.equity(), Costs(), NOW).approved


def test_entry_not_verified_is_failed_not_assumed(rig):
    store, broker, risk, eng, n, insts = rig
    broker.submit_entry = lambda *a, **k: None              # "click" succeeds but nothing fills
    s = sig()
    assert eng.execute(s, risk.check(s, insts["SIM-PERP"], broker.equity(), Costs(), NOW)) is S.FAILED
    assert store.open_trades() == []


def test_paper_needs_configured_balance_and_short_stop(store, inst):
    with pytest.raises(ConfigError):
        PaperBroker(store, None, Costs(), {})
    b = PaperBroker(store, 1000, Costs(), {"SIM-PERP": inst})
    b.submit_entry("x", "SIM-PERP", "short", 2, 100)
    b.set_stop("SIM-PERP", 101)
    b.set_target("SIM-PERP", 98)
    (pos, px, reason, pnl), = b.on_bar("SIM-PERP", 100, 101.5, 97, 99)     # both touched -> stop first
    assert (px, reason, pnl) == (101, "stop", -2.0)


def test_live_is_locked(cfg, tmp_path, monkeypatch):
    assert len(live_lock_status(cfg)) >= 5
    monkeypatch.setenv("VESTBOT_LIVE_AUTHORIZED", AUTH_PHRASE)
    cfg.profile, cfg.costs_verified = "live", True
    auth = tmp_path / "a.json"
    auth.write_text('{"vest_written_confirmation": true, "confirmation_reference": "x", "confirmation_date": "x", "account_id": "x", "execution_verification_passed": true}')
    left = live_lock_status(cfg, auth)
    assert len(left) == 2 and "disabled in this build" in left[0] and "selectors" in left[1]   # still locked
    a = VestUIAdapter(cfg, auth_path=auth)
    for call in (lambda: a.submit_entry("t", "X", "long", 1, 100), lambda: a.set_stop("X", 1), lambda: a.close("X")):
        with pytest.raises(LiveLockedError):
            call()


def test_broker_limits_stricter_wins_and_redaction(monkeypatch):
    c = Config(risk={"max_daily_loss": 0.01}, broker_limits={"max_daily_loss": 0.004, "max_leverage": 5})
    assert c.risk_config.max_daily_loss == 0.004 and c.risk_config.max_leverage == 1.0
    monkeypatch.setenv("VESTBOT_WEBHOOK_URL", "https://hooks.example/abc123secret")
    assert "abc123secret" not in redact("posting to https://hooks.example/abc123secret failed")
    n = Notifier([])
    n.send("x", "url https://hooks.example/abc123secret")
    assert "abc123secret" not in n.sent[0][1]


def test_total_drawdown_floor(store, inst):
    store.set("entries_enabled", True)
    rm = RiskManager(RiskConfig(max_total_drawdown=0.04, account_start=10_000, max_leverage=100), store)
    chk = lambda eq: rm.check(sig(), inst, eq, Costs(), NOW)
    assert chk(10_000).approved
    assert "maximum-drawdown floor" in chk(9_690).reasons[0]        # floor 9600, two losses of ~48 no longer fit
    rm.cfg.account_start = None
    assert not chk(10_000).approved


def test_vest_registry():
    r = Config().instruments()
    ny = lambda t: pd.Timestamp(t, tz="America/New_York").tz_convert("UTC")
    g, btc, tsla = r["GOLD-PERP"], r["BTC-PERP"], r["TSLA-USD-PERP"]
    assert (btc.max_leverage, btc.commission_bps, g.commission_bps, r["EUR-USD-PERP"].commission_bps) == (25, 1.0, 0.25, 0.15)
    assert g.is_open(ny("2026-07-10 16:59")) and not g.is_open(ny("2026-07-10 17:00")) and not g.is_open(ny("2026-07-12 17:59"))
    assert g.is_open(ny("2026-07-12 18:00")) and g.is_open(ny("2026-01-11 18:00"))      # DST and standard time
    assert tsla.is_open(ny("2026-07-10 19:59")) and not tsla.is_open(ny("2026-07-11 12:00")) and btc.is_open(ny("2026-07-11 12:00"))
    assert not r["EUR-USD-PERP"].is_open(ny("2026-07-08 12:00"))      # hours not published precisely -> never assumed open
    assert "tick_size" in btc.missing_specs() and not any(i.live_ready() for i in r.values())
