"""Broker interface, local paper broker and the verified order state machine."""
from __future__ import annotations

import hashlib
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum

from .backtest import Costs
from .config import ConfigError, Instrument
from .core import Direction, Signal
from .notify import Notifier
from .risk import Decision, RiskManager
from .storage import Store, now_utc

log = logging.getLogger("vestbot.exec")


class BrokerError(Exception):
    pass


@dataclass
class BrokerPosition:
    instrument: str
    direction: str
    qty: float
    entry: float
    stop: float | None = None
    target: float | None = None
    trade_id: str | None = None


class Broker(ABC):
    """Everything the bot believes about an order must be read back through
    `position()`; a submit call returning is never treated as proof of a fill."""
    name = "abstract"
    live = False

    def connect(self): ...
    def is_connected(self) -> bool: return True
    @abstractmethod
    def equity(self) -> float | None: ...
    @abstractmethod
    def positions(self) -> list[BrokerPosition]: ...
    @abstractmethod
    def submit_entry(self, trade_id, instrument, direction, qty, ref_price, order_type="market", limit_price=None): ...
    @abstractmethod
    def set_stop(self, instrument, price): ...
    @abstractmethod
    def set_target(self, instrument, price): ...
    @abstractmethod
    def close(self, instrument): ...

    def position(self, instrument) -> BrokerPosition | None:
        return next((p for p in self.positions() if p.instrument == instrument), None)


class PaperBroker(Broker):
    """Local simulated broker. State lives in SQLite so restarts can reconcile."""
    name = "paper"

    def __init__(self, store: Store, start_balance: float | None, costs: Costs, instruments: dict[str, Instrument]):
        if not start_balance or start_balance <= 0:
            raise ConfigError("paper trading needs `paper_start_balance` in the config: the balance is never guessed")
        self.store, self.start, self.costs, self.instruments = store, float(start_balance), costs, instruments

    def _mult(self, instrument):
        i = self.instruments.get(instrument)
        return i.contract_multiplier if i else 1.0

    def balance(self) -> float:
        return self.start + self.store.get("paper_realized", 0.0)

    def price(self, instrument):
        return self.store.get(f"paper_price:{instrument}")

    def _set_price(self, instrument, px):
        self.store.set(f"paper_price:{instrument}", float(px))

    def equity(self):
        """Balance plus unrealized P&L at the last price, net of the cost of closing. None if a position cannot be priced."""
        eq = self.balance()
        for p in self.positions():
            px = self.price(p.instrument)
            if px is None:
                return None
            eq += self._pnl(p, px)
        return eq

    def positions(self):
        return [BrokerPosition(**r) for r in self.store.q("SELECT * FROM paper_positions")]

    def submit_entry(self, trade_id, instrument, direction, qty, ref_price, order_type="market", limit_price=None):
        if self.position(instrument):
            raise BrokerError("position already open")
        sg = Direction(direction).sign
        fill = ref_price + sg * self.costs.half(ref_price)
        self.store.db.execute("INSERT INTO paper_positions VALUES (?,?,?,?,?,?,?)",
                              (instrument, trade_id, Direction(direction).value, qty, fill, None, None))
        self._set_price(instrument, ref_price)

    def set_stop(self, instrument, price):
        self.store.db.execute("UPDATE paper_positions SET stop=? WHERE instrument=?", (price, instrument))

    def set_target(self, instrument, price):
        self.store.db.execute("UPDATE paper_positions SET target=? WHERE instrument=?", (price, instrument))

    def _pnl(self, pos: BrokerPosition, px: float) -> float:
        sg = Direction(pos.direction).sign
        px_eff = px - sg * self.costs.half(px)
        return (sg * (px_eff - pos.entry) - self.costs.commission_bps / 1e4 * (abs(pos.entry) + abs(px))) * pos.qty * self._mult(pos.instrument)

    def _settle(self, pos: BrokerPosition, px: float) -> float:
        pnl = self._pnl(pos, px)
        self.store.db.execute("DELETE FROM paper_positions WHERE instrument=?", (pos.instrument,))
        self.store.set("paper_realized", self.store.get("paper_realized", 0.0) + pnl)
        self.store.set(f"paper_fill:{pos.trade_id}", {"exit": px, "pnl": pnl})
        return pnl

    def close(self, instrument):
        pos = self.position(instrument)
        if pos:
            self._settle(pos, self.price(instrument))

    def on_bar(self, instrument, o, h, l, c) -> list[tuple[BrokerPosition, float, str, float]]:
        """Advance one closed candle. Stop is checked before target (conservative)."""
        self._set_price(instrument, c)
        pos, out = self.position(instrument), []
        if not pos:
            return out
        sg = Direction(pos.direction).sign
        hi, lo = (h, l) if sg > 0 else (-l, -h)
        if pos.stop is not None and lo <= sg * pos.stop:
            px = o if sg * o < sg * pos.stop else pos.stop
            out.append((pos, px, "stop", self._settle(pos, px)))
        elif pos.target is not None and hi >= sg * pos.target:
            out.append((pos, pos.target, "target", self._settle(pos, pos.target)))
        return out


