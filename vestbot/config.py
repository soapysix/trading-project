"""Configuration, instrument registry, structured logging with secret redaction."""
from __future__ import annotations

import json
import logging
import os
import re
from dataclasses import dataclass, field, fields
from pathlib import Path

import numpy as np
import pandas as pd

from .backtest import Costs

ROOT = Path(__file__).resolve().parent.parent


class ConfigError(Exception):
    pass


@dataclass
class RiskConfig:
    risk_per_trade: float = 0.005      # 0.5% of equity
    max_open_risk: float = 0.01        # combined open risk
    max_daily_loss: float = 0.01
    max_positions: int = 2
    max_consecutive_losses: int = 3
    max_leverage: float = 1.0
    account_start: float | None = None         # starting capital the drawdown floor is measured from
    max_total_drawdown: float | None = None    # e.g. 0.04; Vest closes a funded account permanently at this floor


@dataclass
class Instrument:
    symbol: str
    asset_class: str = "unknown"
    tick_size: float | None = None
    tick_value: float | None = None
    contract_multiplier: float = 1.0
    min_qty: float | None = None
    qty_step: float | None = None
    max_leverage: float | None = None
    trading_hours: object = "24/7"     # "24/7" or [[weekday(0=Mon), "HH:MM", "HH:MM"], ...] in hours_tz; None = unknown
    funding_interval_hours: float | None = None
    hours_tz: str = "UTC"
    status: str = "listed"             # listed | delisted
    max_leverage_primary: float | None = None
    maker_bps: float | None = None
    quote_currency: str | None = None
    typical_spread: float | None = None          # price units
    commission_bps: float | None = None          # per side
    funding_rate_note: str | None = None
    initial_margin: float | None = None          # fraction of notional
    maintenance_margin: float | None = None
    liquidation_rule: str | None = None
    verified: bool = False             # True only when copied from Vest's own contract specification
    source: str = ""

    def is_open(self, now: pd.Timestamp) -> bool:
        if self.trading_hours is None:     # unknown schedule: never assume it is open
            return False
        if self.trading_hours == "24/7":
            return True
        return bool(self.open_mask(pd.DatetimeIndex([now]))[0])

    def open_mask(self, idx: pd.DatetimeIndex) -> np.ndarray:
        """True where the market is open at each UTC timestamp (weekly schedule only; holidays are not known)."""
        if self.trading_hours is None:
            return np.zeros(len(idx), bool)
        if self.trading_hours == "24/7":
            return np.ones(len(idx), bool)
        loc = idx.tz_convert(self.hours_tz)
        mins, wd = loc.hour * 60 + loc.minute, loc.weekday
        out = np.zeros(len(idx), bool)
        for d, a, b in self.trading_hours:
            m = [int(x[:2]) * 60 + int(x[3:]) for x in (a, b)]
            out |= np.asarray((wd == d) & (mins >= m[0]) & (mins < m[1]))
        return out

    SPEC_FIELDS = ("contract_multiplier", "tick_size", "tick_value", "min_qty", "qty_step", "typical_spread", "commission_bps",
                   "funding_interval_hours", "funding_rate_note", "trading_hours", "max_leverage", "initial_margin",
                   "maintenance_margin", "liquidation_rule")

    def missing_specs(self) -> list[str]:
        return [f for f in self.SPEC_FIELDS if getattr(self, f) is None]

    def live_ready(self) -> bool:
        return self.verified and self.status == "listed" and not self.missing_specs()


