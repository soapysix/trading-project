"""The scalper's own $500 paper account. Limits are read from config/paper.json, so they cannot drift from the owner's settings."""
from __future__ import annotations

import json

from ..config import ROOT

DAY = 86_400_000


def limits() -> dict:
    p = json.loads((ROOT / "config" / "paper.json").read_text())
    r = p["risk"]
    return dict(start=r["account_start"], risk=min(r["risk_per_trade"], r["max_risk_per_trade"]), cap=r["max_risk_per_trade"], open_cap=r["max_open_risk"],
                daily=r["max_daily_loss_money"], streak=r["max_consecutive_losses"], floor=r["account_start"] - r["internal_max_loss"], lev=r["max_leverage"],
                hard=p["account"]["max_drawdown_amount"], drawdown_confirmed=r["drawdown_confirmed"])


class Account:
    """One position. auto_resume models the owner reviewing a two-loss pause before the next UTC day; the live service never resumes by itself."""

    def __init__(self, auto_resume=False, lim=None, state=None):
        self.lim = lim or limits()
        self.auto = auto_resume
        self.s = dict(equity=self.lim["start"], peak=self.lim["start"], max_dd=0.0, day=None, day_start=self.lim["start"], streak=0, paused=None, stopped=False, entries=[]) | (state or {})

    def roll(self, t):
        d = t // DAY
        if d != self.s["day"]:
            self.s.update(day=d, day_start=self.s["equity"])
            if self.auto and self.s["paused"]:
                self.s.update(paused=None, streak=0)

    def approve(self, t, unit, max_entries, min_qty=None, price=None):
        """unit: planned loss as a fraction of the notional. Returns (notional, risk money) or a reason."""
        self.roll(t)
        s, L = self.s, self.lim
        if s["stopped"]:
            return "emergency stop: safety floor"
        if s["paused"]:
            return s["paused"]
        s["entries"] = [x for x in s["entries"] if t - x < 900_000]
        if len(s["entries"]) >= max_entries:
            return "three entries in 15 minutes"
        room = min(L["daily"] - (s["day_start"] - s["equity"]), s["equity"] - L["floor"])
        want = min(L["risk"], L["cap"], L["open_cap"]) * s["equity"]
        if room <= 0 or not unit > 0:
            return "daily loss limit" if s["equity"] > L["floor"] else "emergency stop: safety floor"
        notional = min(min(want, room) / unit, L["lev"] * s["equity"])
        if min_qty and price and notional / price < min_qty:
            return "size below the minimum"
        return notional, notional * unit

    def opened(self, t):
        self.s["entries"].append(t)

    def closed(self, t, pnl):
        s, L = self.s, self.lim
        self.roll(t)
        s["equity"] += pnl
        s["peak"] = max(s["peak"], s["equity"])
        s["max_dd"] = max(s["max_dd"], s["peak"] - s["equity"])
        s["streak"] = s["streak"] + 1 if pnl < 0 else 0
        if s["streak"] >= L["streak"]:
            s["paused"] = "paused after two losses in a row: needs your review"
        if s["equity"] <= L["floor"]:
            s["stopped"] = True
