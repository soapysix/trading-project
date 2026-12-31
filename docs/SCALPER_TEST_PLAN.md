# SCALPER_5S_15S: test plan, version 1

Written and frozen before any trade outcome was computed. Before writing it, only signal counts, spreads, stop sizes and expected costs of 17 November 2026 were looked at.

## Data

| Set | Dates | Fills | Use |
|---|---|---|---|
| A. Quotes | 5th, 15th, 25th of each month, June 2023 to March 2024 where the archive has them; BTC, ETH, SOL | real best bid and ask | development only (retired data) |
| B. Trades, November | 1-30 November 2026, ten markets | executed buy and sell prices, **indicative only** | development only (retired data) |
| C. Trades, December | 1-30 December 2026, ten markets | executed prices, **indicative only** | first look at data these rules have not seen. NOT confirmation: the rules were written after December, and there are no quotes |
| D. Recorded quotes | from the freeze onward, recorded by `bot scalp start` | real best bid and ask | the only set that can confirm |

All data is Binance, never Vest. Candles are 5-second candles made from individual trades; 1-minute candles are not used. No bid or ask is invented: Binance stopped publishing quotes in early 2024.
Set A is also run through the trade-price method, to measure how far that method is from real quotes.

## What is tested

Four fixed versions: target 1R, 1.5R, 2R, and a 90-second time exit (same stop, no target). Delays 0, 250, 500 and 1000 ms on every order. The primary result uses **500 ms**.
No other parameter is varied. Matched random controls: up to three per signal, same market, day, side and stop distance, 10-120 minutes later, similar volatility, same cost filter.
A second sample ignores the 0.15R cost filter, only to see whether the signal has an edge before costs. It can never be traded.

## Decision

* The question for each version is whether its average net R per trade is above zero at 500 ms, one-sided, trades clustered by day.
* Four versions are tested together (Holm, total 5%). Best-looking versions get no special treatment.
* Confirmation uses set D only, once, on the first day after **30 June 2027** with at least 60 recorded days and 300 filled trades; otherwise the result is "insufficient data" and recording continues.
* It must also beat its random controls and stay above zero at 1000 ms.
* A version whose net result is negative in all of A, B and C is reported as having no evidence of an edge. Nothing is re-tuned to rescue it.

## Interpretations and assumptions

* "Slope positive": the EMA is higher than on the previous completed 15-second candle. "Price above EMA 9": the 5-second close.
* Pullback candle: no new high and a close below the previous close. Two to five in a row must come directly before the trigger candle.
* Trigger: a completed 5-second candle closing above the highest high of the two candles before it.
* Stop: pullback low including the trigger candle, minus one tick and one current spread. Shorts mirror everything.
* Cost estimate: spread, taker fee twice, slippage of half a spread (at least one tick) on each side. The 0.15R limit is an experimental threshold.
* 1R is the loss at the stop including fees. All orders are market orders at the taker fee in `config/fees.json`; no maker fills are assumed. Funding is always charged.
* 15-second market structure is recorded and reported, not used as a filter, because the entry rules do not mention it.
* Target versions are closed after 15 minutes if neither level is reached (added by the developer).
* Stops are assumed to be sent by the bot after the price is reached, so they suffer the delay. A stop resting at the exchange could be faster.
* Top-of-book size is assumed to cover an order of at most $500.
* Account: limits of `config/paper.json`, 1x maximum. The simulation assumes the owner reviews a two-loss pause before the next UTC day.
* Minimum order sizes and ticks of Vest are not published; the check exists but cannot be applied until they are known.
