# SCALPER_5S_15S: first report (1 January 2027)

**Result: no evidence of an edge. All four exit versions lost after costs in all three data sets, and the entry signal was not reliably better than random entries.** Nothing is approved; the system stays in paper mode.

Rules, costs and test plan were frozen and pushed (commit `a7187f9`) before any trade outcome was computed: [test plan](../../../SCALPER_TEST_PLAN.md). Nothing was changed afterwards to improve results.

## Data

| Set | Market-days | Fills | Status |
|---|---|---|---|
| A: 30 days, June 2023 to March 2024, BTC ETH SOL | 90 | **real bid and ask** | retired, development only |
| B: November 2026, ten markets | 300 | executed trade prices, **indicative only** | retired, development only |
| C: December 2026, ten markets | 300 | executed trade prices, **indicative only** | first look; not confirmation |

All prices are Binance futures, **not Vest**. Binance stopped publishing historical quotes in early 2024, so no real bid/ask exists for 2026. Fees are Vest's published taker fees; spreads are the observed Binance ones.
Candles are real 5-second candles made from individual trades.

On the days of set A, the trade-price method gave 1R/1.5R/2R results 0.01-0.02R better than real quotes, and about 0.05R better without the cost filter. Sets B and C are therefore probably slightly flattered.

## Results at 500 ms delay, after costs

| Exit | A: trades | A: net R | B: trades | B: net R | C: trades | C: net R |
|---|---|---|---|---|---|---|
| 1R | 425 | -0.151 | 1,220 | -0.049 | 1,343 | -0.059 |
| 1.5R | 418 | -0.139 | 1,203 | -0.033 | 1,332 | -0.095 |
| 2R | 415 | -0.124 | 1,191 | -0.044 | 1,318 | -0.107 |
| 90 seconds | 416 | -0.168 | 1,210 | -0.069 | 1,330 | -0.045 |

In set A the losses are clear (t from -2.8 to -3.4). In B and C each single loss could still be chance (t from -0.9 to -2.0), but none of the twelve results is positive.

| Measure (range over the four exits) | A | B | C |
|---|---|---|---|
| Win rate | 32-46% | 35-51% | 33-50% |
| Average holding time, seconds | 68-136 | 68-136 | 69-146 |
| Profit factor | 0.70-0.82 | 0.87-0.95 | 0.84-0.91 |
| Before costs, R per trade (mid price to mid price) | -0.05 to 0.00 | see CSV, flattered | see CSV, flattered |
| Costs, R per trade | 0.09-0.11 | 0.09-0.11 | 0.07-0.11 |
| Costs as a share of gross winnings | 19-26% | 18-22% | 16-20% |
| Average spread, bps | 0.18-0.19 | 0.22 | 0.28 |
| Average slippage against the signal price and exit level, bps | -0.3 to +0.2 | -0.5 to -0.7 | -0.5 to -1.1 |

Negative slippage means the price moved in the trade's favour on average while the order was travelling, mostly targets filled beyond their level. It is not free money: the net figures already include it.

## Is the signal better than random?

Random entries had the same market, day, direction and stop distance, 10-120 minutes later. Signal minus random, net R:

| Exit | A | B | C |
|---|---|---|---|
| 1R | -0.02 | +0.05 | +0.01 |
| 1.5R | -0.02 | +0.06 (t 2.1) | -0.05 |
| 2R | -0.01 | +0.05 | -0.06 |
| 90 seconds | -0.01 | +0.01 | 0.00 |

The best November figure did not repeat in December. Ignoring the cost filter (up to 19,000 signals per set) the difference is at most 0.02R, far below the costs.

## Why: the stops are small compared with the costs

* Only 5-6% of signals pass the 0.15R cost limit: 439 of 8,858 in A, 1,253 of 23,974 in B, 1,390 of 24,360 in C.
* The median signal risks 6-7 bps. Two taker fees alone are 2 bps in crypto and stocks, so a typical trade starts about 0.38R behind.
* Without the filter the average net result is -0.19R to -0.37R per trade.

## Execution delay

Delay is not what breaks it: every version already loses at 0 ms in all three sets. At 1 second, 1R in A is -0.128R and in C -0.069R. Differences between delays are small and not consistent. All versions: `delays.csv`.

## The $500 account

Full limits: 0.25% risk, 1x, one position, three entries per 15 minutes, $2.50 a day, pause after two losses, stop at $492.50. The simulation assumes you review each two-loss pause before the next UTC day.

| Exit | A | B | C |
|---|---|---|---|
| 1R | -$7.63, stopped after 18 trades | -$7.52, stopped after 77 | -$7.51, stopped after 89 |
| 1.5R | -$7.50, stopped after 15 | -$7.52, stopped after 54 | -$7.50, stopped after 51 |
| 2R | -$7.56, stopped after 16 | -$7.50, stopped after 85 | -$7.52, stopped after 90 |
| 90 seconds | -$7.50, stopped after 40 | -$4.17 | -$7.52, stopped after 124 |

Eleven of twelve accounts hit the safety floor. Four fell more than $10 from their peak, which a trailing drawdown rule would not allow (the real rule is still UNVERIFIED).
The 1x limit keeps average risk at $0.69-$1.06, below the $1.25 budget, because tight stops need more position than $500 allows.

## Breakdowns

By market, session, volatility, spread, 15-second structure and direction: `by_*.csv` in each folder. These were looked at only to describe the results. HYPE was slightly positive in B (three of four exits) and C (all four); with about 150 trades a month and some 30 groups examined, that is what chance produces, and it is not a reason to trade HYPE.
Performance by timeframe has only one entry, because the system has one fixed timeframe pair (15-second trend, 5-second entry).

## Live paper service

Built and run on real quotes on 1 January 2027; the live engine reproduced the backtest's trades in the automated test. Binance refuses this server's location (HTTP 451), so it ran on Coinbase **spot** quotes instead. Coinbase's polled trade list is up to 5.4 s late, so that source acts about 7 s after each candle: it tests the system but is much too slow to judge the strategy.
In about 12 minutes it received 5,300 quotes and 5,700 trades with no errors or late trades, and produced 3 signals, 6.8-7.0 s after the candle close. All were refused (two for cost, one for an invalid stop), so **no live paper order has been filled yet**; fills have been exercised only in tests and in a replay of 17 November.

## Not complete

* Vest prices, spreads, tick sizes and minimum sizes: not available. The minimum-size check exists but cannot be applied.
* Confirmation needs recorded live Binance quotes (set D): **none so far**. Decision once, after 30 June 2027, with at least 60 days and 300 trades.
* The Binance websocket source is written but has **never been connected**, because this server cannot reach it.
* Order submission, stop and target confirmation times are simulated; only data arrival and signal calculation are measured. There is no broker connection to measure.
* Recorded days are stored, but the confirmation test over them still has to be run with a small script; no command does it yet.
* Live trading: not possible in this module.
