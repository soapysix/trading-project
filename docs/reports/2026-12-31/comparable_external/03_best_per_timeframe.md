# Best strategy per timeframe

> Data class: **COMPARABLE_EXTERNAL**. **These are NOT Vest prices.** Same underlyings, traded as perpetuals on another venue (see config/data_registry.json); tracking error against Vest is unmeasured. Taker fees and base funding are Vest's published figures; spread (1 bp) and slippage (1 bp per side) are assumptions (config/fees.json, run.json). R is net of costs unless stated.

Top five by the combined rank (net expectancy, profit factor, drawdown), among sufficiently sampled tests. 'Best' means least bad unless the verdict is CANDIDATE.

## 5m

2162 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | BINANCE-NVDAUSDT | 5m | breakout.opening_range | 1.000 | 34 | 0.420 | 0.493 | 0.735 | 2.583 | 1.157 | 7.157 | 17.346 | 2.825 | -0.206 | REJECTED: fails out of sample |
| 13 | BINANCE-NBISUSDT | 5m | ict.mss | 2.750 | 48 | 0.450 | 0.499 | 0.396 | 1.744 | 4.338 | 6.760 | 17.496 | 1.720 | 0.368 | WEAK: positive but not distinguishable from zero |
| 18 | BINANCE-SOLUSDT | 5m | ict.power_of_three | 1.500 | 49 | 0.317 | 0.375 | 0.551 | 1.700 | 3.736 | 2.963 | 5.583 | 1.828 | -0.124 | REJECTED: no edge in training |
| 19 | BINANCE-IRENUSDT | 5m | ict.choch | 3.250 | 30 | 0.661 | 0.717 | 0.400 | 2.099 | 4.011 | 5.684 | 14.091 | 1.747 | -0.124 | REJECTED: fails out of sample |
| 25 | BINANCE-SNDKUSDT | 5m | ict.bos | 2.250 | 66 | 0.444 | 0.496 | 0.455 | 1.818 | 5.861 | 6.906 | 16.028 | 2.270 | 0.098 | REJECTED: fails out of sample |

## 15m

1778 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6 | BINANCE-NBISUSDT | 15m | trend.turtle_55 | 2.750 | 40 | 0.660 | 0.699 | 0.450 | 2.198 | 4.008 | 7.257 | 16.127 | 2.244 | 0.338 | CANDIDATE (fails multiple-testing check) |
| 8 | BINANCE-CRWVUSDT | 15m | breakout.asian_range | 1.500 | 30 | 0.396 | 0.425 | 0.567 | 1.913 | 3.003 | 5.919 | 11.752 | 1.745 | 0.037 | REJECTED: no edge in training |
| 9 | BINANCE-QQQUSDT | 15m | ict.bos | 1.500 | 30 | 0.375 | 0.478 | 0.567 | 1.921 | 3.011 | 4.516 | 8.802 | 1.738 | 0.166 | REJECTED: fails out of sample |
| 14 | BINANCE-CLUSDT | 15m | breakout.vwap_reclaim | 1.000 | 75 | 0.275 | 0.330 | 0.653 | 1.790 | 3.043 | 6.391 | 13.467 | 2.540 | 0.125 | REJECTED: no edge in training |
| 17 | BINANCE-TSLAUSDT | 15m | trend.ema_cross | 3.250 | 34 | 0.535 | 0.663 | 0.382 | 1.862 | 4.027 | 4.151 | 9.310 | 1.569 | 0.264 | REJECTED: fails out of sample |

## 30m

1283 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | BINANCE-ASTSUSDT | 30m | ict.turtle_soup | 1.250 | 32 | 0.352 | 0.431 | 0.625 | 1.937 | 2.002 | 5.609 | 10.344 | 1.868 | 0.118 | REJECTED: no edge in training |
| 10 | BINANCE-NVDAUSDT | 30m | trend.momentum_breakout | 1.750 | 33 | 0.699 | 0.771 | 0.636 | 2.917 | 4.004 | 7.772 | 19.328 | 3.073 | 0.297 | CANDIDATE (fails multiple-testing check) |
| 12 | BINANCE-NATGASUSDT | 30m | ict.order_block | 2.000 | 31 | 0.371 | 0.521 | 0.484 | 1.718 | 3.011 | 3.617 | 7.627 | 1.431 | 0.101 | REJECTED: no edge in training |
| 15 | BINANCE-SNDKUSDT | 30m | ict.fvg | 2.000 | 39 | 0.435 | 0.472 | 0.487 | 1.846 | 4.090 | 5.636 | 12.460 | 1.818 | 0.302 | WEAK: positive but not distinguishable from zero |
| 21 | BINANCE-BTCUSDT | 30m | trend.adx_trend | 2.500 | 59 | 0.413 | 0.550 | 0.441 | 1.722 | 5.116 | 2.848 | 6.378 | 1.930 | -0.091 | REJECTED: no edge in training |

