# RETEST_GOLD: rules and test plan, version 1

Written and frozen before any trade result of this system was computed. The owner supplied the pattern (a 5-minute EUR/USD chart) and chose gold before seeing results.
Known beforehand: the older, looser rule `price_action.breakout_retest` lost money in the earlier research.

## Rules (long; shorts mirror everything)

ATR is the 14-candle average range. The values below are version **as drawn**, read off the example chart.

1. **Level:** the highest high of the last 24 candles, at least 6 candles old, with at least 2 candles whose high is within 0.25 ATR of it.
2. **Breakout:** a candle that opens at or below the level and closes above it, with a body of at least 70% of its range and a range of at least 1.5 ATR.
3. **Pullback:** 3 to 36 candles after the breakout, after price has been at least 1 ATR above the level. A close below the level cancels the setup.
4. **Rejection:** the first candle that dips to within 0.1 ATR of the level or through it, closes at or above it, has a lower wick of at least 60% of its range and a range of at least 0.5 ATR.
5. **Entry:** market order at the next candle's open.
6. **Stop:** the rejection candle's low minus 0.1 ATR. Trades with a stop closer than 0.25 ATR, or with costs above 0.2R (the limit of the ten-system platform), are refused.
7. **Target:** 2R. Exit after 96 candles if neither is reached (added by the developer; the chart does not say).

Version **relaxed** uses the same rules with looser values: 48 candles of history, touches within 0.5 ATR, body 60%, breakout range 1.2 ATR, 3-48 candles of waiting, 0.75 ATR away, within 0.25 ATR of the level, wick 50%, range 0.4 ATR.
It was added before any result was seen, because counting showed only 16 affordable as-drawn signals in almost a year of gold (38 signals on 5m, 10 on 15m, 1 on 1h before costs). The relaxed version has about 57. Signal counts and expected costs were the only things looked at.

Timeframes: 5m (as in the example), 15m and 1h. One position at a time per version and timeframe.

## Data

Binance XAUUSDT perpetual: `COMPARABLE_EXTERNAL`, **not Vest data**. Costs: Vest's published gold taker fee, assumed 1 bp spread and 1 bp slippage per side, funding always paid.

| Set | Use |
|---|---|
| to 30 November 2026 | development only (retired data), proves nothing |
| December 2026 | first look only: the rules were written afterwards |
| from 2 January 2027 | the only data that can confirm |

## Decision

* One test per version, its three timeframes pooled: average net R per trade above zero, daily sums, Newey-West, Holm over two, 5% in total.
* One look, on **1 December 2028**, with at least 50 trades; otherwise "insufficient data". It must also beat its random entries.
* Before that a version can only be stopped (t of -2 or lower with at least 50 trades), never confirmed.
* Random entries: five per signal, same side and stop distance in ATR, 12-288 candles later, same exits and costs.
* With so few trades only a large edge (roughly 0.35R per trade or more) can be confirmed. The as-drawn version will probably end as "insufficient data".
* Nothing else is varied. Timeframes, sessions, sides and regimes are descriptive.
