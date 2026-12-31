# Why every setup failed: diagnostic report

> **Correction, added later on 2026-12-31:** the Sandisk (SNDK) candles used here miss an 8-for-1 split on 2026-11-20. Corrected, that market's result changes from -0.083R to -0.036R and the pooled result by 0.001R; the conclusions stand. See the [platform report](../platform/PLATFORM_REPORT.md).

2026-12-31. External Binance data (`COMPARABLE_EXTERNAL`), **not Vest prices**. No strategy rule was changed and nothing was optimised.
**No strategy is approved for live trading.** Full tables: [tables.md](tables.md).

## Answer

1. **The entries carry almost no information.** After a signal, price moves about as it does after a randomly timed entry with the same direction and stop size.
2. **Costs then turn "about zero" into a steady loss.** Costs average 0.117R per trade; the setups earn 0.023R before costs.
3. **The six near-misses are what luck produces.** The same procedure run on random entries yields 5.4 near-misses on average. We found 6.
4. **Our procedure is also weak at confirming real edges.** It would miss most genuine ones, so "nothing passed" is not proof that nothing works.
   The stronger evidence is the pooled result: across millions of trades, no setup earns enough before costs to pay for them.

## How this was tested

| Rule | Detail |
|---|---|
| Holdout | The last 20% of each dataset had already been viewed. It is used here only to take apart results already published, for descriptions and to compare the same fixed procedure with random entries. It was not used to choose anything. |
| New experiments | First 80% only. Settings fixed in advance, same for every setup (target 2R unless stated). |
| Control group | Each signal's direction and stop size (in ATR), same hour of day, entered 1-5 days later at random. |
| Engine check | The diagnostic engine reproduces all 5,967 judged results to rounding error, and 17,884 individual trades of the project's simulator. |

A first version of the control allowed entries *before* the signal. That let it profit from the move that caused the signal, so it was replaced before any conclusion was drawn.

## 1. Where the loss comes from

Average per judged test, published out-of-sample (OOS) trades. 1R = amount risked, costs included.

| Component | R per trade | Share of costs | Status |
|---|---|---|---|
| Price result before costs | +0.0226 | | |
| Slippage | -0.0475 | 41% | assumed, 1 bp per side |
| Commission | -0.0402 | 34% | published by Vest |
| Spread | -0.0238 | 20% | assumed, 1 bp |
| Funding | -0.0053 | 5% | published base rate |
| **Net** | **-0.0943** | | |

* 61% of the cost is assumed. But the **published commission and funding alone (0.046R) already exceed the 0.023R** earned before costs.
* Costs weigh most on short timeframes, because the stop is close to the entry: 0.167R per trade on 5m, 0.062R on 1h, 0.045R on 4h.
* Longer timeframes cost less but earned nothing before costs either (1h -0.011R, 4h -0.004R).

Correction: the earlier summary quoted +0.029R before costs. That used a slightly different definition of R (stop distance without costs) and cannot be
subtracted from the net figure. The like-for-like figure is +0.023R.

## 2. Gross and net rankings

Published OOS, average over markets and timeframes. All 54 setups are in [tables.md](tables.md) and `ranking_setups_gross_and_net.csv`; every single test is in `cost_attribution_per_test.csv`.

| Gross rank | Setup | Gross R | | Net rank | Setup | Net R | Net R, first 80% at 2R |
|---|---|---|---|---|---|---|---|
| 1 | breakout.london | 0.108 | | 1 | breakout.london | 0.036 | -0.050 |
| 2 | trend.momentum_breakout | 0.092 | | 2 | ict.power_of_three | 0.024 | -0.060 |
| 3 | vsa.no_supply_no_demand | 0.089 | | 3 | trend.donchian | 0.018 | -0.071 |
| 4 | trend.donchian | 0.088 | | 4 | wyckoff.reaccum_redistrib | 0.015 | -0.083 |
| 5 | wyckoff.reaccum_redistrib | 0.086 | | 5 | breakout.opening_range | 0.013 | -0.056 |

**The leaders do not hold up.** Every setup is negative net on the larger first 80%, including all five net leaders. Trend setups look better in the final
period, when many of these markets fell sharply (median stock contract -17%, metals -20%).

## 3. The six closest setups

All six passed five checks and failed one: the correction for running many tests.

