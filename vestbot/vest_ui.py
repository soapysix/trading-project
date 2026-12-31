"""Vest Markets UI automation adapter (Playwright) - DISABLED BY DEFAULT.

Status: structure only. It has never been run against the Vest interface, and
it ships with NO selectors: the author has not seen Vest's page structure and
will not guess it. Every order-placing method refuses to act unless ALL of the
following hold (see docs/LIVE_CHECKLIST.md):

1. config profile is "live";
2. config/authorization.json records Vest's written confirmation that UI
   automation is allowed on this specific funded account;
3. environment variable VESTBOT_LIVE_AUTHORIZED equals the phrase below;
4. config/vest_selectors.json has every selector filled in by a human who
   inspected the normal, visible trading page;
5. LIVE_EXECUTION_BUILD_ENABLED is flipped to True in this file after the
   execution-verification tests have been passed on the real interface.

Design rules: the user logs in manually in a persistent browser profile (no
credentials are ever handled here); only visible page elements are used; no
private API calls, no network interception, no CAPTCHA handling. If the page
shows a block/CAPTCHA indicator the adapter raises AutomationBlocked and stops.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from .config import ROOT, Config
from .execution import Broker, BrokerError, BrokerPosition

LIVE_EXECUTION_BUILD_ENABLED = False
AUTH_PHRASE = "I-HAVE-WRITTEN-PERMISSION-FROM-VEST"
REQUIRED_SELECTORS = [
    "trade_url", "logged_in_indicator", "blocked_indicator", "equity_value", "instrument_search", "instrument_result",
    "side_long", "side_short", "order_type_market", "order_type_limit", "quantity_input", "limit_price_input",
    "stop_loss_input", "take_profit_input", "submit_order", "positions_rows", "position_symbol", "position_side",
    "position_size", "position_entry", "position_stop", "position_target", "position_close_button", "confirm_button",
]
REQUIRED_AUTH = ["vest_written_confirmation", "confirmation_reference", "confirmation_date", "account_id",
                 "execution_verification_passed"]


class LiveLockedError(BrokerError):
    pass


class AutomationBlocked(BrokerError):
    pass


def _load(path):
    p = Path(path)
    return json.loads(p.read_text()) if p.exists() else {}


def live_lock_status(cfg: Config, auth_path=None, selectors_path=None) -> list[str]:
    """Reasons live execution is locked. Empty list = unlocked."""
    reasons = []
    if not LIVE_EXECUTION_BUILD_ENABLED:
        reasons.append("live execution is disabled in this build (vest_ui.LIVE_EXECUTION_BUILD_ENABLED = False)")
    if cfg.profile != "live":
        reasons.append("config profile is not 'live'")
    auth = _load(auth_path or ROOT / "config" / "authorization.json")
    missing = [k for k in REQUIRED_AUTH if not auth.get(k)]
    if missing:
        reasons.append(f"config/authorization.json missing or incomplete: {missing}")
    if os.environ.get("VESTBOT_LIVE_AUTHORIZED") != AUTH_PHRASE:
        reasons.append("environment variable VESTBOT_LIVE_AUTHORIZED is not set to the authorization phrase")
    sel = _load(selectors_path or ROOT / "config" / "vest_selectors.json")
    empty = [k for k in REQUIRED_SELECTORS if not sel.get(k)]
    if empty:
        reasons.append(f"{len(empty)} UI selectors not configured in config/vest_selectors.json")
    if not cfg.costs_verified:
        reasons.append("trading costs are not marked verified in the config")
    return reasons


def _num(text: str) -> float:
    m = re.search(r"-?\d[\d,]*\.?\d*", text or "")
    if not m:
        raise BrokerError(f"could not read a number from UI text {text!r}")
    return float(m.group().replace(",", ""))


class VestUIAdapter(Broker):
    name = "vest-ui"
    live = True

    def __init__(self, cfg: Config, profile_dir="browser_profile", auth_path=None, selectors_path=None):
        self.cfg, self.profile_dir = cfg, str(ROOT / profile_dir)
        self.auth_path, self.selectors_path = auth_path, selectors_path
        self.sel = _load(selectors_path or ROOT / "config" / "vest_selectors.json")
        self._pw = self._ctx = self.page = None

    # -------------------------------------------------------------- guards
    def _require_unlocked(self):
        reasons = live_lock_status(self.cfg, self.auth_path, self.selectors_path)
        if reasons:
            raise LiveLockedError("live execution is locked:\n- " + "\n- ".join(reasons))

    def _check_blocked(self):
        s = self.sel.get("blocked_indicator")
        if s and self.page.locator(s).count():
            raise AutomationBlocked("the Vest page shows a block/CAPTCHA indicator - automation stopped; resolve manually")

    def _q(self, name):
        if not self.sel.get(name):
            raise BrokerError(f"UI selector {name!r} is not configured")
        self._check_blocked()
        return self.page.locator(self.sel[name])

    # ---------------------------------------------------------- connection
    def connect(self):
        """Opens a visible browser with a persistent profile. The human logs in; this code never types credentials."""
        if not self.sel.get("trade_url"):
            raise BrokerError("trade_url is not configured in config/vest_selectors.json")
        from playwright.sync_api import sync_playwright  # optional dependency
        self._pw = sync_playwright().start()
        self._ctx = self._pw.chromium.launch_persistent_context(self.profile_dir, headless=False)
        self.page = self._ctx.pages[0] if self._ctx.pages else self._ctx.new_page()
        self.page.goto(self.sel["trade_url"])

    def is_connected(self) -> bool:
        try:
            return bool(self.page and not self.page.is_closed() and self.page.locator(self.sel["logged_in_indicator"]).count())
        except Exception:
            return False

    # ------------------------------------------------------------ read-only
    def equity(self):
        return _num(self._q("equity_value").first.inner_text())

    def positions(self):
        out, rows = [], self._q("positions_rows")
        for i in range(rows.count()):
            row = rows.nth(i)
            txt = lambda k: row.locator(self.sel[k]).first.inner_text()
            opt = lambda k: _num(txt(k)) if row.locator(self.sel[k]).count() and re.search(r"\d", txt(k)) else None
            side = "long" if re.search(r"long|buy", txt("position_side"), re.I) else "short"
            out.append(BrokerPosition(txt("position_symbol").strip(), side, abs(_num(txt("position_size"))),
                                      _num(txt("position_entry")), opt("position_stop"), opt("position_target")))
        return out

    # ------------------------------------------------- order entry (locked)
    def submit_entry(self, trade_id, instrument, direction, qty, ref_price, order_type="market", limit_price=None):
        self._require_unlocked()
        self._q("instrument_search").fill(instrument)
        self._q("instrument_result").first.click()
        self._q("side_long" if direction == "long" else "side_short").click()
        self._q("order_type_market" if order_type == "market" else "order_type_limit").click()
        self._q("quantity_input").fill(f"{qty:g}")
        if order_type == "limit":
            self._q("limit_price_input").fill(f"{limit_price:g}")
        self._q("submit_order").click()
        self._q("confirm_button").click()
        # no return value: ExecutionEngine verifies the fill by reading positions()

    def _set_bracket(self, instrument, field, price):
        self._require_unlocked()
        row = self._q("positions_rows").filter(has_text=instrument).first
        row.locator(self.sel[field]).click()
        self.page.keyboard.press("ControlOrMeta+a")
        self.page.keyboard.type(f"{price:g}")
        self._q("confirm_button").click()

    def set_stop(self, instrument, price):
        self._set_bracket(instrument, "stop_loss_input", price)

    def set_target(self, instrument, price):
        self._set_bracket(instrument, "take_profit_input", price)

    def close(self, instrument):
        self._require_unlocked()
        self._q("positions_rows").filter(has_text=instrument).first.locator(self.sel["position_close_button"]).click()
        self._q("confirm_button").click()

    def disconnect(self):
        for x in (self._ctx, self._pw):
            try:
                x and (x.close() if x is self._ctx else x.stop())
            except Exception:
                pass
