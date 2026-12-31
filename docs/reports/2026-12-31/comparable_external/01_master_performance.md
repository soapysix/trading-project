# Master strategy performance report

> Data class: **COMPARABLE_EXTERNAL**. **These are NOT Vest prices.** Same underlyings, traded as perpetuals on another venue (see config/data_registry.json); tracking error against Vest is unmeasured. Taker fees and base funding are Vest's published figures; spread (1 bp) and slippage (1 bp per side) are assumptions (config/fees.json, run.json). R is net of costs unless stated.

14904 distinct setup/instrument/timeframe tests (2484 alias rows removed); 5967 had enough trades.

| Verdict | Tests |
|---|---|
| INSUFFICIENT DATA | 8937 |
| REJECTED: no edge in training | 3861 |
| REJECTED: fails out of sample | 1757 |
| WEAK: positive but not distinguishable from zero | 276 |
| REJECTED: fails walk-forward | 67 |
| CANDIDATE (fails multiple-testing check) | 6 |

Expected false positives: with 5967 tests, about 136 would show t >= 2 by luck alone. Survivors must also pass a Benjamini-Hochberg check at 10% false-discovery rate.

**Setups that pass everything: 0.**

_none_

Across all sufficiently sampled tests: mean OOS expectancy -0.094R net, +0.029R before costs; 28% of tests positive net.

## Ranking (top 40)

