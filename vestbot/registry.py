"""Data-source and fee registries (config/data_registry.json, config/fees.json).

EXACT_VEST          candles exported from Vest itself for that Vest market
COMPARABLE_EXTERNAL same underlying and same kind of contract (perpetual) on another venue
PROXY_ONLY          a different instrument or market type that merely tends to move with it

The classes are never mixed in one ranking. A dataset without an entry is refused.
"""
from __future__ import annotations

import json
from pathlib import Path

from .backtest import Costs
from .config import ROOT, ConfigError

CLASSES = ("EXACT_VEST", "COMPARABLE_EXTERNAL", "PROXY_ONLY")
REQUIRED = ("data_symbol", "vest_symbol", "provider", "provider_symbol", "market_type", "price_source", "timezone", "classification", "evidence")


def load_data_registry(path=None) -> dict[str, dict]:
    raw = json.loads(Path(path or ROOT / "config" / "data_registry.json").read_text())["datasets"]
    out = {}
    for d in raw:
        missing = [k for k in REQUIRED if not d.get(k)]
        if missing:
            raise ConfigError(f"data registry entry {d.get('data_symbol')} lacks {missing}")
        if d["classification"] not in CLASSES:
            raise ConfigError(f"{d['data_symbol']}: unknown classification {d['classification']!r}")
        if (d["classification"] == "EXACT_VEST") != (d["provider"] == "Vest Markets"):
            raise ConfigError(f"{d['data_symbol']}: EXACT_VEST is reserved for Vest's own exports, and only those")
        if d["classification"] == "EXACT_VEST" and not d["data_symbol"].startswith("VEST-"):
            raise ConfigError(f"{d['data_symbol']}: Vest exports must be named VEST-<symbol>")
        if d["data_symbol"] in out:
            raise ConfigError(f"duplicate data registry entry {d['data_symbol']}")
        out[d["data_symbol"]] = d
    return out


def classify(symbol: str, reg: dict | None = None) -> dict:
    reg = load_data_registry() if reg is None else reg
    if symbol not in reg:
        raise ConfigError(f"{symbol} has no entry in config/data_registry.json: register its source and classification first")
    return reg[symbol]


class FeeBook:
    TAKER = ("market", "stop_market", "take_profit_market", "limit_marketable")

    def __init__(self, path=None):
        self.raw = json.loads(Path(path or ROOT / "config" / "fees.json").read_text())
        self.by_symbol = {f["symbol"]: f for f in self.raw["instruments"]}

    def fee_bps(self, vest_symbol: str, order_type: str) -> float:
        if vest_symbol not in self.by_symbol:
            raise ConfigError(f"no fee entry for {vest_symbol}")
        f = self.by_symbol[vest_symbol]
        if order_type in self.TAKER:
            return f["taker_bps"]
        if order_type == "limit_resting_post_only":
            return f["maker_bps"]
        raise ConfigError(f"unknown order type {order_type!r}")

    def costs(self, vest_symbol: str) -> Costs:
        """Cost model for the simulator, which enters and exits with market orders only: taker on both sides."""
        f = self.by_symbol.get(vest_symbol)
        if f is None:
            raise ConfigError(f"no fee entry for {vest_symbol}")
        return Costs(commission_bps=self.fee_bps(vest_symbol, "market"), funding_bps_per_8h=f["funding_base_bps_per_8h"],
                     spread_bps=f["spread_bps"], slippage_bps=f["slippage_bps"])
