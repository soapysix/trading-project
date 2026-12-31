# Ten trading systems: first report (2026-12-31)

**No system made money after costs in December 2026, the first month of data the rules had never seen. Eight of the ten are stopped for futility. Nothing is confirmed and nothing is approved for live trading.**

All prices are Binance futures (`COMPARABLE_EXTERNAL`), never Vest prices. 1R is the planned loss of a trade including costs. Spread and slippage are assumptions; commission and funding are Vest's published rates.

## How the test was protected
1. Rules, parameters, costs and ten hypotheses were fingerprinted and pushed at 20:47 UTC (commit `9f097f9`), before any candle after 2026-11-30 was downloaded.
2. December (1-30) was then opened once: 46 markets, no gaps, 63,166 closed trades.
3. Each system is one hypothesis (all its rules together). Confirmation is possible on only two dates, 2027-06-30 and 2027-12-01, with a Holm correction over the ten systems. Until then a system can only be stopped.

## Results per trade

| System | December: trades | before costs | after costs | t | Old data: before | after | Verdict |
|---|---|---|---|---|---|---|---|
| Volatility | 3,123 | +0.022 | -0.027 | -0.5 | +0.022 | -0.025 | wait |
| Session | 4,686 | -0.013 | -0.080 | -2.3 | +0.007 | -0.060 | stopped |
| SMC | 11,650 | -0.008 | -0.083 | -6.1 | 0.000 | -0.074 | stopped |
| Wyckoff | 2,686 | -0.043 | -0.104 | -3.3 | -0.009 | -0.069 | stopped |
| ICT | 20,502 | -0.023 | -0.111 | -4.7 | +0.010 | -0.077 | stopped |
| Mean reversion | 9,094 | -0.031 | -0.116 | -6.0 | -0.009 | -0.093 | stopped |
| Order flow | 3,215 | -0.020 | -0.125 | -5.3 | -0.028 | -0.137 | stopped |
| Momentum | 2,903 | -0.120 | -0.160 | -2.0 | +0.049 | +0.010 | stopped |
| Trend | 5,058 | -0.123 | -0.172 | -1.5 | +0.072 | +0.020 | wait |
| Stat arb | 249 | -0.111 | -0.198 | -2.5 | -0.048 | -0.138 | stopped |

* Trend and momentum were the only two above zero on old data, with t of 0.5 and 0.4, so chance explains both. About 79% of the old trend profit came from one market (ZEC).
* Momentum's stop is marginal (t -2.04 against a limit of -2). December was one bad month for trend-type systems; one month says little about them.
* Of 81 entry rules, 12 were positive after costs on old data, 5 in December and **none in both**.
* No market regime is suitable for any system under the predefined test (t of at least 3).
* Time needed to detect an edge of 0.10R per trade: ICT, SMC, mean reversion and order flow under a month; Wyckoff, session and volatility about 2-4 months; stat arb and momentum about a year; trend more than two years. Trend may therefore stay undecided even in December 2027.

Win rate, profit factor, drawdown, Sharpe, Sortino, recovery, frequency, holding time and every breakdown: `systems.csv`, `breakdown.csv`, `setups.csv` and the [dashboards](dashboards/index.html).

## The $500 account
* **Shared account, all ten systems, one position at a time:** 13 trades, -$6.79, ended at $493.21. By 7 December too little room was left above the $492.50 floor for another full-risk trade. It never risked more than 0.25% at once.
* **Each system alone:** all ten ended below $500 (between -$0.74 and -$7.50); seven were stopped at the floor.
* **Fresh shared account each month of old data:** 13 of 21 were stopped within 30 days, 6 of 21 made money, median -$6.53.
* **Fixed or trailing matters.** The shared account fell $9.21 from its highest point, and three single-system accounts fell more than $10 from theirs. Under a trailing rule those three would have broken a $10 limit while still above $490. The Vest drawdown calculation stays UNVERIFIED.
* **Weekend gaps are the largest account risk.** Of 600,225 old trades, 91 lost more than 5R and the worst about 12R (oil, reopening on a Sunday). At $1.25 per trade that is about $15, more than the whole $10 drawdown, and no stop order prevents it.

## Overlap
* ICT and SMC are close to one bet: daily correlation 0.66 on old data and 0.81 in December, and 52% of SMC signals had an ICT signal in the same market, direction and hour. Trend and momentum correlate at 0.64.
* Mean reversion, stat arb, order flow and trend are nearly unrelated (-0.13 to 0.19). They would complement each other, but combining losing systems only smooths the loss.
* The shared account refused 17,297 candidates in December because systems pointed in opposite directions on the same market.

## Correction to earlier reports: Sandisk split
Sandisk split 8-for-1 on 2026-11-20 and Binance's raw file is not adjusted, so an 88% false price drop was in the data behind the validation and diagnostic reports.
* It is now corrected in the data (`config/corporate_actions.json`), and every import is checked for similar jumps.
* Rerunning the earlier validation for this market moves its result from -0.083R to -0.036R, and the pooled result of all markets by 0.001R. No setup became a candidate and none of the six closest was a Sandisk test, so the conclusions stand. The older SNDK tables themselves were not regenerated.
* It was found **after** December was opened. No rule was changed. Without the correction the ten December results differ by at most 0.006R and every verdict is the same.

## Limits
* The portfolio manager's quality pause is strict: it checks repeatedly, so a pause is a precaution, not a verdict. Trend is paused although its hypothesis is still open.
* Account simulations count open trades at full planned risk but do not mark them to market in between, treat the two-loss pause as lasting until the next UTC day, and ignore Vest's unknown minimum order sizes.
* Order flow uses real executed trades with aggressor side on six markets. It has no order-book depth. Its old data covers only two months.
* Pairs trade on hourly closes, so jumps can exceed the planned stop. MSTR/BTC was refused: only 72% of its hours are synchronized.