| Setup | Train R | Validation R | OOS R | Walk-forward R | t (needs 2) | p | p needed at its rank | Result |
|---|---|---|---|---|---|---|---|---|
| NVDA 30m momentum_breakout | 0.201 | 0.051 | 0.699 | 0.297 | 3.07 | 0.0011 | 0.00005 | **fails** |
| ZEC 1h ict.mss | 0.019 | 0.073 | 0.378 | 0.272 | 3.03 | 0.0012 | 0.00007 | **fails** |
| ZEC 30m momentum_breakout | 0.112 | 0.392 | 0.790 | 0.407 | 2.45 | 0.0072 | 0.00018 | **fails** |
| NBIS 15m turtle_55 | 0.151 | 0.320 | 0.660 | 0.338 | 2.24 | 0.0124 | 0.00023 | **fails** |
| ASTS 30m vwap_reclaim | 0.079 | 0.139 | 0.356 | 0.047 | 2.17 | 0.0151 | 0.00030 | **fails** |
| ZEC 1h ict.ifvg | 0.024 | 0.198 | 0.303 | 0.116 | 2.08 | 0.0188 | 0.00039 | **fails** |

Further warning signs (descriptive):

| Setup | OOS trades | What stands out |
|---|---|---|
| NVDA 30m momentum_breakout | 33 | 24 of 33 were shorts while NVDA fell 33%. Validation turns negative without its best three trades. 5m and 15m versions lose. |
| ZEC 1h ict.mss | 31 | Training edge vanishes without its best three trades. Loses on 15m. Averages -0.003R on the other four crypto markets. |
| ZEC 30m momentum_breakout | 58 | The most consistent of the six, but ZEC rose about 15-fold over the full period. Same setup on 32 other markets: 0.067R. |
| NBIS 15m turtle_55 | 40 | NBIS fell 40%; 31 of 40 trades came in November. 5m and 30m versions lose. |
| ASTS 30m vwap_reclaim | 44 | Nearly all profit came from 16 shorts while ASTS fell 27%; the 28 longs made 0.029R. Average on 41 other markets: -0.058R. |
| ZEC 1h ict.ifvg | 71 | Training edge is 0.004R without its best three trades. Loses on all four other crypto markets, average -0.197R. |

Three of the six are one market, ZEC, so they are not three independent findings. All six remain in research only.

## 4. Entry rules

| Question | Finding | Evidence |
|---|---|---|
| Poor entries? | **Yes: little better than random timing.** | Gross at 2R: -0.008R for setups, -0.011R for random entries. 16 bars after entry the move is -0.005 ATR for both. |
| Too late? | **The move has already happened, but waiting is not the cause.** | Price has already moved 0.55 ATR in the signal bar, then about 0.00 ATR over the next 8 bars. Entering 1, 2, 4 or 8 bars later gives the same result as the control group. |
| Too restrictive? | **Not the cause of the losses, but it does starve the tests.** | 60% of tests had too few trades (73% on 1h, 97% on 4h). Those 368,891 trades, pooled, made -0.011R gross. Signal frequency has no link to gross result (rank correlation -0.06 to +0.10 on 5m-4h). |
| Displacement threshold? | **No consistent effect.** | Halving it or raising it by half moved five ICT setups by -0.03 to +0.02R gross, in different directions. |

**Is any setup better than random?** Five of 49 beat the control group by a small margin: momentum_breakout, turtle_55, donchian, no_supply_no_demand and breaker,
by 0.02 to 0.04R. That is far less than their costs. When trades from the same week are treated as related, none of their gross results differs clearly
from zero (t between 0.2 and 1.1). Two setups are worse than random: ma_reversion and sos_sow.

## 5. Exits and stops

**Not responsible.** In all 12 stop and exit variants, setups and random entries differ by less than 0.006R gross.

| Exit rule | Gross, setups | Gross, random | Net, setups |
|---|---|---|---|
| Stop, 2R target (reference) | -0.008 | -0.011 | -0.136 |
| Stop half as wide | -0.018 | -0.021 | -0.234 |
| Stop 3x as wide | 0.003 | 0.002 | -0.052 |
| Breakeven at 1R | -0.006 | -0.008 | -0.135 |
| Trailing stop, 4 ATR | 0.042 | 0.041 | -0.093 |
| Exit after 32 bars | 0.029 | 0.030 | -0.108 |

* Wider stops lose less because costs become a smaller part of R. They add no edge.
* 46% of stopped trades later reached 2R (within 64 bars of entry). It is also 46% for random entries, so this is normal noise, not badly placed stops.
* The simulator is slightly pessimistic: random entries with zero costs lose about 0.017R, partly because a candle touching both stop and target counts
  as a stop. That is far too small to explain the result.

## 6. Is the Binance data representative?