## 1h

661 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | BINANCE-HYPEUSDT | 1h | price_action.double_bottom | 1.000 | 34 | 0.560 | 0.597 | 0.794 | 3.696 | 2.007 | 6.784 | 15.612 | 4.027 | 0.330 | REJECTED: fails out of sample |
| 4 | BINANCE-ZECUSDT | 1h | ict.mss | 0.750 | 31 | 0.378 | 0.400 | 0.806 | 2.941 | 2.564 | 4.528 | 7.847 | 3.029 | 0.272 | CANDIDATE (fails multiple-testing check) |
| 5 | BINANCE-NATGASUSDT | 1h | trend.donchian | 1.250 | 38 | 0.377 | 0.410 | 0.632 | 2.021 | 3.011 | 5.603 | 11.263 | 2.159 | 0.127 | REJECTED: fails out of sample |
| 11 | BINANCE-HOODUSDT | 1h | trend.pullback | 1.250 | 45 | 0.304 | 0.370 | 0.600 | 1.759 | 3.005 | 4.124 | 7.125 | 1.890 | 0.093 | REJECTED: no edge in training |
| 16 | BINANCE-CRWVUSDT | 1h | vsa.no_supply_no_demand | 1.250 | 39 | 0.321 | 0.363 | 0.615 | 1.813 | 3.398 | 6.903 | 14.529 | 1.839 | -0.088 | REJECTED: fails walk-forward |

## 4h

80 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 7 | BINANCE-SOLUSDT | 4h | vsa.no_supply_no_demand | 1.750 | 33 | 0.462 | 0.540 | 0.545 | 2.041 | 3.516 | 3.318 | 6.948 | 1.980 | -0.020 | REJECTED: no edge in training |
| 57 | BINANCE-BTCUSDT | 4h | ict.power_of_three | 0.500 | 41 | 0.163 | 0.219 | 0.805 | 1.830 | 2.019 | 2.873 | 3.830 | 1.787 | -0.033 | REJECTED: no edge in training |
| 131 | BINANCE-ETHUSDT | 4h | price_action.inside_bar | 0.750 | 32 | 0.163 | 0.213 | 0.688 | 1.512 | 3.405 | 1.727 | 2.625 | 1.139 | 0.489 | REJECTED: fails out of sample |
| 168 | BINANCE-ETHUSDT | 4h | mean_reversion.bollinger | 0.750 | 45 | 0.129 | 0.178 | 0.667 | 1.381 | 3.026 | 1.787 | 2.580 | 1.058 | -0.088 | REJECTED: no edge in training |
| 179 | BINANCE-SOLUSDT | 4h | mean_reversion.bollinger | 0.750 | 50 | 0.122 | 0.165 | 0.660 | 1.357 | 2.315 | 1.840 | 2.628 | 1.055 | -0.003 | REJECTED: fails out of sample |

## 1d

3 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 336 | BINANCE-ETHUSDT | 1d | breakout.prev_day_sweep | 0.500 | 32 | 0.089 | 0.131 | 0.750 | 1.343 | 4.236 | 1.271 | 1.605 | 0.760 | 0.227 | REJECTED: no edge in training |
| 2193 | BINANCE-SOLUSDT | 1d | breakout.prev_day_sweep | 0.500 | 42 | -0.061 | -0.031 | 0.643 | 0.832 | 7.973 | -0.900 | -1.058 | -0.548 | 0.140 | REJECTED: no edge in training |
| 2390 | BINANCE-ZECUSDT | 1d | breakout.prev_day_sweep | 0.500 | 41 | -0.064 | -0.046 | 0.634 | 0.827 | 9.222 | -0.940 | -1.108 | -0.564 | -0.102 | REJECTED: fails out of sample |
