# Twelve scalping engines: first report (1 January 2027)

**No engine is promoted.** Nine of twelve lose after costs in every data set. Volatility squeeze is the only one above zero in all three, by an amount that is well within luck.

Rules, regimes, simulator and [test plan](../../../ENGINES_TEST_PLAN.md) were frozen and pushed (commit `7896882`) before any outcome was computed. Nothing was changed afterwards. Prices are Binance, **never Vest**.

Net R per trade, each engine's pre-chosen target, 500 ms delay, trades in brackets:

| Engine | Real quotes 2023-24 | November 2026 | December 2026 |
|---|---|---|---|
| Volatility squeeze | +0.059 (165) | +0.008 (424) | +0.055 (492) |
| Order flow absorption | -0.059 (244) | -0.053 (1171) | +0.010 (1098) |
| Opening range | -0.358 (76) | -0.017 (185) | +0.009 (213) |
| Trend pullback | -0.077 (472) | -0.101 (1352) | -0.027 (1298) |
| Fibonacci micro-pullback | -0.022 (428) | -0.025 (1119) | -0.052 (1271) |
| VWAP reclaim | -0.075 (899) | -0.066 (2597) | -0.054 (2372) |
| Microstructure reversal | -0.120 (80) | -0.050 (410) | -0.059 (386) |
| Range reversal | -0.110 (1958) | -0.067 (5841) | -0.066 (5857) |
| Momentum exhaustion | -0.110 (439) | -0.053 (1264) | -0.070 (1155) |
| Breakout and retest | -0.142 (264) | -0.160 (701) | -0.075 (577) |
| Momentum burst | -0.293 (128) | -0.057 (493) | -0.082 (539) |
| Liquidity sweep | -0.167 (359) | -0.107 (719) | -0.139 (1033) |

Retired data (first two columns) proves nothing. December is a first look at data the rules had not been run on; the rules were written after it, so it does not confirm either.

## Why volatility squeeze is not a winner yet

* t-values of 0.8, 0.2 and 1.0. About 1.6 is the usual bar for ONE test; the best of twelve needs about 2.6.
* November and December use executed trade prices. On the same quote-day signals that method flatters results by 0.02R per trade on average (0.01 to 0.04R by engine).
* ZEC gives 225 of its 492 December trades.

## Accounts ($500, all limits)

Shared by all twelve: -$5.21 on the quote days, and stopped at the $492.50 floor on 12 November and 10 December in those months. Alone, volatility squeeze ended at -$0.53, -$7.51 (stopped) and +$12.21: the same rules, very different luck.

## Not complete

* Decision once, on 1 July 2027, from data since 2 January 2027. No trades count yet.
* Paper trading runs one day behind on the archive, not second by second. Binance's live feed is not available to this server.
* No real quotes exist after early 2024, so new results are indicative. A passing engine would still need real quotes, Vest's prices and Vest's written permission.
* No order-book depth: absorption uses real aggressive buy and sell volume, not resting orders. It is not a footprint chart.
* The first 2 h 15 min of each UTC day are not traded (the regime needs history).
* Live trading is disabled.

One report per engine is in this folder, `ranking_*.csv` has all figures, `dashboard.html` shows them together.
