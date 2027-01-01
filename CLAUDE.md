# CLAUDE.md

Python trading bot for Vest Markets perpetuals. Paper mode works; live mode is locked on purpose.

## Hard rules (the owner's requirements)

* Never enable live trading, set `LIVE_EXECUTION_BUILD_ENABLED = True`, fill in Vest selectors by guessing, or weaken the checks in
  `vest_ui.live_lock_status`. Those change only when the owner supplies Vest's written permission.
* Never invent market data, backtest results, Vest fees, contract specs, endpoints or account balances. Unknown stays `null`.
* No PerpsCopier. No private/reverse-engineered Vest APIs, no credential handling, no CAPTCHA bypass.
* Trading decisions are deterministic Python. No LLM calls at runtime.
* Never call Binance or other external data Vest data. Every dataset needs an entry in `config/data_registry.json`; classes are never ranked together.
* Fees come from `config/fees.json` per instrument and order type. Market orders pay taker; the 0 bps maker fee never applies to them.
* Risk limits in `config/paper.json` ($500 account: 0.25% default / 0.5% ceiling per trade, 0.5% open, 1 position, $2.50 daily, 2-loss pause, $492.50 emergency floor, 1x) are not to be loosened without being asked. The drawdown calculation stays marked UNVERIFIED (`drawdown_confirmed: false`) until Vest confirms it or the owner provides a screenshot of the official account rules; $492.50 is a provisional internal floor, never a Vest rule.
* No strategy is approved for live trading; everything stays in research or paper mode.
* The holdout is spent: all data up to 2026-11-30 has been viewed (docs/reports/2026-12-31/diagnostics). Never use it again to select setups or parameters; only later data can confirm a hypothesis.
* The ten systems (`vestbot/systems/`) are FROZEN by `config/platform_freeze.json`; `bot platform update` refuses to run if a fingerprinted file changes. Never re-freeze to get past that.
  A changed rule is a new hypothesis version that only data after its own freeze can test. Data corrections go in `config/corporate_actions.json`, never in a rule.
* Data after 2026-11-30 may judge only the hypotheses in `config/hypotheses.json`, on their decision dates. Never use it to choose rules, markets or parameters.
* Systems stay independent: no system may import or require another. The portfolio manager may pause a system, never edit it.
* A setup is "implemented" only with a mathematical definition, a real detector and a passing causality test. Otherwise register it with `stub()`.

## Commands

```bash
pip install -e ".[dev]"
pytest -q
bot --help
```

## Layout

* `vestbot/core.py` - `Signal`, `Bars`, causal indicators, swing points.
* `vestbot/strategies/base.py` - setup registry, `detect()`, shared helpers. `ict.py`, `classic.py` - the setups.
* `vestbot/data.py` - CSV import, validation, resample, HTF bias, feeds.
* `vestbot/backtest.py` - simulator, metrics, R:R sweep, optimize, walk-forward.
* `vestbot/importer.py`, `sources.py`, `registry.py` - CSV import, Binance archive, data/fee registries.
* `vestbot/research.py`, `report.py` - validation pipeline (`bot validate`) and the eight reports. `scripts/build_coverage.py` regenerates the coverage doc. `scripts/diagnostics/` holds the failure analysis.
* `vestbot/risk.py`, `execution.py` - sizing/limits, broker interface, paper broker, order state machine.
* `vestbot/vest_ui.py` - locked Playwright adapter. `daemon.py` - service loop. `cli.py` - `bot` commands.
* `config/` - profiles, instrument registry, empty selector map. `deploy/` - launchd.

* `vestbot/platform/` - system contract and simulator (`base.py`), `runner.py`, `freeze.py`, `evaluate.py`, `portfolio.py` (accounts, manager), `update.py` (daily paper run, ledger), `report.py`, `flow.py` (order-flow features).
* `vestbot/corporate.py` - split adjustment and detection.
* `vestbot/scalper/` - SCALPER_5S_15S, independent of the systems above; frozen separately by `config/scalp_freeze.json` (check: `vestbot.scalper.plan.changed()`). `live.py`, `service.py`, `report.py` are not frozen.
  Its data is the Binance symbols of the registry at tick level; `data/scalp/live_coinbase` is Coinbase spot and never counts as confirmation.
* `vestbot/scalpers/` - twelve scalping engines (`systems/<name>/`), independent of each other and of everything else; frozen by `config/engines_freeze.json` (check: `vestbot.scalpers.plan.changed()`), which also covers the scalper files they reuse. `report.py`, `dashboard.html` are not frozen. Decision 2027-07-01. `var/engines/days` is the paper record: never recompute or delete a stored day.
* `vestbot/retest/` - RETEST_GOLD, gold only, independent; frozen by `config/retest_freeze.json` (check: `vestbot.retest.run.changed()`). Decision 2028-12-01.
* `vestbot/retest_silver/` - RETEST_SILVER: a second instance of the same frozen code with its own market, 2.2 bps spread and `config/retest_silver_freeze.json`. Decision 2027-12-01.

## Conventions

* Detectors are written long-side only and must be sign/translation safe (price differences and ATR multiples, never price ratios):
  shorts come from mirrored bars. A detector returns `(bar_index, raw_stop, reason)`; entry is the close of that bar.
* Detectors must be causal. `tests/test_strategies.py` checks every registered setup with a prefix-consistency test; a new setup is covered automatically.
* Setups that are the same idea share a `group` so the confluence engine does not double count them.
* Timestamps are UTC bar-open times.
* After changes: run `pytest -q`, update README.md "working / not done" honestly, regenerate `docs/STRATEGIES.md` (snippet at the bottom of that file).
