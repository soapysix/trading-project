"""Deterministic risk management and position sizing.

risk budget = current equity (including unrealized P&L) x risk_per_trade.
Quantity is derived from the money lost per unit if the stop is hit: stop
distance plus fees, spread, slippage and a funding reserve, times the contract's
value per point. Leverage never changes the risk; the leverage cap can only make
a position smaller.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .backtest import Costs
from .config import Instrument, RiskConfig
from .core import Signal
from .storage import Store, now_utc


EPS = 1e-6


@dataclass
class Decision:
    approved: bool
    qty: float = 0.0
    risk_money: float = 0.0
    reasons: list = field(default_factory=list)   # why rejected
    notes: list = field(default_factory=list)     # adjustments made


def _floor(x, step):
    return math.floor(x / step + 1e-9) * step if step else x


class RiskManager:
    def __init__(self, cfg: RiskConfig, store: Store):
        self.cfg, self.store = cfg, store

    # ------------------------------------------------------------- switches
    @property
    def killed(self) -> bool:
        return bool(self.store.get("kill_switch", False))

    def kill(self, reason: str):
        self.store.set("kill_switch", True)
        self.store.set("kill_reason", reason)

    def pause(self, reason: str):
        self.store.set("paused", reason)

    def resume(self):
        self.store.set("paused", None)
        self.store.set("streak_reset_at", str(now_utc()))

    # ---------------------------------------------------- account protection
    def monitor(self, equity: float | None, now) -> dict:
        """Evaluate account-level stops on current equity (realized + unrealized).
        Engages the pause / daily stop / kill switch itself; returns what is active."""
        c, st, out = self.cfg, self.store, {"emergency": False, "daily_stop": False}
        if self.loss_streak() >= c.max_consecutive_losses and not st.get("paused"):
            self.pause(f"{c.max_consecutive_losses} consecutive losses - review the trades, then `bot resume --reviewed`")
        if equity is None:
            return out
        if c.floor is not None and equity <= c.floor + EPS:
            out["emergency"] = True
            if not self.killed:
                self.kill(f"emergency drawdown stop: equity {equity:.2f} is at or below the safety floor {c.floor:.2f}")
        key = f"daily_stop:{now.date()}"
        if self.daily_loss(equity, now) >= self.daily_limit(equity, now) - EPS:
            st.set(key, True)
        out["daily_stop"] = bool(st.get(key, False))        # latched: a rebound does not lift it before the next UTC day
        return out

    def daily_loss(self, equity, now) -> float:
        return self.day_start_equity(equity, now) - equity

    def daily_limit(self, equity, now) -> float:
        lims = [self.cfg.max_daily_loss_money,
                self.cfg.max_daily_loss * self.day_start_equity(equity, now) if self.cfg.max_daily_loss is not None else None]
        return min((x for x in lims if x is not None), default=0.0)     # no limit configured -> no trading

    # --------------------------------------------------------------- sizing
    def loss_per_unit(self, inst: Instrument, entry: float, stop: float, costs: Costs) -> tuple[float, str | None]:
        """Money lost per unit of quantity if the stop is hit, costs included. Returns (loss, problem)."""
        value = inst.contract_multiplier
        dist = abs(entry - stop)
        if inst.tick_size:
            if inst.tick_value is not None and not math.isclose(inst.tick_value / inst.tick_size, value, rel_tol=1e-6):
                return 0.0, "instrument tick value, tick size and contract multiplier contradict each other"
            dist = math.ceil(dist / inst.tick_size - 1e-9) * inst.tick_size      # a stop fills on a whole tick, never better
        funding = costs.funding_bps_per_8h / 1e4 * abs(entry) * self.cfg.funding_buffer_hours / 8
        worst = max(abs(entry), abs(stop))                                          # shorts exit at the higher price
        loss = (dist + costs.round_trip(worst) + funding) * value
        return loss, None if dist > 0 and loss > 0 else "zero stop distance"

    def size(self, inst: Instrument, equity: float, entry: float, stop: float, costs: Costs):
        notes = []
        per_unit, problem = self.loss_per_unit(inst, entry, stop, costs)
        if problem:
            return 0.0, 0.0, [problem]
        if inst.min_qty is None:
            return 0.0, 0.0, ["minimum order size is unknown for this instrument"]
        qty = _floor(equity * self.cfg.risk_per_trade / per_unit, inst.qty_step)
        cap = self.max_notional_qty(inst, equity, entry)
        if qty > cap:
            notes.append(f"quantity cut from {qty:g} to {cap:g} by the leverage cap (risk is below budget)")
            qty = cap
        if qty < inst.min_qty:
            return 0.0, 0.0, [f"sized quantity {qty:g} is below the minimum order size {inst.min_qty:g}"]
        return qty, qty * per_unit, notes

    def max_notional_qty(self, inst, equity, entry):
        lev = min(self.cfg.max_leverage, inst.max_leverage or math.inf)
        return _floor(equity * lev / (abs(entry) * inst.contract_multiplier), inst.qty_step)

    def validate_order(self, inst: Instrument, equity: float | None, qty: float, entry: float, stop: float, target: float,
                       sign: int, costs: Costs) -> list[str]:
        """Last gate before any order is sent. Independent of how the quantity was chosen."""
        r = []
        if equity is None or not math.isfinite(equity) or equity <= 0:
            return ["account equity cannot be verified"]
        if not (math.isfinite(stop) and math.isfinite(entry) and sign * (entry - stop) > 0):
            r.append("invalid stop-loss level")
        if not (math.isfinite(target) and sign * (target - entry) > 0):
            r.append("invalid take-profit level")
        if inst.min_qty is None or not qty >= inst.min_qty:
            r.append("position size is below the minimum, or the minimum is unknown")
        if r:
            return r
        per_unit, problem = self.loss_per_unit(inst, entry, stop, costs)
        if problem:
            return [problem]
        if qty * per_unit > equity * self.cfg.max_risk_per_trade + EPS:
            r.append(f"order risks {qty * per_unit:.2f}, above the {self.cfg.max_risk_per_trade:.2%} ceiling ({equity * self.cfg.max_risk_per_trade:.2f})")
        if qty > self.max_notional_qty(inst, equity, entry) + 1e-9:
            r.append(f"order exceeds the {self.cfg.max_leverage:g}x leverage cap")
        return r

    # --------------------------------------------------------------- checks
    def day_start_equity(self, equity, now) -> float:
        key = f"day_start_equity:{now.date()}"
        v = self.store.get(key)
        if v is None:
            self.store.set(key, equity)
            v = equity
        return v

    def loss_streak(self) -> int:
        n = 0
        for t in reversed(self.store.closed_trades(self.store.get("streak_reset_at"))):
            if t["pnl"] >= 0:
                break
            n += 1
        return n

    def check(self, sig: Signal, inst: Instrument | None, equity: float | None, costs: Costs, now,
              data_ok: bool = True, entry: float | None = None, live: bool = False, qty: float | None = None,
              rr: float | None = None) -> Decision:
        """`qty`: a requested quantity to approve or reject as is; by default the size is calculated."""
        r, c, st = [], self.cfg, self.store
        entry = sig.entry if entry is None else entry
        if equity is not None and not math.isfinite(equity):
            equity = None
        active = self.monitor(equity, now)
        if self.killed:
            r.append(f"kill switch is on ({st.get('kill_reason')})")
        if st.get("paused"):
            r.append(f"entries paused: {st.get('paused')}")
        if not st.get("entries_enabled", False):
            r.append("entries disabled until startup reconciliation completes")
        if not data_ok:
            r.append("market data is stale or invalid")
        if inst is None:
            r.append(f"{sig.instrument} is not in the instrument registry")
        elif not inst.is_open(now):
            r.append("market is closed")
        elif live and not inst.live_ready():
            r.append("instrument specification is not verified for live trading")
        if equity is None or equity <= 0:
            r.append("account equity is unknown and cannot be verified")
        if c.floor is None:
            r.append("drawdown information is missing (account_start, max_total_drawdown, or an unsupported drawdown_method)")
        if live and not c.drawdown_confirmed:
            r.append("the account's drawdown calculation has not been confirmed")
        sg = sig.direction.sign
        if not (math.isfinite(sig.stop) and math.isfinite(entry) and sg * (entry - sig.stop) > 0):
            r.append("invalid stop-loss level")
        open_ = st.open_trades()
        if any(t["instrument"] == sig.instrument for t in open_):
            r.append("position already open on this instrument (no duplicates / no averaging down)")
        if len(open_) >= c.max_positions:
            r.append(f"maximum of {c.max_positions} simultaneous position(s) reached")
        if active["daily_stop"]:
            r.append(f"daily loss limit of {self.daily_limit(equity, now):.2f} reached; no new entries until 00:00 UTC")
        if r:
            return Decision(False, reasons=r)
        notes = []
        if qty is None:
            qty, risk_money, notes = self.size(inst, equity, entry, sig.stop, costs)
            if qty <= 0:
                return Decision(False, reasons=notes)
        bad = self.validate_order(inst, equity, qty, entry, sig.stop, sig.target(rr), sg, costs)
        if bad:
            return Decision(False, reasons=bad)
        risk_money = qty * self.loss_per_unit(inst, entry, sig.stop, costs)[0]
        at_risk = sum(t["risk_money"] or 0 for t in open_) + risk_money
        if at_risk > c.max_open_risk * equity + EPS:
            return Decision(False, reasons=[f"combined open risk would exceed {c.max_open_risk:.2%} of equity"])
        if self.daily_loss(equity, now) + at_risk > self.daily_limit(equity, now) + EPS:
            return Decision(False, reasons=[f"a full loss on this trade would break the daily loss limit of {self.daily_limit(equity, now):.2f}"])
        if equity - at_risk < c.floor - EPS:
            return Decision(False, reasons=[f"a full loss on this trade would break the drawdown safety floor of {c.floor:.2f}"])
        return Decision(True, qty, risk_money, notes=notes)