**Of the underlying markets, yes, where checked. Of Vest, still unknown.** Vest's own prices are not available from any source used here.

| Independent source (hourly, Nov 2026) | Return correlation | Typical price gap | Drift around that gap (95%) |
|---|---|---|---|
| Nasdaq NVDA | 0.997 | 18 bps | 10 bps |
| Nasdaq ASTS | 0.999 | 21 bps | 15 bps |
| OANDA gold | 0.999 | 17 bps | 5 bps |
| Coinbase ZEC | 0.999 | 7 bps | 10 bps |

* **Signals still differ between sources.** Ten setups on gold and ZEC gave 159 of 174 (91%) of the same signals. About one in ten will differ on Vest too.
* **Stock contracts are thin**: a median of about $92,000 traded per 5 minutes in US hours and $24,000 outside. A flat 1 bp spread and slippage is probably too optimistic outside US hours.
* **History is short.** Stock contracts cover about 230 days, with a median OOS period of 47 days: one market phase, not several.
* Coverage gaps remain: no FX or index data.
* Only four markets and a few weeks were compared, so this does not certify all 46.

## 7. Cost sensitivity

R:R choices kept as published; only costs change.

| Costs | OOS net R | OOS tests positive | Validation net R |
|---|---|---|---|
| none | +0.020 | 52% | +0.002 |
| 0.25x | -0.015 | 43% | -0.042 |
| 0.5x | -0.044 | 37% | -0.078 |
| **1x (used)** | **-0.094** | **28%** | **-0.138** |
| 2x | -0.172 | 19% | -0.225 |

Break-even needs costs below about a quarter of the assumed level. **Even at zero cost the average is close to nothing**, so cheaper execution alone would not fix this.

## 8. Overfitting and multiple testing

| Check | Result |
|---|---|
| Whole procedure on random entries, 100 runs | 5.4 near-misses on average (range 0-12). 44% of runs found 6 or more. |
| Zero costs, real setups | 51 near-misses; random entries give 41 on average (34-53). One result also passes the multiple-testing check. |
| Best training decile | 0.220R in training, -0.046R in validation, 0.000R OOS. Selecting on training results mostly selected noise. |
| Probability of backtest overfitting | 39% on average (50% = the best past setup is no better than a coin toss). Much of the remaining persistence is likely just some setups costing less than others. |
| Tests with t of 2 or more | 29, against 1,193 with t of -2 or less |
| Real setups vs random, OOS average | -0.094R vs -0.113R (range of random runs -0.118 to -0.108). A small real difference of about 0.02R, against costs of 0.117R. |

**Weaknesses found in our own procedure**

* **Low power.** The median test has 68 OOS trades and needs about 0.31R per trade to reach t = 2. We planted entries that were deliberately right 70% of the time (0.21R gross):
  only 16% became near-misses and 2% passed everything.
* **Walk-forward is not independent.** Its windows overlap the validation and OOS periods, so passing it adds less than it appears to.
* **The 100 random runs share the same price history,** so they understate how much results could vary in other periods.

## Conclusions

| Possible cause | Verdict |
|---|---|
| Entries without predictive value | **Main cause** |
| Trading costs | **Turn a near-zero result into a loss**; worst on 5m |
| Exits and stops | Not a cause |
| Filters too strict | Not a cause of losses; leaves too few trades to judge on 1h and above |
| Data quality | No fault found; Vest-specific differences unmeasured |
| Overfitting | Explains the near-misses |

## Proposed next steps (nothing done yet)

1. **Retire the holdout.** All data up to 2026-11-30 is now used. Only later data can confirm anything.
2. **Do not tune the current setups.** Tuning exits or thresholds on entries with no information would only fit noise.
3. **If research continues, fix the procedure first:** few hypotheses written down in advance, tested pooled across markets instead of 14,904 separate slices, with the needed number of trades calculated beforehand.
4. **Replace assumed costs with measured ones** once Vest confirms that reading its displayed prices automatically is allowed.
5. **One candidate hypothesis:** breakout-type trend entries on 1h, pooled. This idea comes from data already seen, so it is a guess to test on new data, not a result.

## Reproduce

Needs the downloaded data in `data/`, a C compiler, and for `represent.py` the hourly comparison prices (not redistributed).

```bash
python scripts/diagnostics/detect_all.py && python scripts/diagnostics/verify.py && python scripts/diagnostics/experiments.py && python scripts/diagnostics/bias.py 100 && python scripts/diagnostics/represent.py && python scripts/diagnostics/tables.py
```
