import numpy as np
import pandas as pd
import pytest

from vestbot.backtest import Costs
from vestbot.config import Config, Instrument
from vestbot.data import SyntheticFeed
from vestbot.storage import Store

T0 = pd.Timestamp("2026-07-01", tz="UTC")


@pytest.fixture(scope="session")
def df():
    return SyntheticFeed().candles("SIM-PERP", "5m", T0, limit=5000)


@pytest.fixture
def store(tmp_path):
    return Store(tmp_path / "t.sqlite")


@pytest.fixture
def inst():
    return Instrument("SIM-PERP", tick_size=0.01, min_qty=0.001, qty_step=0.001, max_leverage=1.0)


@pytest.fixture
def cfg(tmp_path, monkeypatch):
    monkeypatch.setenv("VESTBOT_HOME", str(tmp_path / "var"))
    return Config(symbols=["SIM-PERP"], feed={"type": "synthetic"}, paper_start_balance=10_000.0, history_bars=400,
                  enabled=["ict.liquidity_sweep", "trend.donchian", "mean_reversion.bollinger"],
                  costs={"commission_bps": 1.0, "spread": 0.02, "slippage": 0.01}, notifications=[],
                  risk={"max_consecutive_losses": 50, "max_total_drawdown": 0.5, "max_daily_loss": 0.2}, require_htf_alignment=False)


def candles(rows, start="2026-01-05 00:00", freq="5min"):
    """rows: list of (o, h, l, c)."""
    idx = pd.date_range(start, periods=len(rows), freq=freq, tz="UTC")
    d = pd.DataFrame(rows, columns=["open", "high", "low", "close"], index=idx).astype(float)
    d["volume"] = 100.0
    return d