Ordered by the average of three out-of-sample ranks: net expectancy, profit factor, and drawdown (scaled by the square root of trade count so busy setups are not penalised). Win rate is shown but not used. The order is not proof of profitability: read the verdict column.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | BINANCE-HYPEUSDT | 1h | price_action.double_bottom | 1.000 | 34 | 0.560 | 0.597 | 0.794 | 3.696 | 2.007 | 6.784 | 15.612 | 4.027 | 0.330 | REJECTED: fails out of sample |
| 2 | BINANCE-NVDAUSDT | 5m | breakout.opening_range | 1.000 | 34 | 0.420 | 0.493 | 0.735 | 2.583 | 1.157 | 7.157 | 17.346 | 2.825 | -0.206 | REJECTED: fails out of sample |
| 3 | BINANCE-ASTSUSDT | 30m | ict.turtle_soup | 1.250 | 32 | 0.352 | 0.431 | 0.625 | 1.937 | 2.002 | 5.609 | 10.344 | 1.868 | 0.118 | REJECTED: no edge in training |
| 4 | BINANCE-ZECUSDT | 1h | ict.mss | 0.750 | 31 | 0.378 | 0.400 | 0.806 | 2.941 | 2.564 | 4.528 | 7.847 | 3.029 | 0.272 | CANDIDATE (fails multiple-testing check) |
| 5 | BINANCE-NATGASUSDT | 1h | trend.donchian | 1.250 | 38 | 0.377 | 0.410 | 0.632 | 2.021 | 3.011 | 5.603 | 11.263 | 2.159 | 0.127 | REJECTED: fails out of sample |
| 6 | BINANCE-NBISUSDT | 15m | trend.turtle_55 | 2.750 | 40 | 0.660 | 0.699 | 0.450 | 2.198 | 4.008 | 7.257 | 16.127 | 2.244 | 0.338 | CANDIDATE (fails multiple-testing check) |
| 7 | BINANCE-SOLUSDT | 4h | vsa.no_supply_no_demand | 1.750 | 33 | 0.462 | 0.540 | 0.545 | 2.041 | 3.516 | 3.318 | 6.948 | 1.980 | -0.020 | REJECTED: no edge in training |
| 8 | BINANCE-CRWVUSDT | 15m | breakout.asian_range | 1.500 | 30 | 0.396 | 0.425 | 0.567 | 1.913 | 3.003 | 5.919 | 11.752 | 1.745 | 0.037 | REJECTED: no edge in training |
| 9 | BINANCE-QQQUSDT | 15m | ict.bos | 1.500 | 30 | 0.375 | 0.478 | 0.567 | 1.921 | 3.011 | 4.516 | 8.802 | 1.738 | 0.166 | REJECTED: fails out of sample |
| 10 | BINANCE-NVDAUSDT | 30m | trend.momentum_breakout | 1.750 | 33 | 0.699 | 0.771 | 0.636 | 2.917 | 4.004 | 7.772 | 19.328 | 3.073 | 0.297 | CANDIDATE (fails multiple-testing check) |
| 11 | BINANCE-HOODUSDT | 1h | trend.pullback | 1.250 | 45 | 0.304 | 0.370 | 0.600 | 1.759 | 3.005 | 4.124 | 7.125 | 1.890 | 0.093 | REJECTED: no edge in training |
| 12 | BINANCE-NATGASUSDT | 30m | ict.order_block | 2.000 | 31 | 0.371 | 0.521 | 0.484 | 1.718 | 3.011 | 3.617 | 7.627 | 1.431 | 0.101 | REJECTED: no edge in training |
| 13 | BINANCE-NBISUSDT | 5m | ict.mss | 2.750 | 48 | 0.450 | 0.499 | 0.396 | 1.744 | 4.338 | 6.760 | 17.496 | 1.720 | 0.368 | WEAK: positive but not distinguishable from zero |
| 14 | BINANCE-CLUSDT | 15m | breakout.vwap_reclaim | 1.000 | 75 | 0.275 | 0.330 | 0.653 | 1.790 | 3.043 | 6.391 | 13.467 | 2.540 | 0.125 | REJECTED: no edge in training |
| 15 | BINANCE-SNDKUSDT | 30m | ict.fvg | 2.000 | 39 | 0.435 | 0.472 | 0.487 | 1.846 | 4.090 | 5.636 | 12.460 | 1.818 | 0.302 | WEAK: positive but not distinguishable from zero |
| 16 | BINANCE-CRWVUSDT | 1h | vsa.no_supply_no_demand | 1.250 | 39 | 0.321 | 0.363 | 0.615 | 1.813 | 3.398 | 6.903 | 14.529 | 1.839 | -0.088 | REJECTED: fails walk-forward |
| 17 | BINANCE-TSLAUSDT | 15m | trend.ema_cross | 3.250 | 34 | 0.535 | 0.663 | 0.382 | 1.862 | 4.027 | 4.151 | 9.310 | 1.569 | 0.264 | REJECTED: fails out of sample |
| 18 | BINANCE-SOLUSDT | 5m | ict.power_of_three | 1.500 | 49 | 0.317 | 0.375 | 0.551 | 1.700 | 3.736 | 2.963 | 5.583 | 1.828 | -0.124 | REJECTED: no edge in training |
| 19 | BINANCE-IRENUSDT | 5m | ict.choch | 3.250 | 30 | 0.661 | 0.717 | 0.400 | 2.099 | 4.011 | 5.684 | 14.091 | 1.747 | -0.124 | REJECTED: fails out of sample |
| 20 | BINANCE-HOODUSDT | 15m | mean_reversion.zscore | 2.000 | 87 | 0.338 | 0.449 | 0.471 | 1.637 | 5.144 | 6.361 | 16.843 | 2.203 | -0.085 | REJECTED: fails out of sample |
| 21 | BINANCE-BTCUSDT | 30m | trend.adx_trend | 2.500 | 59 | 0.413 | 0.550 | 0.441 | 1.722 | 5.116 | 2.848 | 6.378 | 1.930 | -0.091 | REJECTED: no edge in training |
| 22 | BINANCE-NVDAUSDT | 15m | trend.ema_cross | 1.250 | 52 | 0.265 | 0.348 | 0.596 | 1.654 | 3.005 | 6.335 | 12.990 | 1.797 | 0.073 | REJECTED: fails out of sample |
| 23 | BINANCE-BTCUSDT | 30m | trend.sma_cross | 0.500 | 40 | 0.245 | 0.341 | 0.875 | 2.927 | 3.227 | 4.776 | 7.033 | 3.203 | 0.048 | REJECTED: no edge in training |
| 24 | BINANCE-CRWVUSDT | 1h | breakout.vwap_reclaim | 0.500 | 42 | 0.235 | 0.256 | 0.833 | 2.409 | 3.047 | 8.126 | 14.755 | 2.723 | -0.066 | REJECTED: no edge in training |
| 25 | BINANCE-SNDKUSDT | 5m | ict.bos | 2.250 | 66 | 0.444 | 0.496 | 0.455 | 1.818 | 5.861 | 6.906 | 16.028 | 2.270 | 0.098 | REJECTED: fails out of sample |
| 26 | BINANCE-ZECUSDT | 30m | trend.momentum_breakout | 4.250 | 58 | 0.790 | 0.849 | 0.362 | 2.225 | 6.109 | 3.976 | 11.572 | 2.449 | 0.407 | CANDIDATE (fails multiple-testing check) |
| 27 | BINANCE-XAGUSDT | 30m | breakout.volatility | 4.750 | 48 | 0.493 | 0.603 | 0.271 | 1.673 | 5.031 | 3.605 | 9.019 | 1.375 | 0.263 | WEAK: positive but not distinguishable from zero |
| 28 | BINANCE-MUUSDT | 30m | trend.supertrend | 1.250 | 36 | 0.287 | 0.323 | 0.583 | 1.687 | 3.605 | 4.871 | 8.989 | 1.559 | 0.268 | WEAK: positive but not distinguishable from zero |
| 29 | BINANCE-ZECUSDT | 1h | ict.ifvg | 1.500 | 71 | 0.303 | 0.352 | 0.535 | 1.649 | 5.224 | 3.584 | 6.514 | 2.079 | 0.116 | CANDIDATE (fails multiple-testing check) |
| 30 | BINANCE-BABAUSDT | 5m | trend.adx_trend | 2.000 | 109 | 0.342 | 0.560 | 0.495 | 1.678 | 7.010 | 7.502 | 18.313 | 2.617 | 0.022 | REJECTED: fails out of sample |
| 31 | BINANCE-AMDUSDT | 30m | trend.turtle_55 | 1.250 | 41 | 0.294 | 0.326 | 0.585 | 1.708 | 4.003 | 4.878 | 10.708 | 1.705 | 0.256 | WEAK: positive but not distinguishable from zero |
| 32 | BINANCE-AVGOUSDT | 30m | trend.turtle_55 | 1.250 | 40 | 0.254 | 0.304 | 0.575 | 1.596 | 3.002 | 4.093 | 9.688 | 1.467 | 0.297 | REJECTED: fails out of sample |
| 33 | BINANCE-AVGOUSDT | 1h | price_action.breakout_retest | 1.500 | 40 | 0.322 | 0.398 | 0.550 | 1.715 | 4.220 | 5.140 | 9.926 | 1.680 | -0.043 | REJECTED: no edge in training |
| 34 | BINANCE-BABAUSDT | 15m | ict.choch | 2.250 | 32 | 0.379 | 0.449 | 0.438 | 1.678 | 4.010 | 4.176 | 7.270 | 1.348 | 0.366 | REJECTED: no edge in training |
| 35 | BINANCE-TSLAUSDT | 5m | breakout.opening_range | 1.500 | 33 | 0.250 | 0.303 | 0.515 | 1.514 | 2.194 | 2.895 | 4.972 | 1.163 | 0.046 | REJECTED: fails out of sample |
| 36 | BINANCE-TSLAUSDT | 15m | trend.momentum_breakout | 4.500 | 53 | 0.607 | 0.780 | 0.321 | 1.889 | 6.043 | 5.163 | 11.825 | 1.855 | 0.166 | REJECTED: fails out of sample |
| 37 | BINANCE-IRENUSDT | 1h | trend.donchian | 0.500 | 41 | 0.184 | 0.198 | 0.780 | 1.934 | 2.001 | 7.091 | 15.713 | 1.971 | 0.017 | REJECTED: no edge in training |
| 38 | BINANCE-ASTSUSDT | 15m | mean_reversion.keltner | 3.500 | 50 | 0.671 | 0.759 | 0.400 | 2.115 | 6.012 | 6.702 | 21.308 | 2.237 | 0.056 | REJECTED: no edge in training |
| 39 | BINANCE-ASTSUSDT | 30m | breakout.vwap_reclaim | 1.250 | 44 | 0.356 | 0.391 | 0.614 | 1.921 | 5.004 | 6.736 | 14.040 | 2.169 | 0.047 | CANDIDATE (fails multiple-testing check) |
| 40 | BINANCE-BZUSDT | 1h | ict.fvg | 0.500 | 47 | 0.186 | 0.233 | 0.809 | 1.967 | 2.618 | 6.915 | 12.891 | 2.177 | 0.066 | REJECTED: no edge in training |

