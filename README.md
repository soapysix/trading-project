# vestbot

A deterministic, multi-strategy trading research and paper-execution bot written in Python.
It runs as its own background service (no Claude session needed) and is controlled from the terminal with `bot`.

**Current state: paper trading only. Live execution on Vest Markets is locked** and stays locked until the
requirements in [docs/LIVE_CHECKLIST.md](docs/LIVE_CHECKLIST.md) are met.

## What is genuinely working

| Area | Status |
|---|---|
| Strategy engine | 63 setups with mathematical definitions across ICT, SMC, Wyckoff, VSA, price action, trend, mean reversion, breakout/session, Fibonacci. Every one is tested for look-ahead/repainting. |
| Backtester | Event-driven, next-bar-open fills, stop-first on ambiguous bars, gaps, commission/spread/slippage/funding, break-even, trailing, partial exits. |
| Optimisation | R:R sweep 0.5R-5R, chronological train/validation/out-of-sample split, walk-forward, minimum sample size, overfit rejection. |
| Risk | 0.5% per trade sized from stop distance + costs + contract multiplier; 1% open risk; 1% daily loss; 2 positions; pause after 3 losses; 1x leverage cap; kill switch; no duplicates or averaging down. |
| Execution | Verified order state machine, emergency recovery, local paper broker, restart reconciliation. |
| Service | 24/7 loop, heartbeat, health checks, stale-data and disconnect handling, graceful shutdown, launchd files. |
| CLI | start/stop/status/health/strategies/signals/positions/risk/report/backtest/optimize/compare/kill and more. |
| Tests | 97 automated tests (`pytest`). |

## What is NOT done, and why

* **No real market data is included and no backtest result on real data exists.** The build environment could not reach a
  data provider and Vest has no confirmed API. The bundled `synthetic` feed is a seeded random walk used to test the
  software; anything it prints is labelled SIMULATED and means nothing about a market. Import real candles with `bot data import`.
* **Live data source for 24/7 operation is undecided.** The service reads candles from a feed. Implemented feeds: `csv`
  (a folder of candle files that something else keeps up to date) and `synthetic`. A real-time source for Vest prices still has to be chosen.
* **Vest UI adapter is untested and has no selectors.** `vestbot/vest_ui.py` contains the structure and the safety lock, but it has
  never been run against Vest's interface. `config/vest_selectors.json` is deliberately empty.
* **Vest contract specifications, fees and funded-account rules are unknown**, so `config/instruments.json` holds only a made-up
  `SIM-PERP` test instrument and all costs default to zero (the CLI warns about this).
* **Account balance is unknown.** Set `paper_start_balance` yourself; the bot refuses to guess.
* **57 listed concepts are not implemented** (`bot strategies --all`): order flow and SMT/pairs need data that candles cannot
  provide; market profile, Elliott, harmonics, Gann and several patterns have no formal rules written yet.
* **macOS launchd install was written but not run** (built on Linux).
* Limit entries exist in the adapter interface but the paper engine places market entries only.

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Edit `config/paper.json`: set `paper_start_balance`, your symbols, costs and feed. Then:

```bash
bot strategies
bot backtest -s ict --data path/to/candles.csv --symbol EURUSD-PERP --tf 5m
bot optimize -s ict.fvg --data path/to/candles.csv
bot start
bot status
```

See [docs/OPERATIONS.md](docs/OPERATIONS.md) for every command, the launchd service and configuration, and
[docs/STRATEGIES.md](docs/STRATEGIES.md) for the definition of each setup.

Nothing in this repository is financial advice. A backtest that passes is a reason to paper trade, not proof of an edge.
