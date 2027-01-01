# Twelve scalping engines: test plan, version 1

Written and frozen before any trade outcome was computed. Only signal counts and expected costs of 16-18 November 2026 were looked at. Because of them order-flow absorption was changed once (no signal was affordable).
Each engine's rules are in `vestbot/scalpers/systems/<name>/`. Everything is paper only and on Binance prices, never Vest's.

## Data

| Set | Dates | Fills | Use |
|---|---|---|---|
| A. Quotes | 90 market-days, June 2023 to early 2024, BTC ETH SOL | real best bid and ask | development only (retired) |
| B. November | 1-30 November 2026, ten markets | executed buy and sell prices, **indicative** | development only (retired) |
| C. December | December 2026, ten markets | executed prices, **indicative** | first look, NOT confirmation: the rules were written after it |
| D. New days | from 2 January 2027, ten markets | executed prices, **indicative** | the decision below |

5-second candles and buy/sell volume come from individual trades. No minute candles, no estimated volume, no footprint, no order-book depth.
Set A is run a second time on its trade prices alone, to measure how far that method is from real quotes.

## Regimes, bias and activity

1-minute regime: high volatility if ATR14 is at least 1.8 times its two-hour median; otherwise a trend if the 20-minute efficiency ratio is 0.35 or more, a range if 0.20 or less, mixed in between.
15-second bias: EMA9 above EMA21 and both rising (or the reverse). Each engine lists the regimes it may trade in its `config.json`. Each day file starts fresh, so the first 2 h 15 min of a UTC day have no regime and no trades.

## What is tested

* Targets 1R, 1.5R and 2R, and OWN, the engine's own price target. Stop, exit rule, maximum holding time and regimes belong to each engine and are not varied.
* One **primary** target per engine, chosen in advance from the idea alone. Only it is judged and ranked.
* Delays 0, 250, **500** and 1000 ms on every order. Taker fee both ways. Trades whose expected cost exceeds 0.15R are refused; a second sample ignores that limit only to see whether the signal has any edge.
* Random entries: up to three per signal, same market, day, side, regime, stop and target distance and exit rule, similar volatility, 10-120 minutes later.

## Decision

* Once, on **1 July 2027**, on set D, primary targets at 500 ms, with at least 200 trades on 60 days.
* One-sided test of net R above zero, trades clustered by day, Holm over all twelve at 5% in total. It must also beat its random entries and stay above zero at 1000 ms.
* Passing would only mean "passed on trade prices". Real quotes and Vest's written permission would still be missing.
* No engine is promoted while its net result is negative or this decision is open. Losing engines are not re-tuned; a changed rule is a new version with its own later data.

## Accounts

Every engine has its own $500 account, and one more $500 account is shared by all twelve: 0.25% risk, 0.5% ceiling and open risk, one position, $2.50 a day, pause after two losses (assumed reviewed before the next UTC day), floor $492.50, 1x. When signals coincide the one with the lowest expected cost is taken, never the one with the best past result.
