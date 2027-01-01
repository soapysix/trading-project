# Operating guide

## Configuration (`config/paper.json`)

| Key | Meaning |
|---|---|
| `symbols`, `timeframe`, `htf` | What to watch; `htf` is the higher timeframe used for bias. Timeframes: 1m 5m 15m 30m 1h 4h 1d. |
| `feed` | `{"type": "csv", "dir": "data"}` reads `data/<SYMBOL>_<tf>.csv`, re-read every poll. `{"type": "synthetic"}` is a random walk for software testing only. |
| `paper_start_balance` | Required for paper trading. Never guessed. |
| `account` | Description of the account and where its limits come from (information only). |
| `risk` | The bot's own limits. See "Risk settings" below. |
| `broker_limits` | Vest's official limits once you know them; the stricter value wins. Set `max_total_drawdown` (e.g. 0.04) to your account's floor. |
| `costs`, `costs_verified` | Commission (bps per side), spread and slippage (price units), funding (bps per 8h). |
| `enabled` | Initial setups/families (`null` = all implemented non-experimental). Afterwards use `bot strategy enable/disable`. |
| `rr` | Fixed reward:risk for live signals (`null` = each setup's default). |
| `min_confluence`, `require_htf_alignment` | Independent confirmations needed; skip trades against the HTF bias. |
| `min_sample` | Trades needed before a result is anything other than INSUFFICIENT DATA. |
| `notifications` | Any of `log`, `file`, `macos`, `{"type": "webhook", "url_env": "VESTBOT_WEBHOOK_URL"}`. |

Environment: `VESTBOT_CONFIG` (config file), `VESTBOT_HOME` (state directory, default `var/`). Secrets such as a webhook URL go in
environment variables only; `.env` is git-ignored and values of secret-looking variables are redacted from logs and notifications.

## Risk settings (shipped: $500 Vest Instant Funded)

| Setting | Key | Value | At $500 |
|---|---|---|---|
| Default risk per trade | `risk_per_trade` | 0.25% of current equity | $1.25 |
| Ceiling per trade | `max_risk_per_trade` | 0.5% (the code refuses a higher value) | $2.50 |
| Combined open risk | `max_open_risk` | 0.5% | $2.50 |
| Open positions | `max_positions` | 1 | |
| Daily loss, realized + unrealized | `max_daily_loss_money` | $2.50, resets 00:00 UTC | $2.50 |
| Losing streak | `max_consecutive_losses` | 2, then paused until `bot resume --reviewed` | |
| Emergency stop | `internal_max_loss` | $7.50 below the $500 baseline | $492.50 |
| Platform floor | `broker_limits.max_total_drawdown` | 2% static | $490.00 |
| Leverage | `max_leverage` | 1x | |

**Drawdown calculation: UNVERIFIED.** Whether Vest's floor is fixed or trailing has not been confirmed for this account. The $492.50 internal
floor is a provisional assumption, not a Vest rule. If the real floor trails equity upward, $492.50 could be too low once the account has made
a profit. `drawdown_confirmed` stays `false`, and live entries stay blocked, until Vest confirms the rule or the owner provides a screenshot of
the official account rules. (Vest's public Loss Limits page describes a fixed floor; that is a reference, not confirmation.) Any
`drawdown_method` other than `static` blocks trading.

* Equity includes open P&L and the cost of closing. If a position cannot be priced, equity is unknown and entries are refused.
* Size = budget / loss per unit. Loss per unit = stop distance (rounded up to whole ticks) + taker fees + spread + slippage + 24 hours of funding,
  times the contract multiplier. Tick value must agree with tick size and multiplier. An unknown minimum order size is a rejection.
* An entry is also refused if losing it in full would break the daily limit or the safety floor. So trading stops slightly before the limits.
* The daily stop stays on for the rest of the UTC day even if equity recovers. At the emergency floor the kill switch engages and open positions are closed.
* These checks run on closed candles. A price gap can lose more than the planned risk; the stop-loss limits normal losses, not gaps.

## Commands

| Command | Does |
|---|---|
| `bot start` / `bot start --foreground` / `bot run` | Start the service (background / this terminal / what launchd runs). |
| `bot stop` | Graceful stop. |
| `bot status`, `bot health` | State and health checks (`health` exits 1 on failure). |
| `bot kill [reason]`, `bot unkill` | Emergency stop of all new entries; persists across restarts. |
| `bot pause`, `bot resume` | Stop/allow new entries; after a losing streak `resume` needs `--reviewed`. |
| `bot strategies [--all]`, `bot strategy enable|disable <family or setup>` | List and toggle setups. The running service picks changes up on the next candle. |
| `bot signals`, `bot positions`, `bot risk`, `bot report` | Recent signals, open positions, exposure vs limits, recorded performance. |
| `bot backtest -s <spec> [--data FILE] [--rr 2] [--breakdown] [--htf-filter] [--breakeven R] [--trail-atr K] [--partial R]` | Independent backtest per setup; CSV saved in `reports/`. |
| `bot optimize -s <spec>` | R:R sweep on the training slice, then validation, out-of-sample and walk-forward. |
| `bot compare ict smc [--rr 2 --rr 3]` | Side-by-side comparison. |
| `bot data import FILE --symbol S --tf 5m`, `bot data validate FILE --tf 5m` | Import/check candles (missing candles, bad rows). |
| `bot data fetch BTCUSDT --start 2025-01 --end 2026-11`, `bot data registry` | Download Binance futures candles (external data); show every dataset's class and coverage. |
| `bot validate` | Full validation of every setup and all reports (use `VESTBOT_CONFIG=config/research.json`). |
| `bot instruments`, `bot live-check` | Instrument registry; what still locks live mode. |

Research commands need real candles (`--data` or imported files). `--synthetic` runs them on random-walk data to test the software.

## How a trade happens

1. On each new closed candle the enabled setups are evaluated (deterministic rules only).
2. Signals on that candle are grouped: same-idea setups count once; opposing signals and the HTF bias can veto.
3. The risk manager checks every limit and sizes the position.
4. The order runs through `SIGNAL_GENERATED -> RISK_CHECK -> ORDER_PREPARED -> ORDER_SUBMITTED -> ENTRY_VERIFIED ->
   STOP_LOSS_VERIFIED -> TAKE_PROFIT_VERIFIED -> POSITION_MONITORING -> CLOSED`. Each step is confirmed by reading the broker's
   view back. If the stop cannot be confirmed the position is closed (`EMERGENCY_CLOSED`); if even that cannot be verified the
   trade is `CRITICAL_UNPROTECTED`, the kill switch engages and you are notified.
5. On start the bot disables entries, compares broker positions with its records, and only re-enables entries when they agree.
   Candles missed while it was down are replayed against open paper positions.

## Running 24/7 on macOS

```bash
deploy/install_launchd.sh
```

```bash
deploy/install_launchd.sh uninstall
```

The agent starts at login and is restarted if it exits. Logs: `var/bot.log.jsonl`, `var/launchd.*.log`. The Mac must stay awake
(System Settings > Energy). This install script has not been run by the author. No VPS/VPN until Vest's policy is confirmed.

## Files

`var/bot.sqlite` holds trades, order events, signals and switches. `var/notifications.jsonl` is the notification history.

## Ten-system platform (paper only)

| Command | What it does |
|---|---|
| `bot platform update` | downloads finished days, paper trades all systems, extends each ledger, rebuilds reports and dashboards |
| `bot platform update --offline` | the same without downloading |
| `bot platform status` | systems, pauses, hypothesis verdicts, account balances |
| `bot platform pause SYSTEM "reason"` / `unpause SYSTEM` | keeps a system out of the shared account; its own paper record continues |

Ledgers are in `var/platform/ledger/<system>/trades.csv`, dashboards in `var/platform/report/dashboards/`. The command exits with an error if a recorded trade no
longer reproduces or a system fails. A fresh machine first needs the history: `bot data fetch` (see DATA.md), and for order flow the October and November 2026
features (`vestbot.platform.flow.build`). A warning about a possible split means `config/corporate_actions.json` needs an entry. The launchd installer also schedules the update daily at 09:17.

## 5-second scalper (paper only)

```bash
pip install -e ".[scalp]"
bot scalp start                     # Binance websocket; --source coinbase where Binance is not available (about 7 s late)
bot scalp status
bot scalp signals
bot scalp report
bot scalp resume                    # after reviewing a two-loss pause
bot scalp stop
bot scalp backtest --mode quote --start 2023-06-15 --end 2023-06-15 --markets BTCUSDT,ETHUSDT,SOLUSDT --fetch
bot scalp start --replay 2026-11-17 # a stored day through the live engine
```

The service needs 30 minutes of uninterrupted candles per market (the Coinbase source loads them from past trades). After a data gap it starts that warm-up again.
Quotes and trades are stored in `data/scalp/live` (Binance) or `data/scalp/live_coinbase`. Results and account: `var/scalp/scalp.db`.

## Gold breakout and retest (paper only)

```bash
bot retest update      # download finished days, extend the paper record (one day behind)
bot retest status
bot retest signals
bot retest backtest    # retired history, for description only
```

Add `--market silver` to any of these for the silver system. Records: `var/retest/trades.csv` and `var/retest_silver/trades.csv`; they are only ever added to.

## Twelve scalping engines (paper only)

```bash
bot engines update      # download finished days, run all engines on them (one day behind)
bot engines status      # freeze, decision state, ranking
bot engines dashboard   # rewrite the dashboard and the twelve reports
bot engines backtest --set quotes --fetch     # retired data with real bid and ask, for description only
```

Record: `var/engines/days/`, one file per market-day, written once. Reports: `var/engines/reports/` unless `--out` is given.