# ----------------------------------------------------------- state machine
class S(str, Enum):
    SIGNAL_GENERATED = "SIGNAL_GENERATED"
    RISK_CHECK = "RISK_CHECK"
    ORDER_PREPARED = "ORDER_PREPARED"
    ORDER_SUBMITTED = "ORDER_SUBMITTED"
    ENTRY_VERIFIED = "ENTRY_VERIFIED"
    STOP_LOSS_VERIFIED = "STOP_LOSS_VERIFIED"
    TAKE_PROFIT_VERIFIED = "TAKE_PROFIT_VERIFIED"
    POSITION_MONITORING = "POSITION_MONITORING"
    CLOSED = "CLOSED"
    REJECTED = "REJECTED"
    FAILED = "FAILED"
    EMERGENCY_RECOVERY = "EMERGENCY_RECOVERY"
    EMERGENCY_CLOSED = "EMERGENCY_CLOSED"
    CRITICAL_UNPROTECTED = "CRITICAL_UNPROTECTED"


ALLOWED = {
    S.SIGNAL_GENERATED: {S.RISK_CHECK},
    S.RISK_CHECK: {S.ORDER_PREPARED, S.REJECTED},
    S.ORDER_PREPARED: {S.ORDER_SUBMITTED, S.FAILED},
    S.ORDER_SUBMITTED: {S.ENTRY_VERIFIED, S.FAILED, S.EMERGENCY_RECOVERY},
    S.ENTRY_VERIFIED: {S.STOP_LOSS_VERIFIED, S.EMERGENCY_RECOVERY},
    S.STOP_LOSS_VERIFIED: {S.TAKE_PROFIT_VERIFIED, S.EMERGENCY_RECOVERY},
    S.TAKE_PROFIT_VERIFIED: {S.POSITION_MONITORING},
    S.POSITION_MONITORING: {S.CLOSED, S.EMERGENCY_RECOVERY},
    S.EMERGENCY_RECOVERY: {S.EMERGENCY_CLOSED, S.CRITICAL_UNPROTECTED},
    S.CRITICAL_UNPROTECTED: {S.CLOSED, S.EMERGENCY_CLOSED},
}


class IllegalTransition(Exception):
    pass


def trade_id_for(sig: Signal) -> str:
    raw = f"{sig.setup}|{sig.instrument}|{sig.timeframe}|{sig.time.isoformat()}|{sig.direction.value}"
    return hashlib.sha1(raw.encode()).hexdigest()[:16]


def _same(a, b, tol=1e-9):
    return a is not None and b is not None and abs(a - b) <= tol * max(1.0, abs(b))


