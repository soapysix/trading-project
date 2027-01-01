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
| Risk | Set for a $500 Vest Instant account: 0.25% per trade (0.5% ceiling) including costs, one position, $2.50 daily loss, pause after 2 losses, emergency stop at $492.50, 1x leverage, kill switch; no duplicates or averaging down. |
| Execution | Verified order state machine, emergency recovery, local paper broker, restart reconciliation. |
| Service | 24/7 loop, heartbeat, health checks, stale-data and disconnect handling, graceful shutdown, launchd files. |
| CLI | start/stop/status/health/strategies/signals/positions/risk/report/backtest/optimize/compare/kill and more. |
| Real-data research | CSV importer with format/zone detection and quality checks, classified data registry, per-instrument fee registry, full validation pipeline with eight reports. |
| Ten-system platform | ICT, SMC, Wyckoff, trend, mean reversion, session, momentum, order flow, volatility and statistical arbitrage run independently with 81 entry rules, own exits, ledgers and dashboards, one shared $500 account simulation and a portfolio manager. `bot platform update` paper trades finished days. See [checklist](docs/PLATFORM_CHECKLIST.md) and [first report](docs/reports/2026-12-31/platform/PLATFORM_REPORT.md). |
| 5-second scalper | `SCALPER_5S_15S`, independent of everything else: tick-level backtest with order delays and random controls, own $500 paper account, live paper service (`bot scalp ...`). **No evidence of an edge**; see [report](docs/reports/2026-12-31/scalper/SCALPER_REPORT.md) and [test plan](docs/SCALPER_TEST_PLAN.md). |
| Twelve scalping engines | `vestbot/scalpers/`: twelve independent 5-second engines with own entries, stops, targets, exits and regimes, real trade volume, tick fills with delay, random controls, own accounts and a dashboard (`bot engines backtest/update/status/dashboard`). **None promoted: nine lose after costs in every data set, three are unproven**; see [report](docs/reports/2026-12-31/engines/ENGINES_REPORT.md) and [test plan](docs/ENGINES_TEST_PLAN.md). Not done: second-by-second live paper trading, Vest quotes, confirmation (1 July 2027). |
| Gold breakout and retest | `RETEST_GOLD`, built from the owner's example chart: two frozen versions, random controls, own $500 account (`bot retest backtest/update/status/signals`). **No evidence of an edge, very few trades**; see [report](docs/reports/2026-12-31/retest/RETEST_REPORT.md) and [test plan](docs/RETEST_TEST_PLAN.md). |
| Silver breakout and retest | `RETEST_SILVER`: the same frozen rules as a separate system (`bot retest ... --market silver`). **No evidence of an edge**; see [report](docs/reports/2026-12-31/retest_silver/SILVER_REPORT.md). |
| Tests | 228 automated tests (`pytest`). |

## What is NOT done, and why

* **No Vest price history.** Research runs on Binance futures candles for 46 contracts that share an underlying with a Vest market
  (`COMPARABLE_EXTERNAL`, never presented as Vest data). FX and index markets have no data. See [docs/DATA.md](docs/DATA.md) and
  [docs/COVERAGE_AND_FEES.md](docs/COVERAGE_AND_FEES.md). Results: [docs/reports](docs/reports).
* **None of the ten systems made money after costs in unseen December 2026 data.** Eight are stopped for futility.
* **The ten-system paper run is one day behind**, because its data archive is published daily. Real-time paper trading needs a data source.
* **No profitable strategy has been found.** Entries do little better than random timing and costs exceed what they earn. See the
  [diagnostic report](docs/reports/2026-12-31/diagnostics/DIAGNOSTIC_REPORT.md). Nothing is approved for live trading.
* **Live data source for 24/7 operation is undecided.** The service reads candles from a feed. Implemented feeds: `csv`
  (a folder of candle files that something else keeps up to date) and `synthetic`. A real-time source for Vest prices still has to be chosen.
* **Vest UI adapter is untested and has no selectors.** `vestbot/vest_ui.py` contains the structure and the safety lock, but it has
  never been run against Vest's interface. `config/vest_selectors.json` is deliberately empty.
* **Vest specifications are partial.** Taker/maker fees, base funding, leverage caps, weekly hours and drawdown rules come from Vest's docs.
  Tick size, minimum size, size step, spread, margin ratios, FX hours and liquidation cost are not published there and stay `null`.
* **Vest does not offer API trading on funded accounts, and its terms neither allow nor ban browser bots.** Open questions for Vest:
  [docs/VEST_COMPLIANCE.md](docs/VEST_COMPLIANCE.md).
* **Drawdown calculation: UNVERIFIED.** Whether Vest's $490 floor is fixed or trailing is not confirmed; the $492.50 internal floor is a provisional assumption, not a Vest rule.
* **Scalper:** no real bid/ask history exists for 2026, the Binance live source has never been connected, and the Coinbase source runs about 7 s late. Nothing is confirmed.
* **57 concepts in the older single-strategy engine are not implemented** (`bot strategies --all`); order flow, SMT and pairs exist only in the ten-system platform; market profile, Elliott, harmonics, Gann and several patterns have no formal rules written yet.
* **macOS launchd install was written but not run** (built on Linux).
* Limit entries exist in the adapter interface but the paper engine places market entries only.

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Edit `config/paper.json`: set your symbols, costs and feed (it ships on simulated data). Then:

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