## Bottom 10

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5958 | BINANCE-COSTUSDT | 5m | ict.ifvg | 4.250 | 118 | -0.616 | -0.440 | 0.093 | 0.323 | 73.116 | -13.280 | -11.082 | -5.457 | -0.473 | REJECTED: no edge in training |
| 5959 | BINANCE-METAUSDT | 30m | mean_reversion.keltner | 5.000 | 51 | -0.805 | -0.742 | 0.039 | 0.167 | 42.845 | -9.972 | -9.645 | -5.666 | -0.359 | REJECTED: no edge in training |
| 5960 | BINANCE-QQQUSDT | 5m | ict.fvg_ce | 4.500 | 280 | -0.591 | -0.414 | 0.104 | 0.372 | 165.354 | -13.029 | -10.824 | -6.510 | -0.432 | REJECTED: no edge in training |
| 5961 | BINANCE-AAPLUSDT | 5m | price_action.breakout_retest | 2.750 | 384 | -0.550 | -0.245 | 0.167 | 0.351 | 211.286 | -14.724 | -11.758 | -9.905 | -0.536 | REJECTED: no edge in training |
| 5962 | BINANCE-SNDKUSDT | 15m | mean_reversion.bollinger | 4.750 | 80 | -0.881 | -0.858 | 0.125 | 0.369 | 79.842 | -3.984 | -3.985 | -1.563 | -0.170 | REJECTED: fails out of sample |
| 5963 | BINANCE-TSLAUSDT | 30m | price_action.pin_bar | 4.750 | 67 | -0.773 | -0.751 | 0.045 | 0.206 | 51.770 | -9.307 | -9.534 | -5.497 | -0.388 | REJECTED: no edge in training |
| 5964 | BINANCE-COSTUSDT | 5m | breakout.volatility | 1.000 | 171 | -0.553 | -0.257 | 0.298 | 0.212 | 94.950 | -24.396 | -15.042 | -10.289 | -0.515 | REJECTED: no edge in training |
| 5965 | BINANCE-XAGUSDT | 30m | ict.turtle_soup | 5.000 | 76 | -0.779 | -0.753 | 0.039 | 0.192 | 59.208 | -10.990 | -10.795 | -6.084 | -0.268 | REJECTED: no edge in training |
| 5966 | BINANCE-SPYUSDT | 5m | ict.fvg_ce | 1.000 | 501 | -0.511 | -0.048 | 0.349 | 0.208 | 256.199 | -20.989 | -14.129 | -14.359 | -0.578 | REJECTED: no edge in training |
| 5967 | BINANCE-MUUSDT | 15m | ict.turtle_soup | 5.000 | 72 | -0.764 | -0.744 | 0.042 | 0.204 | 62.259 | -10.976 | -10.453 | -5.647 | -0.297 | REJECTED: no edge in training |

## By family

| Family | Tests | Positive OOS | Mean OOS exp R | Before costs |
|---|---|---|---|---|
| trend | 976 | 401 | -0.017 | 0.080 |
| fibonacci | 127 | 48 | -0.036 | 0.055 |
| breakout | 623 | 206 | -0.067 | 0.020 |
| vsa | 295 | 76 | -0.089 | 0.048 |
| price_action | 713 | 179 | -0.107 | 0.050 |
| mean_reversion | 889 | 200 | -0.114 | -0.009 |
| ict | 1908 | 481 | -0.116 | 0.016 |
| wyckoff | 171 | 39 | -0.142 | -0.002 |
| smc | 265 | 41 | -0.187 | 0.019 |

## By session (validation + OOS, all setups pooled)

| session | Trades | Exp R |
|---|---|---|
| asia | 385489 | -0.164 |
| late | 131915 | -0.190 |
| london | 379314 | -0.154 |
| new_york | 543132 | -0.117 |

## By regime (validation + OOS, all setups pooled)

| regime | Trades | Exp R |
|---|---|---|
| range_highvol | 325112 | -0.111 |
| range_lowvol | 368644 | -0.194 |
| trend_highvol | 512241 | -0.117 |
| trend_lowvol | 233853 | -0.183 |
