"""Deterministic risk management and position sizing.

risk budget = equity x risk_per_trade.  Quantity is derived from the money lost
between entry and stop per unit *plus* estimated round-trip costs, times the
contract multiplier. Leverage never changes the risk; the leverage cap can only
make a position smaller.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .backtest import Costs
from .config import Instrument, RiskConfig
from .core import Signal
from .storage import Store, now_utc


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

    # --------------------------------------------------------------- sizing
    def size(self, inst: Instrument, equity: float, entry: float, stop: float, costs: Costs):
        notes = []
        mult = inst.contract_multiplier
        per_unit = (abs(entry - stop) + costs.round_trip(entry)) * mult
        budget = equity * self.cfg.risk_per_trade
        if per_unit <= 0:
            return 0.0, 0.0, ["zero stop distance"]
        qty = _floor(budget / per_unit, inst.qty_step)
        lev = min(self.cfg.max_leverage, inst.max_leverage or math.inf)
        cap = _floor(equity * lev / (abs(entry) * mult), inst.qty_step)
        if qty > cap:
            notes.append(f"quantity cut from {qty:g} to {cap:g} by the {lev:g}x leverage cap (risk is below budget)")
            qty = cap
        if inst.min_qty and qty < inst.min_qty:
            return 0.0, 0.0, [f"sized quantity {qty:g} is below the minimum order size {inst.min_qty:g}"]
        return qty, qty * per_unit, notes

    # --------------------------------------------------------------- checks
    def daily_pnl(self, now) -> float:
        return sum(t["pnl"] for t in self.store.closed_trades(str(now.normalize())))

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
              data_ok: bool = True, entry: float | None = None, live: bool = False) -> Decision:
        r, c, st = [], self.cfg, self.store
        entry = sig.entry if entry is None else entry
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
            r.append("account equity is unknown")
        sg = sig.direction.sign
        if not (math.isfinite(sig.stop) and math.isfinite(entry) and sg * (entry - sig.stop) > 0):
            r.append("invalid stop-loss level")
        open_ = st.open_trades()
        if any(t["instrument"] == sig.instrument for t in open_):
            r.append("position already open on this instrument (no duplicates / no averaging down)")
        if len(open_) >= c.max_positions:
            r.append(f"maximum of {c.max_positions} simultaneous positions reached")
        if self.loss_streak() >= c.max_consecutive_losses:
            self.pause(f"{c.max_consecutive_losses} consecutive losses - run `bot resume` after review")
            r.append("paused after consecutive losses")
        if r:
            return Decision(False, reasons=r)
        start_eq = self.day_start_equity(equity, now)
        if self.daily_pnl(now) <= -c.max_daily_loss * start_eq:
            return Decision(False, reasons=[f"daily loss limit of {c.max_daily_loss:.2%} reached"])
        if c.max_total_drawdown is not None and not c.account_start:
            return Decision(False, reasons=["total drawdown limit is set but the account's starting capital is unknown"])
        qty, risk_money, notes = self.size(inst, equity, entry, sig.stop, costs)
        if qty <= 0:
            return Decision(False, reasons=notes)
        open_risk = sum(t["risk_money"] or 0 for t in open_)
        if c.max_total_drawdown is not None:
            floor = c.account_start * (1 - c.max_total_drawdown)
            if equity - open_risk - 2 * risk_money <= floor:      # keep one extra full loss of headroom for gaps/slippage
                return Decision(False, reasons=[f"too close to the account's {c.max_total_drawdown:.0%} maximum-drawdown floor ({floor:.2f})"])
        if open_risk + risk_money > c.max_open_risk * equity + 1e-9:
            return Decision(False, reasons=[f"combined open risk would exceed {c.max_open_risk:.2%} of equity"])
        return Decision(True, qty, risk_money, notes=notes)