@dataclass
class Config:
    profile: str = "paper"
    home: str = "var"
    instruments_file: str = "config/instruments.json"
    symbols: list = field(default_factory=list)
    timeframe: str = "5m"
    htf: str = "1h"
    feed: dict = field(default_factory=lambda: {"type": "csv", "dir": "data"})
    poll_seconds: float = 15.0
    max_stale_bars: float = 3.0
    history_bars: int = 1500
    paper_start_balance: float | None = None   # never guessed: must be set for monetary simulation
    risk: dict = field(default_factory=dict)
    broker_limits: dict = field(default_factory=dict)   # Vest's official limits once known; the stricter value wins
    costs: dict = field(default_factory=dict)
    costs_by_symbol: dict = field(default_factory=dict)   # research only: per-symbol overrides
    proxy_for: dict = field(default_factory=dict)         # research only: {data symbol: Vest symbol it stands in for}
    costs_verified: bool = False
    enabled: list | None = None        # initial enabled setups/families; None = all implemented non-experimental
    rr: float | None = None            # None = each setup's default
    min_confluence: int = 1
    require_htf_alignment: bool = True
    min_sample: int = 100
    notifications: list = field(default_factory=lambda: [{"type": "log"}])
    heartbeat_stale_seconds: float = 120.0

    @classmethod
    def load(cls, path=None) -> "Config":
        path = Path(path or os.environ.get("VESTBOT_CONFIG") or ROOT / "config" / "paper.json")
        raw = json.loads(path.read_text()) if path.exists() else {}
        known = {f.name for f in fields(cls)}
        bad = set(raw) - known - {"_comment"}
        if bad:
            raise ConfigError(f"unknown config keys in {path}: {sorted(bad)}")
        cfg = cls(**{k: v for k, v in raw.items() if k in known})
        if cfg.profile not in ("paper", "live"):
            raise ConfigError("profile must be 'paper' or 'live'")
        return cfg

    def path(self, *parts) -> Path:
        base = Path(os.environ.get("VESTBOT_HOME") or self.home)
        base = base if base.is_absolute() else ROOT / base
        base.mkdir(parents=True, exist_ok=True)
        return base.joinpath(*parts)

    @property
    def risk_config(self) -> RiskConfig:
        r = RiskConfig(**self.risk)
        bl = self.broker_limits
        # official broker limits, when stricter, override the provisional software limits
        if bl.get("max_daily_loss") is not None:
            r.max_daily_loss = min(r.max_daily_loss, bl["max_daily_loss"])
        if bl.get("max_leverage") is not None:
            r.max_leverage = min(r.max_leverage, bl["max_leverage"])
        if bl.get("max_total_drawdown") is not None:
            r.max_total_drawdown = min(r.max_total_drawdown or 1.0, bl["max_total_drawdown"])
        r.account_start = r.account_start or self.paper_start_balance
        return r

    @property
    def cost_model(self) -> Costs:
        return Costs(**self.costs)

    def costs_for(self, symbol: str) -> Costs:
        return Costs(**{**self.costs, **self.costs_by_symbol.get(symbol, {})})

    def instruments(self) -> dict[str, Instrument]:
        p = Path(self.instruments_file)
        p = p if p.is_absolute() else ROOT / p
        if not p.exists():
            return {}
        return {d["symbol"]: Instrument(**d) for d in json.loads(p.read_text())["instruments"]}


# ------------------------------------------------------------------ logging
SECRET_ENV = re.compile(r"(KEY|TOKEN|SECRET|PASSWORD|WEBHOOK|CREDENTIAL)", re.I)


def redact(text: str) -> str:
    for k, v in os.environ.items():
        if v and len(v) >= 6 and SECRET_ENV.search(k):
            text = text.replace(v, "***")
    return text


class JsonFormatter(logging.Formatter):
    def format(self, rec):
        d = {"ts": pd.Timestamp.now(tz="UTC").isoformat(timespec="seconds"), "level": rec.levelname,
             "logger": rec.name, "msg": rec.getMessage()}
        if rec.exc_info:
            d["exc"] = self.formatException(rec.exc_info)
        d.update(getattr(rec, "extra_fields", {}))
        return redact(json.dumps(d, default=str))


def setup_logging(cfg: Config, console: bool = False) -> logging.Logger:
    log = logging.getLogger("vestbot")
    if not log.handlers:
        log.setLevel(logging.INFO)
        fh = logging.FileHandler(cfg.path("bot.log.jsonl"))
        fh.setFormatter(JsonFormatter())
        log.addHandler(fh)
        if console:
            sh = logging.StreamHandler()
            sh.setFormatter(JsonFormatter())
            log.addHandler(sh)
    return log