class ExecutionEngine:
    def __init__(self, broker: Broker, store: Store, risk: RiskManager, notifier: Notifier, instruments: dict, costs: Costs):
        self.broker, self.store, self.risk, self.notifier = broker, store, risk, notifier
        self.instruments, self.costs = instruments, costs

    def _go(self, tid, cur: S, new: S, detail="") -> S:
        if new not in ALLOWED.get(cur, set()):
            raise IllegalTransition(f"{cur.value} -> {new.value}")
        self.store.add_event(tid, new.value, detail)
        self.store.update_trade(tid, state=new.value)
        return new

    def execute(self, sig: Signal, decision: Decision, rr: float | None = None) -> S:
        """Run one signal through the full state machine. Returns the final state."""
        tid, b, mode = trade_id_for(sig), self.broker, ("live" if self.broker.live else "paper")
        target = sig.target(rr)
        if not self.store.insert_trade(trade_id=tid, mode=mode, setup=sig.setup, instrument=sig.instrument, timeframe=sig.timeframe,
                                       direction=sig.direction.value, qty=decision.qty, entry=sig.entry, stop=sig.stop, target=target,
                                       risk_money=decision.risk_money, state=S.SIGNAL_GENERATED.value, signal_time=sig.time.isoformat()):
            log.info("duplicate trade id %s ignored", tid)
            return S.REJECTED
        self.store.add_event(tid, S.SIGNAL_GENERATED.value, sig.reason)
        st = self._go(tid, S.SIGNAL_GENERATED, S.RISK_CHECK)
        if not decision.approved:
            return self._go(tid, st, S.REJECTED, "; ".join(decision.reasons))
        inst = self.instruments.get(sig.instrument)
        try:
            equity = b.equity()
        except Exception:
            equity = None
        bad = ["instrument not in registry"] if inst is None else \
            self.risk.validate_order(inst, equity, decision.qty, sig.entry, sig.stop, target, sig.direction.sign, self.costs)
        if bad:
            return self._go(tid, st, S.REJECTED, "final order check: " + "; ".join(bad))
        st = self._go(tid, st, S.ORDER_PREPARED, f"qty={decision.qty:g} stop={sig.stop:g} target={target:g}")
        try:
            b.submit_entry(tid, sig.instrument, sig.direction.value, decision.qty, sig.entry)
        except Exception as e:
            # an exception does not prove nothing happened: verify through the broker view
            if self._position_safe(sig.instrument) is None:
                return self._go(tid, st, S.FAILED, f"submit failed: {e}")
            st = self._go(tid, st, S.ORDER_SUBMITTED, f"submit raised {type(e).__name__} but a position exists")
            return self._emergency(tid, st, sig.instrument, "entry state uncertain")
        st = self._go(tid, st, S.ORDER_SUBMITTED)
        pos = self._position_safe(sig.instrument)
        if pos is None or pos.direction != sig.direction.value:
            return self._go(tid, st, S.FAILED, "entry not found at broker after submission")
        self.store.update_trade(tid, entry=pos.entry, qty=pos.qty, opened_at=str(now_utc()))
        st = self._go(tid, st, S.ENTRY_VERIFIED, f"filled {pos.qty:g} @ {pos.entry:g}")
        if not self._protect(b.set_stop, sig.instrument, sig.stop, "stop"):
            return self._emergency(tid, st, sig.instrument, "stop-loss could not be confirmed")
        self.store.update_trade(tid, protected=1)
        st = self._go(tid, st, S.STOP_LOSS_VERIFIED, f"stop confirmed @ {sig.stop:g}")
        if not self._protect(b.set_target, sig.instrument, target, "target"):
            return self._emergency(tid, st, sig.instrument, "take-profit could not be confirmed")
        st = self._go(tid, st, S.TAKE_PROFIT_VERIFIED, f"target confirmed @ {target:g}")
        st = self._go(tid, st, S.POSITION_MONITORING)
        self.notifier.send("trade_opened", f"{mode.upper()} {sig.direction.value} {sig.instrument} {pos.qty:g} @ {pos.entry:g} "
                                           f"SL {sig.stop:g} TP {target:g} ({sig.setup})")
        return st

    def _position_safe(self, instrument):
        try:
            return self.broker.position(instrument)
        except Exception as e:
            log.error("could not read broker positions: %s", e)
            raise

    def _protect(self, setter, instrument, price, attr) -> bool:
        for _ in range(2):
            try:
                setter(instrument, price)
                pos = self.broker.position(instrument)
                if pos is not None and _same(getattr(pos, attr), price):
                    return True
            except Exception as e:
                log.error("%s placement failed: %s", attr, e)
        return False

    def _emergency(self, tid, st: S, instrument, why) -> S:
        st = self._go(tid, st, S.EMERGENCY_RECOVERY, why)
        self.store.update_trade(tid, protected=0)
        self.notifier.send("emergency", f"{why} on {instrument}: closing position", "critical")
        try:
            self.broker.close(instrument)
            closed = self.broker.position(instrument) is None
        except Exception as e:
            log.error("emergency close failed: %s", e)
            closed = False
        if closed:
            self.record_close(tid, None, "emergency_close")
            return self._go(tid, st, S.EMERGENCY_CLOSED, "flat verified at broker")
        self.risk.kill(f"unprotected position on {instrument}: {why}")
        self.notifier.send("emergency", f"UNPROTECTED POSITION on {instrument} - manual action required. Kill switch engaged.", "critical")
        return self._go(tid, st, S.CRITICAL_UNPROTECTED, "could not verify the position was closed")

    def flatten_all(self, why: str) -> list[S]:
        """Emergency stop: close every monitored position and verify it is gone."""
        return [self._emergency(t["trade_id"], S.POSITION_MONITORING, t["instrument"], why)
                for t in self.store.open_trades() if t["state"] == S.POSITION_MONITORING.value]

    def record_close(self, tid, exit_px, reason, pnl=None):
        t = self.store.trade(tid)
        fill = self.store.get(f"paper_fill:{tid}") or {}
        exit_px = fill.get("exit", exit_px) if exit_px is None else exit_px
        pnl = fill.get("pnl") if pnl is None else pnl
        r = pnl / t["risk_money"] if pnl is not None and t["risk_money"] else None
        self.store.update_trade(tid, closed_at=str(now_utc()), exit_price=exit_px, exit_reason=reason, pnl=pnl, r=r)
        return pnl, r

    def on_closed(self, tid, exit_px, reason, pnl):
        """A monitored position was closed by its stop or target."""
        t = self.store.trade(tid)
        if not t or t["state"] != S.POSITION_MONITORING.value:
            return
        pnl, r = self.record_close(tid, exit_px, reason, pnl)
        self._go(tid, S.POSITION_MONITORING, S.CLOSED, reason)
        self.notifier.send("trade_closed", f"{t['instrument']} {t['direction']} closed by {reason} @ {exit_px:g}: "
                                           f"P&L {pnl:+.2f} ({r:+.2f}R)")
