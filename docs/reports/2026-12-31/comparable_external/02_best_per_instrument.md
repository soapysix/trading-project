# Best strategy per instrument

> Data class: **COMPARABLE_EXTERNAL**. **These are NOT Vest prices.** Same underlyings, traded as perpetuals on another venue (see config/data_registry.json); tracking error against Vest is unmeasured. Taker fees and base funding are Vest's published figures; spread (1 bp) and slippage (1 bp per side) are assumptions (config/fees.json, run.json). R is net of costs unless stated.

Top five by the combined rank (net expectancy, profit factor, drawdown), among sufficiently sampled tests. 'Best' means least bad unless the verdict is CANDIDATE.

## BINANCE-AAPLUSDT

123 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 188 | BINANCE-AAPLUSDT | 30m | mean_reversion.rsi | 1.500 | 32 | 0.189 | 0.312 | 0.500 | 1.391 | 4.434 | 2.926 | 5.059 | 0.904 | -0.146 | REJECTED: fails out of sample |
| 383 | BINANCE-AAPLUSDT | 15m | breakout.vwap_reclaim | 2.250 | 30 | 0.160 | 0.317 | 0.400 | 1.264 | 5.298 | 1.777 | 2.737 | 0.597 | -0.198 | REJECTED: no edge in training |
| 676 | BINANCE-AAPLUSDT | 15m | ict.choch | 1.000 | 47 | 0.087 | 0.242 | 0.596 | 1.215 | 7.615 | 1.584 | 2.250 | 0.656 | -0.119 | REJECTED: no edge in training |
| 740 | BINANCE-AAPLUSDT | 5m | ict.silver_bullet | 5.000 | 31 | 0.261 | 0.758 | 0.258 | 1.350 | 9.014 | 1.968 | 4.283 | 0.655 | -0.412 | REJECTED: no edge in training |
| 1420 | BINANCE-AAPLUSDT | 1h | mean_reversion.bollinger | 0.750 | 39 | -0.021 | 0.086 | 0.590 | 0.945 | 6.048 | -0.572 | -0.756 | -0.167 | -0.064 | REJECTED: fails out of sample |

## BINANCE-AMDUSDT

122 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 31 | BINANCE-AMDUSDT | 30m | trend.turtle_55 | 1.250 | 41 | 0.294 | 0.326 | 0.585 | 1.708 | 4.003 | 4.878 | 10.708 | 1.705 | 0.256 | WEAK: positive but not distinguishable from zero |
| 50 | BINANCE-AMDUSDT | 30m | ict.mitigation | 3.250 | 38 | 0.441 | 0.497 | 0.368 | 1.696 | 5.018 | 5.029 | 10.722 | 1.372 | 0.224 | REJECTED: fails out of sample |
| 124 | BINANCE-AMDUSDT | 30m | ict.fvg | 2.250 | 37 | 0.316 | 0.366 | 0.432 | 1.550 | 5.558 | 3.542 | 6.482 | 1.226 | 0.120 | REJECTED: fails out of sample |
| 150 | BINANCE-AMDUSDT | 30m | vsa.no_supply_no_demand | 5.000 | 36 | 0.394 | 0.478 | 0.250 | 1.524 | 6.032 | 2.831 | 6.217 | 0.958 | 0.268 | WEAK: positive but not distinguishable from zero |
| 169 | BINANCE-AMDUSDT | 15m | trend.momentum_breakout | 4.750 | 45 | 0.248 | 0.295 | 0.222 | 1.320 | 5.008 | 2.146 | 4.379 | 0.707 | 0.152 | WEAK: positive but not distinguishable from zero |

## BINANCE-AMZNUSDT

136 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 143 | BINANCE-AMZNUSDT | 30m | fibonacci.retracement | 1.500 | 40 | 0.287 | 0.387 | 0.550 | 1.634 | 6.030 | 3.334 | 6.144 | 1.525 | 0.119 | REJECTED: no edge in training |
| 184 | BINANCE-AMZNUSDT | 30m | trend.turtle_55 | 1.750 | 41 | 0.207 | 0.287 | 0.463 | 1.375 | 5.017 | 2.853 | 4.994 | 0.984 | -0.060 | REJECTED: fails out of sample |
| 234 | BINANCE-AMZNUSDT | 30m | trend.donchian | 3.750 | 49 | 0.260 | 0.364 | 0.286 | 1.356 | 6.604 | 1.978 | 4.066 | 0.887 | -0.014 | REJECTED: fails out of sample |
| 236 | BINANCE-AMZNUSDT | 1h | mean_reversion.ma_reversion | 1.500 | 37 | 0.157 | 0.241 | 0.486 | 1.304 | 4.031 | 1.732 | 2.841 | 0.788 | 0.097 | REJECTED: fails out of sample |
| 258 | BINANCE-AMZNUSDT | 5m | breakout.asian_range | 4.500 | 46 | 0.372 | 0.524 | 0.283 | 1.515 | 8.040 | 2.820 | 6.245 | 1.109 | 0.102 | REJECTED: fails out of sample |

## BINANCE-ASTSUSDT

109 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | BINANCE-ASTSUSDT | 30m | ict.turtle_soup | 1.250 | 32 | 0.352 | 0.431 | 0.625 | 1.937 | 2.002 | 5.609 | 10.344 | 1.868 | 0.118 | REJECTED: no edge in training |
| 38 | BINANCE-ASTSUSDT | 15m | mean_reversion.keltner | 3.500 | 50 | 0.671 | 0.759 | 0.400 | 2.115 | 6.012 | 6.702 | 21.308 | 2.237 | 0.056 | REJECTED: no edge in training |
| 39 | BINANCE-ASTSUSDT | 30m | breakout.vwap_reclaim | 1.250 | 44 | 0.356 | 0.391 | 0.614 | 1.921 | 5.004 | 6.736 | 14.040 | 2.169 | 0.047 | CANDIDATE (fails multiple-testing check) |
| 48 | BINANCE-ASTSUSDT | 30m | mean_reversion.ma_reversion | 1.250 | 64 | 0.238 | 0.278 | 0.562 | 1.543 | 3.950 | 5.452 | 9.899 | 1.727 | -0.004 | REJECTED: no edge in training |
| 78 | BINANCE-ASTSUSDT | 15m | mean_reversion.rsi | 1.750 | 58 | 0.263 | 0.315 | 0.483 | 1.507 | 5.301 | 5.099 | 9.530 | 1.497 | 0.094 | REJECTED: fails out of sample |

## BINANCE-AVGOUSDT

124 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 32 | BINANCE-AVGOUSDT | 30m | trend.turtle_55 | 1.250 | 40 | 0.254 | 0.304 | 0.575 | 1.596 | 3.002 | 4.093 | 9.688 | 1.467 | 0.297 | REJECTED: fails out of sample |
| 33 | BINANCE-AVGOUSDT | 1h | price_action.breakout_retest | 1.500 | 40 | 0.322 | 0.398 | 0.550 | 1.715 | 4.220 | 5.140 | 9.926 | 1.680 | -0.043 | REJECTED: no edge in training |
| 49 | BINANCE-AVGOUSDT | 5m | ict.choch | 3.250 | 76 | 0.432 | 0.544 | 0.355 | 1.669 | 7.014 | 5.779 | 13.450 | 1.936 | 0.087 | WEAK: positive but not distinguishable from zero |
| 51 | BINANCE-AVGOUSDT | 1h | breakout.asian_range | 1.250 | 30 | 0.242 | 0.289 | 0.567 | 1.556 | 3.010 | 3.289 | 5.444 | 1.196 | -0.053 | REJECTED: no edge in training |
| 60 | BINANCE-AVGOUSDT | 15m | ict.fvg | 4.750 | 44 | 0.618 | 0.733 | 0.295 | 1.873 | 6.013 | 4.837 | 12.369 | 1.617 | 0.229 | REJECTED: no edge in training |

## BINANCE-BABAUSDT

115 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 30 | BINANCE-BABAUSDT | 5m | trend.adx_trend | 2.000 | 109 | 0.342 | 0.560 | 0.495 | 1.678 | 7.010 | 7.502 | 18.313 | 2.617 | 0.022 | REJECTED: fails out of sample |
| 34 | BINANCE-BABAUSDT | 15m | ict.choch | 2.250 | 32 | 0.379 | 0.449 | 0.438 | 1.678 | 4.010 | 4.176 | 7.270 | 1.348 | 0.366 | REJECTED: no edge in training |
| 176 | BINANCE-BABAUSDT | 15m | ict.mss | 0.750 | 51 | 0.126 | 0.199 | 0.667 | 1.387 | 3.370 | 3.771 | 6.335 | 1.137 | -0.062 | REJECTED: no edge in training |
| 254 | BINANCE-BABAUSDT | 30m | mean_reversion.keltner | 3.250 | 52 | 0.324 | 0.442 | 0.346 | 1.488 | 8.152 | 3.799 | 7.180 | 1.230 | -0.106 | REJECTED: fails out of sample |
| 266 | BINANCE-BABAUSDT | 30m | price_action.engulfing | 1.250 | 44 | 0.223 | 0.346 | 0.591 | 1.544 | 7.182 | 3.197 | 5.159 | 1.416 | -0.219 | REJECTED: no edge in training |

## BINANCE-BTCUSDT

212 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 21 | BINANCE-BTCUSDT | 30m | trend.adx_trend | 2.500 | 59 | 0.413 | 0.550 | 0.441 | 1.722 | 5.116 | 2.848 | 6.378 | 1.930 | -0.091 | REJECTED: no edge in training |
| 23 | BINANCE-BTCUSDT | 30m | trend.sma_cross | 0.500 | 40 | 0.245 | 0.341 | 0.875 | 2.927 | 3.227 | 4.776 | 7.033 | 3.203 | 0.048 | REJECTED: no edge in training |
| 57 | BINANCE-BTCUSDT | 4h | ict.power_of_three | 0.500 | 41 | 0.163 | 0.219 | 0.805 | 1.830 | 2.019 | 2.873 | 3.830 | 1.787 | -0.033 | REJECTED: no edge in training |
| 262 | BINANCE-BTCUSDT | 1h | breakout.volatility | 5.000 | 67 | 0.388 | 0.574 | 0.254 | 1.508 | 9.803 | 2.064 | 5.110 | 1.301 | 0.176 | WEAK: positive but not distinguishable from zero |
| 263 | BINANCE-BTCUSDT | 30m | breakout.volatility | 5.000 | 113 | 0.268 | 0.511 | 0.239 | 1.347 | 10.732 | 2.060 | 5.063 | 1.234 | -0.088 | REJECTED: fails out of sample |

## BINANCE-BZUSDT

131 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 40 | BINANCE-BZUSDT | 1h | ict.fvg | 0.500 | 47 | 0.186 | 0.233 | 0.809 | 1.967 | 2.618 | 6.915 | 12.891 | 2.177 | 0.066 | REJECTED: no edge in training |
| 43 | BINANCE-BZUSDT | 15m | ict.choch | 0.750 | 48 | 0.212 | 0.260 | 0.708 | 1.727 | 3.281 | 5.057 | 8.779 | 1.868 | -0.138 | REJECTED: no edge in training |
| 74 | BINANCE-BZUSDT | 30m | price_action.breakout_retest | 5.000 | 52 | 0.671 | 0.813 | 0.308 | 1.963 | 7.019 | 5.947 | 16.505 | 1.848 | -0.010 | REJECTED: fails out of sample |
| 118 | BINANCE-BZUSDT | 1h | price_action.breakout_retest | 3.500 | 35 | 0.403 | 0.494 | 0.343 | 1.610 | 5.708 | 3.106 | 6.737 | 1.172 | -0.132 | REJECTED: fails out of sample |
| 191 | BINANCE-BZUSDT | 30m | ict.ifvg | 1.500 | 46 | 0.203 | 0.286 | 0.500 | 1.405 | 5.592 | 3.360 | 5.629 | 1.129 | 0.075 | WEAK: positive but not distinguishable from zero |

## BINANCE-CLUSDT

130 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 14 | BINANCE-CLUSDT | 15m | breakout.vwap_reclaim | 1.000 | 75 | 0.275 | 0.330 | 0.653 | 1.790 | 3.043 | 6.391 | 13.467 | 2.540 | 0.125 | REJECTED: no edge in training |
| 84 | BINANCE-CLUSDT | 1h | breakout.vwap_reclaim | 0.500 | 54 | 0.143 | 0.183 | 0.778 | 1.644 | 2.562 | 4.649 | 6.894 | 1.705 | -0.073 | REJECTED: no edge in training |
| 177 | BINANCE-CLUSDT | 1h | mean_reversion.keltner | 1.000 | 36 | 0.192 | 0.243 | 0.611 | 1.493 | 5.017 | 3.610 | 5.680 | 1.194 | 0.069 | REJECTED: no edge in training |
| 227 | BINANCE-CLUSDT | 15m | trend.ema_cross | 0.500 | 60 | 0.094 | 0.149 | 0.750 | 1.375 | 3.141 | 3.708 | 5.766 | 1.139 | -0.070 | REJECTED: no edge in training |
| 233 | BINANCE-CLUSDT | 30m | trend.supertrend | 1.250 | 48 | 0.142 | 0.183 | 0.521 | 1.291 | 3.823 | 2.789 | 4.550 | 0.875 | -0.102 | REJECTED: fails out of sample |

## BINANCE-COINUSDT

140 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 41 | BINANCE-COINUSDT | 15m | mean_reversion.zscore | 4.750 | 36 | 0.568 | 0.665 | 0.306 | 1.816 | 5.010 | 3.155 | 8.159 | 1.366 | -0.048 | REJECTED: fails out of sample |
| 42 | BINANCE-COINUSDT | 1h | trend.pullback | 2.500 | 31 | 0.544 | 0.608 | 0.452 | 2.005 | 4.739 | 5.446 | 11.047 | 1.765 | -0.241 | REJECTED: no edge in training |
| 180 | BINANCE-COINUSDT | 15m | trend.supertrend | 4.750 | 35 | 0.348 | 0.409 | 0.257 | 1.467 | 6.043 | 2.297 | 4.611 | 0.867 | -0.095 | REJECTED: fails out of sample |
| 341 | BINANCE-COINUSDT | 15m | ict.choch | 3.250 | 30 | 0.230 | 0.293 | 0.300 | 1.328 | 5.899 | 1.827 | 3.461 | 0.658 | -0.048 | REJECTED: fails out of sample |
| 435 | BINANCE-COINUSDT | 30m | mean_reversion.zscore | 3.250 | 53 | 0.228 | 0.284 | 0.302 | 1.326 | 8.753 | 2.244 | 4.121 | 0.877 | 0.007 | REJECTED: fails out of sample |

## BINANCE-COPPERUSDT

138 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 55 | BINANCE-COPPERUSDT | 30m | trend.momentum_breakout | 1.250 | 40 | 0.302 | 0.385 | 0.600 | 1.752 | 4.676 | 4.048 | 8.421 | 1.768 | -0.110 | REJECTED: fails out of sample |
| 83 | BINANCE-COPPERUSDT | 30m | trend.supertrend | 1.500 | 40 | 0.258 | 0.352 | 0.525 | 1.542 | 4.572 | 3.946 | 6.340 | 1.344 | -0.086 | REJECTED: no edge in training |
| 91 | BINANCE-COPPERUSDT | 30m | price_action.breakout_retest | 2.750 | 75 | 0.402 | 0.622 | 0.413 | 1.681 | 8.036 | 5.126 | 12.801 | 2.037 | -0.159 | REJECTED: fails out of sample |
| 105 | BINANCE-COPPERUSDT | 5m | breakout.asian_range | 1.250 | 30 | 0.305 | 0.380 | 0.600 | 1.757 | 5.031 | 3.561 | 5.569 | 1.532 | 0.512 | WEAK: positive but not distinguishable from zero |
| 219 | BINANCE-COPPERUSDT | 5m | wyckoff.sos_sow | 0.750 | 44 | 0.131 | 0.244 | 0.682 | 1.411 | 4.561 | 2.819 | 4.465 | 1.109 | 0.330 | REJECTED: no edge in training |

## BINANCE-COSTUSDT

83 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 155 | BINANCE-COSTUSDT | 5m | ict.fvg_ce | 3.500 | 73 | 0.336 | 0.932 | 0.370 | 1.541 | 8.533 | 4.557 | 9.170 | 1.624 | -0.428 | REJECTED: no edge in training |
| 445 | BINANCE-COSTUSDT | 15m | vsa.no_supply_no_demand | 4.500 | 33 | 0.243 | 0.736 | 0.273 | 1.344 | 7.249 | 2.373 | 4.127 | 0.679 | -0.037 | REJECTED: no edge in training |
| 927 | BINANCE-COSTUSDT | 1h | mean_reversion.bollinger | 0.500 | 33 | 0.004 | 0.133 | 0.727 | 1.013 | 3.408 | 0.116 | 0.148 | 0.032 | 0.010 | REJECTED: no edge in training |
| 1349 | BINANCE-COSTUSDT | 30m | mean_reversion.zscore | 0.500 | 38 | -0.028 | 0.112 | 0.711 | 0.903 | 3.492 | -0.857 | -1.052 | -0.274 | -0.322 | REJECTED: no edge in training |
| 1459 | BINANCE-COSTUSDT | 5m | ict.mitigation | 3.250 | 76 | -0.013 | 0.617 | 0.289 | 0.981 | 10.226 | -0.317 | -0.418 | -0.074 | -0.316 | REJECTED: no edge in training |

## BINANCE-CRWVUSDT

108 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 8 | BINANCE-CRWVUSDT | 15m | breakout.asian_range | 1.500 | 30 | 0.396 | 0.425 | 0.567 | 1.913 | 3.003 | 5.919 | 11.752 | 1.745 | 0.037 | REJECTED: no edge in training |
| 16 | BINANCE-CRWVUSDT | 1h | vsa.no_supply_no_demand | 1.250 | 39 | 0.321 | 0.363 | 0.615 | 1.813 | 3.398 | 6.903 | 14.529 | 1.839 | -0.088 | REJECTED: fails walk-forward |
| 24 | BINANCE-CRWVUSDT | 1h | breakout.vwap_reclaim | 0.500 | 42 | 0.235 | 0.256 | 0.833 | 2.409 | 3.047 | 8.126 | 14.755 | 2.723 | -0.066 | REJECTED: no edge in training |
| 133 | BINANCE-CRWVUSDT | 1h | mean_reversion.bollinger | 0.500 | 38 | 0.130 | 0.151 | 0.763 | 1.546 | 3.002 | 4.132 | 6.426 | 1.251 | 0.147 | REJECTED: no edge in training |
| 135 | BINANCE-CRWVUSDT | 30m | trend.supertrend | 1.000 | 40 | 0.218 | 0.242 | 0.625 | 1.580 | 5.065 | 4.721 | 7.663 | 1.433 | -0.244 | REJECTED: no edge in training |

## BINANCE-ETHUSDT

215 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 131 | BINANCE-ETHUSDT | 4h | price_action.inside_bar | 0.750 | 32 | 0.163 | 0.213 | 0.688 | 1.512 | 3.405 | 1.727 | 2.625 | 1.139 | 0.489 | REJECTED: fails out of sample |
| 152 | BINANCE-ETHUSDT | 30m | wyckoff.sos_sow | 0.500 | 31 | 0.123 | 0.176 | 0.774 | 1.540 | 3.034 | 1.845 | 2.602 | 1.101 | 0.417 | REJECTED: no edge in training |
| 168 | BINANCE-ETHUSDT | 4h | mean_reversion.bollinger | 0.750 | 45 | 0.129 | 0.178 | 0.667 | 1.381 | 3.026 | 1.787 | 2.580 | 1.058 | -0.088 | REJECTED: no edge in training |
| 192 | BINANCE-ETHUSDT | 4h | vsa.no_supply_no_demand | 1.000 | 47 | 0.167 | 0.225 | 0.596 | 1.427 | 5.280 | 1.930 | 2.850 | 1.197 | 0.049 | REJECTED: no edge in training |
| 235 | BINANCE-ETHUSDT | 15m | mean_reversion.keltner | 3.750 | 174 | 0.218 | 0.326 | 0.276 | 1.296 | 10.606 | 2.741 | 5.057 | 1.428 | -0.071 | REJECTED: no edge in training |

## BINANCE-EWYUSDT

130 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 58 | BINANCE-EWYUSDT | 15m | price_action.inside_bar | 3.500 | 58 | 0.326 | 0.420 | 0.310 | 1.468 | 5.016 | 3.569 | 7.918 | 1.235 | 0.083 | REJECTED: fails out of sample |
| 59 | BINANCE-EWYUSDT | 5m | breakout.asian_range | 0.500 | 34 | 0.164 | 0.203 | 0.794 | 1.793 | 1.600 | 3.968 | 5.810 | 1.583 | 0.126 | WEAK: positive but not distinguishable from zero |
| 76 | BINANCE-EWYUSDT | 1h | trend.turtle_55 | 0.500 | 37 | 0.152 | 0.184 | 0.784 | 1.700 | 2.564 | 3.763 | 6.571 | 1.502 | 0.315 | REJECTED: no edge in training |
| 87 | BINANCE-EWYUSDT | 30m | fibonacci.retracement | 1.250 | 48 | 0.232 | 0.279 | 0.562 | 1.528 | 4.609 | 4.525 | 7.654 | 1.460 | 0.023 | REJECTED: fails out of sample |
| 117 | BINANCE-EWYUSDT | 15m | fibonacci.retracement | 5.000 | 38 | 0.480 | 0.596 | 0.263 | 1.633 | 6.068 | 2.928 | 6.452 | 1.154 | -0.069 | REJECTED: fails out of sample |

## BINANCE-GOOGLUSDT

110 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 229 | BINANCE-GOOGLUSDT | 30m | vsa.no_supply_no_demand | 4.000 | 31 | 0.810 | 1.101 | 0.419 | 2.319 | 7.028 | 5.801 | 16.992 | 1.989 | 0.052 | REJECTED: no edge in training |
| 314 | BINANCE-GOOGLUSDT | 15m | trend.donchian | 4.250 | 35 | 0.403 | 0.554 | 0.286 | 1.567 | 7.748 | 4.213 | 8.371 | 1.057 | 0.029 | REJECTED: fails out of sample |
| 697 | BINANCE-GOOGLUSDT | 30m | trend.donchian | 1.750 | 56 | 0.140 | 0.212 | 0.429 | 1.249 | 9.753 | 2.090 | 3.799 | 0.796 | 0.078 | REJECTED: no edge in training |
| 771 | BINANCE-GOOGLUSDT | 15m | price_action.inside_bar | 1.750 | 91 | 0.082 | 0.226 | 0.429 | 1.144 | 10.487 | 1.765 | 3.047 | 0.621 | -0.268 | REJECTED: no edge in training |
| 869 | BINANCE-GOOGLUSDT | 5m | price_action.double_bottom | 4.500 | 30 | 0.282 | 0.649 | 0.300 | 1.401 | 10.072 | 2.094 | 3.728 | 0.736 | -0.135 | REJECTED: no edge in training |

## BINANCE-HIMSUSDT

95 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 47 | BINANCE-HIMSUSDT | 15m | price_action.inside_bar | 1.250 | 37 | 0.238 | 0.292 | 0.568 | 1.549 | 3.054 | 5.059 | 8.649 | 1.318 | -0.109 | REJECTED: no edge in training |
| 97 | BINANCE-HIMSUSDT | 5m | trend.donchian | 3.250 | 98 | 0.378 | 0.512 | 0.347 | 1.577 | 9.021 | 6.014 | 12.863 | 1.962 | -0.031 | REJECTED: no edge in training |
| 198 | BINANCE-HIMSUSDT | 15m | ict.ote | 3.250 | 38 | 0.282 | 0.368 | 0.316 | 1.412 | 6.008 | 3.418 | 6.492 | 0.908 | 0.064 | REJECTED: no edge in training |
| 265 | BINANCE-HIMSUSDT | 15m | fibonacci.retracement | 0.500 | 75 | 0.095 | 0.161 | 0.760 | 1.394 | 5.620 | 3.991 | 6.149 | 1.320 | 0.057 | REJECTED: no edge in training |
| 268 | BINANCE-HIMSUSDT | 5m | trend.sma_cross | 0.500 | 38 | 0.087 | 0.236 | 0.789 | 1.415 | 4.001 | 2.495 | 3.357 | 0.935 | -0.135 | REJECTED: no edge in training |

## BINANCE-HOODUSDT

130 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 11 | BINANCE-HOODUSDT | 1h | trend.pullback | 1.250 | 45 | 0.304 | 0.370 | 0.600 | 1.759 | 3.005 | 4.124 | 7.125 | 1.890 | 0.093 | REJECTED: no edge in training |
| 20 | BINANCE-HOODUSDT | 15m | mean_reversion.zscore | 2.000 | 87 | 0.338 | 0.449 | 0.471 | 1.637 | 5.144 | 6.361 | 16.843 | 2.203 | -0.085 | REJECTED: fails out of sample |
| 68 | BINANCE-HOODUSDT | 15m | ict.fvg_ce | 5.000 | 57 | 0.589 | 0.797 | 0.298 | 1.836 | 7.007 | 4.883 | 11.144 | 1.780 | -0.063 | REJECTED: fails walk-forward |
| 77 | BINANCE-HOODUSDT | 1h | mean_reversion.keltner | 2.000 | 37 | 0.327 | 0.370 | 0.459 | 1.581 | 5.026 | 3.748 | 6.213 | 1.318 | 0.061 | WEAK: positive but not distinguishable from zero |
| 120 | BINANCE-HOODUSDT | 30m | ict.mss | 0.500 | 34 | 0.128 | 0.155 | 0.765 | 1.543 | 2.048 | 3.506 | 5.265 | 1.172 | -0.221 | REJECTED: fails out of sample |

## BINANCE-HYPEUSDT

197 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | BINANCE-HYPEUSDT | 1h | price_action.double_bottom | 1.000 | 34 | 0.560 | 0.597 | 0.794 | 3.696 | 2.007 | 6.784 | 15.612 | 4.027 | 0.330 | REJECTED: fails out of sample |
| 115 | BINANCE-HYPEUSDT | 30m | ict.model_2022 | 0.500 | 64 | 0.129 | 0.156 | 0.766 | 1.550 | 2.668 | 3.015 | 4.118 | 1.638 | -0.211 | REJECTED: fails out of sample |
| 156 | BINANCE-HYPEUSDT | 15m | ict.power_of_three | 0.750 | 39 | 0.139 | 0.172 | 0.667 | 1.413 | 3.020 | 1.867 | 2.773 | 1.053 | -0.046 | REJECTED: fails out of sample |
| 161 | BINANCE-HYPEUSDT | 30m | breakout.vwap_reclaim | 1.250 | 149 | 0.169 | 0.222 | 0.537 | 1.362 | 7.007 | 3.406 | 5.577 | 1.881 | 0.017 | WEAK: positive but not distinguishable from zero |
| 300 | BINANCE-HYPEUSDT | 1h | ict.choch | 1.250 | 41 | 0.181 | 0.215 | 0.537 | 1.385 | 6.354 | 1.850 | 2.997 | 1.031 | 0.182 | WEAK: positive but not distinguishable from zero |

## BINANCE-INTCUSDT

139 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 61 | BINANCE-INTCUSDT | 1h | trend.donchian | 1.500 | 41 | 0.283 | 0.312 | 0.512 | 1.608 | 4.556 | 3.960 | 6.678 | 1.473 | 0.070 | WEAK: positive but not distinguishable from zero |
| 63 | BINANCE-INTCUSDT | 15m | breakout.asian_range | 2.500 | 43 | 0.345 | 0.400 | 0.395 | 1.568 | 5.154 | 3.356 | 6.718 | 1.340 | 0.493 | WEAK: positive but not distinguishable from zero |
| 89 | BINANCE-INTCUSDT | 1h | ict.mitigation | 1.000 | 47 | 0.201 | 0.233 | 0.617 | 1.523 | 4.002 | 3.334 | 5.052 | 1.434 | -0.019 | REJECTED: fails out of sample |
| 112 | BINANCE-INTCUSDT | 30m | ict.bos | 0.750 | 35 | 0.167 | 0.188 | 0.686 | 1.530 | 3.269 | 2.571 | 4.460 | 1.219 | -0.216 | REJECTED: no edge in training |
| 148 | BINANCE-INTCUSDT | 30m | price_action.inside_bar | 2.750 | 35 | 0.279 | 0.331 | 0.371 | 1.442 | 5.158 | 2.852 | 5.651 | 0.944 | -0.039 | REJECTED: fails walk-forward |

## BINANCE-IRENUSDT

107 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 19 | BINANCE-IRENUSDT | 5m | ict.choch | 3.250 | 30 | 0.661 | 0.717 | 0.400 | 2.099 | 4.011 | 5.684 | 14.091 | 1.747 | -0.124 | REJECTED: fails out of sample |
| 37 | BINANCE-IRENUSDT | 1h | trend.donchian | 0.500 | 41 | 0.184 | 0.198 | 0.780 | 1.934 | 2.001 | 7.091 | 15.713 | 1.971 | 0.017 | REJECTED: no edge in training |
| 64 | BINANCE-IRENUSDT | 30m | trend.turtle_55 | 0.500 | 43 | 0.167 | 0.188 | 0.791 | 1.783 | 3.002 | 5.772 | 12.499 | 1.772 | 0.322 | REJECTED: no edge in training |
| 66 | BINANCE-IRENUSDT | 15m | ict.mss | 0.500 | 34 | 0.158 | 0.180 | 0.765 | 1.757 | 2.004 | 5.158 | 9.067 | 1.518 | -0.104 | REJECTED: no edge in training |
| 69 | BINANCE-IRENUSDT | 15m | trend.donchian | 4.250 | 31 | 0.502 | 0.533 | 0.290 | 1.706 | 5.011 | 4.313 | 9.177 | 1.169 | 0.056 | WEAK: positive but not distinguishable from zero |

## BINANCE-IWMUSDT

90 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 56 | BINANCE-IWMUSDT | 1h | trend.pullback | 0.500 | 36 | 0.161 | 0.335 | 0.833 | 2.133 | 1.240 | 6.123 | 12.022 | 1.990 | -0.089 | REJECTED: no edge in training |
| 523 | BINANCE-IWMUSDT | 1h | ict.liquidity_sweep | 1.000 | 33 | 0.074 | 0.233 | 0.576 | 1.185 | 4.556 | 1.691 | 2.529 | 0.471 | -0.118 | REJECTED: no edge in training |
| 536 | BINANCE-IWMUSDT | 5m | ict.mss | 4.500 | 51 | 0.128 | 0.402 | 0.255 | 1.168 | 7.037 | 1.780 | 2.974 | 0.446 | -0.005 | REJECTED: no edge in training |
| 712 | BINANCE-IWMUSDT | 15m | ict.mss | 0.500 | 39 | 0.028 | 0.158 | 0.744 | 1.107 | 4.157 | 0.749 | 0.958 | 0.280 | -0.233 | REJECTED: no edge in training |
| 1190 | BINANCE-IWMUSDT | 5m | price_action.pin_bar | 5.000 | 98 | 0.136 | 0.706 | 0.245 | 1.176 | 17.611 | 1.943 | 3.061 | 0.651 | -0.345 | REJECTED: no edge in training |

## BINANCE-LLYUSDT

92 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 99 | BINANCE-LLYUSDT | 30m | vsa.no_supply_no_demand | 5.000 | 38 | 0.517 | 0.856 | 0.289 | 1.722 | 6.049 | 3.916 | 9.323 | 1.311 | -0.193 | REJECTED: fails out of sample |
| 257 | BINANCE-LLYUSDT | 15m | vsa.stopping_volume | 1.250 | 43 | 0.121 | 0.274 | 0.535 | 1.269 | 3.243 | 2.628 | 4.624 | 0.764 | -0.057 | REJECTED: no edge in training |
| 360 | BINANCE-LLYUSDT | 15m | smc.inducement | 4.250 | 34 | 0.205 | 0.534 | 0.265 | 1.287 | 6.020 | 2.199 | 3.789 | 0.596 | -0.197 | REJECTED: fails out of sample |
| 660 | BINANCE-LLYUSDT | 30m | price_action.inside_bar | 1.000 | 38 | 0.052 | 0.148 | 0.553 | 1.119 | 4.712 | 1.225 | 1.739 | 0.341 | -0.046 | REJECTED: no edge in training |
| 681 | BINANCE-LLYUSDT | 15m | ict.liquidity_sweep | 3.500 | 70 | 0.110 | 0.387 | 0.286 | 1.153 | 9.053 | 1.720 | 2.831 | 0.513 | 0.077 | REJECTED: no edge in training |

## BINANCE-METAUSDT

121 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 114 | BINANCE-METAUSDT | 30m | ict.mitigation | 1.500 | 39 | 0.217 | 0.310 | 0.513 | 1.444 | 4.015 | 3.216 | 6.139 | 1.125 | -0.020 | REJECTED: no edge in training |
| 210 | BINANCE-METAUSDT | 30m | trend.momentum_breakout | 2.500 | 30 | 0.228 | 0.306 | 0.367 | 1.359 | 4.723 | 2.744 | 4.534 | 0.759 | -0.153 | REJECTED: no edge in training |
| 334 | BINANCE-METAUSDT | 30m | mean_reversion.bollinger | 2.750 | 40 | 0.271 | 0.384 | 0.375 | 1.432 | 7.602 | 2.655 | 4.636 | 1.007 | 0.011 | REJECTED: fails out of sample |
| 343 | BINANCE-METAUSDT | 30m | ict.ifvg | 1.750 | 42 | 0.108 | 0.211 | 0.429 | 1.188 | 3.416 | 1.508 | 2.379 | 0.537 | -0.138 | REJECTED: fails out of sample |
| 384 | BINANCE-METAUSDT | 15m | ict.fvg | 1.750 | 99 | 0.112 | 0.287 | 0.444 | 1.200 | 7.020 | 3.359 | 5.128 | 0.882 | -0.108 | REJECTED: no edge in training |

## BINANCE-MSFTUSDT

113 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 54 | BINANCE-MSFTUSDT | 30m | trend.momentum_breakout | 1.750 | 32 | 0.304 | 0.406 | 0.500 | 1.607 | 4.023 | 3.747 | 7.302 | 1.295 | 0.447 | REJECTED: fails out of sample |
| 106 | BINANCE-MSFTUSDT | 30m | breakout.volatility | 1.750 | 48 | 0.244 | 0.442 | 0.500 | 1.487 | 5.005 | 4.169 | 7.843 | 1.337 | -0.069 | REJECTED: fails out of sample |
| 109 | BINANCE-MSFTUSDT | 5m | mean_reversion.vwap | 5.000 | 69 | 0.350 | 0.644 | 0.261 | 1.471 | 7.101 | 5.407 | 14.462 | 1.257 | -0.184 | REJECTED: no edge in training |
| 125 | BINANCE-MSFTUSDT | 30m | trend.supertrend | 0.750 | 46 | 0.152 | 0.240 | 0.696 | 1.490 | 3.331 | 4.321 | 7.136 | 1.313 | -0.069 | REJECTED: fails out of sample |
| 189 | BINANCE-MSFTUSDT | 30m | price_action.inside_bar | 1.750 | 33 | 0.183 | 0.278 | 0.455 | 1.332 | 4.027 | 2.588 | 4.653 | 0.792 | -0.032 | REJECTED: no edge in training |

## BINANCE-MSTRUSDT

138 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 121 | BINANCE-MSTRUSDT | 1h | trend.pullback | 2.500 | 38 | 0.518 | 0.581 | 0.447 | 1.929 | 6.382 | 5.033 | 11.354 | 1.854 | -0.085 | REJECTED: no edge in training |
| 247 | BINANCE-MSTRUSDT | 30m | trend.pullback | 3.250 | 69 | 0.295 | 0.373 | 0.319 | 1.429 | 8.874 | 3.664 | 7.016 | 1.275 | -0.115 | REJECTED: no edge in training |
| 369 | BINANCE-MSTRUSDT | 30m | ict.mitigation | 3.500 | 54 | 0.277 | 0.342 | 0.296 | 1.386 | 9.052 | 2.704 | 5.134 | 1.007 | -0.105 | REJECTED: fails out of sample |
| 401 | BINANCE-MSTRUSDT | 15m | fibonacci.retracement | 4.250 | 38 | 0.489 | 0.553 | 0.289 | 1.700 | 9.045 | 3.083 | 7.810 | 1.289 | 0.175 | REJECTED: fails out of sample |
| 418 | BINANCE-MSTRUSDT | 30m | ict.bos | 0.500 | 39 | 0.056 | 0.075 | 0.718 | 1.198 | 2.754 | 1.348 | 1.768 | 0.518 | 0.120 | REJECTED: no edge in training |

## BINANCE-MUUSDT

127 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 28 | BINANCE-MUUSDT | 30m | trend.supertrend | 1.250 | 36 | 0.287 | 0.323 | 0.583 | 1.687 | 3.605 | 4.871 | 8.989 | 1.559 | 0.268 | WEAK: positive but not distinguishable from zero |
| 88 | BINANCE-MUUSDT | 30m | ict.fvg_ce | 2.750 | 35 | 0.275 | 0.362 | 0.371 | 1.437 | 4.018 | 2.809 | 5.662 | 0.947 | -0.059 | REJECTED: fails walk-forward |
| 108 | BINANCE-MUUSDT | 15m | ict.bos | 1.250 | 41 | 0.204 | 0.238 | 0.561 | 1.459 | 3.931 | 3.503 | 5.774 | 1.183 | 0.881 | WEAK: positive but not distinguishable from zero |
| 113 | BINANCE-MUUSDT | 30m | ict.fvg | 2.250 | 50 | 0.415 | 0.486 | 0.460 | 1.767 | 7.006 | 3.872 | 7.085 | 1.874 | 0.170 | REJECTED: fails out of sample |
| 205 | BINANCE-MUUSDT | 15m | breakout.volatility | 3.500 | 58 | 0.266 | 0.343 | 0.293 | 1.375 | 7.109 | 3.078 | 6.396 | 1.019 | -0.032 | REJECTED: fails out of sample |

## BINANCE-NATGASUSDT

135 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | BINANCE-NATGASUSDT | 1h | trend.donchian | 1.250 | 38 | 0.377 | 0.410 | 0.632 | 2.021 | 3.011 | 5.603 | 11.263 | 2.159 | 0.127 | REJECTED: fails out of sample |
| 12 | BINANCE-NATGASUSDT | 30m | ict.order_block | 2.000 | 31 | 0.371 | 0.521 | 0.484 | 1.718 | 3.011 | 3.617 | 7.627 | 1.431 | 0.101 | REJECTED: no edge in training |
| 52 | BINANCE-NATGASUSDT | 15m | trend.donchian | 3.250 | 48 | 0.536 | 0.603 | 0.375 | 1.832 | 6.016 | 6.132 | 12.979 | 1.813 | -0.045 | REJECTED: fails out of sample |
| 82 | BINANCE-NATGASUSDT | 5m | breakout.prev_day_sweep | 1.000 | 37 | 0.175 | 0.412 | 0.649 | 1.498 | 2.460 | 3.043 | 4.722 | 1.211 | -0.018 | REJECTED: no edge in training |
| 130 | BINANCE-NATGASUSDT | 30m | breakout.asian_range | 1.000 | 41 | 0.236 | 0.292 | 0.634 | 1.643 | 5.360 | 4.153 | 6.774 | 1.586 | -0.144 | REJECTED: no edge in training |

## BINANCE-NBISUSDT

110 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6 | BINANCE-NBISUSDT | 15m | trend.turtle_55 | 2.750 | 40 | 0.660 | 0.699 | 0.450 | 2.198 | 4.008 | 7.257 | 16.127 | 2.244 | 0.338 | CANDIDATE (fails multiple-testing check) |
| 13 | BINANCE-NBISUSDT | 5m | ict.mss | 2.750 | 48 | 0.450 | 0.499 | 0.396 | 1.744 | 4.338 | 6.760 | 17.496 | 1.720 | 0.368 | WEAK: positive but not distinguishable from zero |
| 93 | BINANCE-NBISUSDT | 30m | trend.pullback | 1.000 | 78 | 0.220 | 0.257 | 0.628 | 1.592 | 6.319 | 5.728 | 10.128 | 2.050 | 0.157 | REJECTED: no edge in training |
| 128 | BINANCE-NBISUSDT | 15m | ict.bos | 0.500 | 43 | 0.129 | 0.150 | 0.767 | 1.556 | 3.092 | 4.184 | 6.939 | 1.345 | -0.086 | REJECTED: fails walk-forward |
| 139 | BINANCE-NBISUSDT | 5m | trend.momentum_breakout | 2.500 | 99 | 0.271 | 0.330 | 0.384 | 1.429 | 8.005 | 5.651 | 10.614 | 1.619 | -0.126 | REJECTED: no edge in training |

## BINANCE-NFLXUSDT

88 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 151 | BINANCE-NFLXUSDT | 15m | ict.turtle_soup | 5.000 | 50 | 0.297 | 0.692 | 0.260 | 1.391 | 6.034 | 3.294 | 5.794 | 0.925 | -0.048 | REJECTED: no edge in training |
| 437 | BINANCE-NFLXUSDT | 30m | trend.donchian | 1.750 | 39 | 0.175 | 0.257 | 0.462 | 1.324 | 7.040 | 2.520 | 4.661 | 0.837 | 0.084 | REJECTED: no edge in training |
| 920 | BINANCE-NFLXUSDT | 5m | breakout.asian_range | 0.750 | 38 | 0.009 | 0.153 | 0.632 | 1.024 | 4.156 | 0.240 | 0.325 | 0.070 | -0.251 | REJECTED: no edge in training |
| 986 | BINANCE-NFLXUSDT | 30m | breakout.vwap_reclaim | 0.500 | 49 | -0.003 | 0.106 | 0.714 | 0.989 | 3.274 | -0.121 | -0.157 | -0.036 | 0.153 | REJECTED: no edge in training |
| 1042 | BINANCE-NFLXUSDT | 15m | trend.turtle_55 | 3.250 | 30 | 0.104 | 0.195 | 0.300 | 1.147 | 8.023 | 0.930 | 1.664 | 0.315 | -0.028 | REJECTED: no edge in training |

## BINANCE-NOWUSDT

78 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 167 | BINANCE-NOWUSDT | 30m | price_action.breakout_retest | 4.750 | 40 | 0.318 | 0.497 | 0.250 | 1.423 | 6.014 | 2.629 | 5.259 | 0.866 | 0.112 | REJECTED: fails out of sample |
| 173 | BINANCE-NOWUSDT | 15m | price_action.breakout_retest | 2.250 | 86 | 0.193 | 0.392 | 0.407 | 1.326 | 6.012 | 6.296 | 11.392 | 1.231 | -0.220 | REJECTED: no edge in training |
| 204 | BINANCE-NOWUSDT | 15m | trend.adx_trend | 1.000 | 34 | 0.180 | 0.260 | 0.618 | 1.471 | 5.075 | 3.638 | 6.095 | 1.113 | -0.199 | REJECTED: no edge in training |
| 537 | BINANCE-NOWUSDT | 15m | trend.supertrend | 2.000 | 56 | 0.168 | 0.261 | 0.411 | 1.285 | 9.067 | 3.181 | 5.408 | 0.889 | 0.069 | REJECTED: fails out of sample |
| 713 | BINANCE-NOWUSDT | 30m | trend.donchian | 2.750 | 33 | 0.126 | 0.191 | 0.333 | 1.189 | 7.012 | 1.423 | 2.448 | 0.433 | -0.121 | REJECTED: fails out of sample |

## BINANCE-NVDAUSDT

123 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | BINANCE-NVDAUSDT | 5m | breakout.opening_range | 1.000 | 34 | 0.420 | 0.493 | 0.735 | 2.583 | 1.157 | 7.157 | 17.346 | 2.825 | -0.206 | REJECTED: fails out of sample |
| 10 | BINANCE-NVDAUSDT | 30m | trend.momentum_breakout | 1.750 | 33 | 0.699 | 0.771 | 0.636 | 2.917 | 4.004 | 7.772 | 19.328 | 3.073 | 0.297 | CANDIDATE (fails multiple-testing check) |
| 22 | BINANCE-NVDAUSDT | 15m | trend.ema_cross | 1.250 | 52 | 0.265 | 0.348 | 0.596 | 1.654 | 3.005 | 6.335 | 12.990 | 1.797 | 0.073 | REJECTED: fails out of sample |
| 67 | BINANCE-NVDAUSDT | 15m | ict.mss | 0.750 | 47 | 0.171 | 0.222 | 0.681 | 1.562 | 2.005 | 4.342 | 7.348 | 1.493 | -0.081 | REJECTED: no edge in training |
| 71 | BINANCE-NVDAUSDT | 1h | breakout.asian_range | 1.000 | 42 | 0.293 | 0.356 | 0.667 | 1.884 | 5.317 | 5.662 | 10.102 | 2.060 | 0.303 | REJECTED: no edge in training |

## BINANCE-ORCLUSDT

104 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 81 | BINANCE-ORCLUSDT | 30m | trend.turtle_55 | 0.750 | 42 | 0.168 | 0.211 | 0.690 | 1.537 | 2.599 | 3.829 | 7.695 | 1.360 | 0.105 | REJECTED: no edge in training |
| 96 | BINANCE-ORCLUSDT | 30m | mean_reversion.bollinger | 2.250 | 38 | 0.301 | 0.391 | 0.421 | 1.518 | 5.034 | 3.865 | 8.676 | 1.195 | -0.056 | REJECTED: fails out of sample |
| 100 | BINANCE-ORCLUSDT | 15m | trend.adx_trend | 0.750 | 38 | 0.157 | 0.215 | 0.684 | 1.497 | 2.296 | 4.852 | 8.681 | 1.214 | -0.010 | REJECTED: no edge in training |
| 129 | BINANCE-ORCLUSDT | 30m | trend.supertrend | 0.500 | 39 | 0.126 | 0.166 | 0.769 | 1.547 | 2.577 | 4.217 | 7.319 | 1.261 | 0.123 | REJECTED: no edge in training |
| 132 | BINANCE-ORCLUSDT | 5m | mean_reversion.rsi | 4.750 | 66 | 0.375 | 0.586 | 0.273 | 1.514 | 7.649 | 4.483 | 12.990 | 1.317 | -0.046 | REJECTED: fails out of sample |

## BINANCE-PLTRUSDT

135 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 138 | BINANCE-PLTRUSDT | 1h | mean_reversion.keltner | 1.750 | 38 | 0.223 | 0.270 | 0.447 | 1.422 | 4.351 | 2.784 | 4.750 | 1.028 | 0.040 | WEAK: positive but not distinguishable from zero |
| 224 | BINANCE-PLTRUSDT | 5m | breakout.vwap_reclaim | 4.750 | 35 | 0.485 | 0.655 | 0.286 | 1.675 | 7.084 | 2.962 | 6.024 | 1.193 | -0.151 | REJECTED: no edge in training |
| 255 | BINANCE-PLTRUSDT | 15m | ict.order_block | 5.000 | 48 | 0.276 | 0.423 | 0.229 | 1.358 | 7.020 | 2.522 | 4.716 | 0.807 | -0.212 | REJECTED: no edge in training |
| 302 | BINANCE-PLTRUSDT | 15m | vsa.stopping_volume | 4.500 | 34 | 0.191 | 0.286 | 0.235 | 1.249 | 5.042 | 1.432 | 2.630 | 0.508 | 0.136 | REJECTED: fails out of sample |
| 319 | BINANCE-PLTRUSDT | 15m | ict.ifvg | 4.000 | 56 | 0.240 | 0.415 | 0.286 | 1.335 | 8.024 | 1.989 | 3.925 | 0.881 | -0.350 | REJECTED: no edge in training |

## BINANCE-QQQUSDT

129 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 9 | BINANCE-QQQUSDT | 15m | ict.bos | 1.500 | 30 | 0.375 | 0.478 | 0.567 | 1.921 | 3.011 | 4.516 | 8.802 | 1.738 | 0.166 | REJECTED: fails out of sample |
| 160 | BINANCE-QQQUSDT | 30m | ict.fvg | 2.500 | 42 | 0.210 | 0.353 | 0.381 | 1.325 | 4.012 | 2.532 | 4.147 | 0.835 | -0.141 | REJECTED: no edge in training |
| 165 | BINANCE-QQQUSDT | 1h | breakout.vwap_reclaim | 1.000 | 33 | 0.148 | 0.240 | 0.606 | 1.374 | 3.020 | 2.327 | 3.586 | 0.900 | -0.315 | REJECTED: no edge in training |
| 406 | BINANCE-QQQUSDT | 1h | trend.donchian | 0.750 | 51 | 0.089 | 0.148 | 0.647 | 1.251 | 5.545 | 2.283 | 3.779 | 0.779 | -0.276 | REJECTED: no edge in training |
| 460 | BINANCE-QQQUSDT | 15m | ict.mss | 0.500 | 46 | 0.048 | 0.148 | 0.739 | 1.190 | 3.286 | 1.507 | 2.030 | 0.530 | -0.113 | REJECTED: no edge in training |

## BINANCE-SMHUSDT

79 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 140 | BINANCE-SMHUSDT | 15m | trend.donchian | 2.750 | 45 | 0.390 | 0.454 | 0.378 | 1.644 | 6.750 | 5.433 | 11.983 | 1.475 | 0.082 | WEAK: positive but not distinguishable from zero |
| 211 | BINANCE-SMHUSDT | 5m | trend.momentum_breakout | 2.750 | 74 | 0.218 | 0.339 | 0.351 | 1.334 | 7.005 | 3.738 | 8.568 | 1.115 | 0.170 | REJECTED: no edge in training |
| 392 | BINANCE-SMHUSDT | 15m | ict.fvg_ce | 2.000 | 58 | 0.125 | 0.224 | 0.397 | 1.207 | 6.088 | 2.883 | 5.150 | 0.681 | -0.236 | REJECTED: no edge in training |
| 444 | BINANCE-SMHUSDT | 5m | price_action.double_bottom | 1.000 | 67 | 0.099 | 0.181 | 0.582 | 1.236 | 7.059 | 3.333 | 4.708 | 0.859 | 0.069 | REJECTED: no edge in training |
| 480 | BINANCE-SMHUSDT | 15m | price_action.inside_bar | 2.750 | 40 | 0.161 | 0.244 | 0.325 | 1.238 | 6.758 | 2.147 | 3.992 | 0.601 | 0.161 | REJECTED: no edge in training |

## BINANCE-SNDKUSDT

116 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 15 | BINANCE-SNDKUSDT | 30m | ict.fvg | 2.000 | 39 | 0.435 | 0.472 | 0.487 | 1.846 | 4.090 | 5.636 | 12.460 | 1.818 | 0.302 | WEAK: positive but not distinguishable from zero |
| 25 | BINANCE-SNDKUSDT | 5m | ict.bos | 2.250 | 66 | 0.444 | 0.496 | 0.455 | 1.818 | 5.861 | 6.906 | 16.028 | 2.270 | 0.098 | REJECTED: fails out of sample |
| 46 | BINANCE-SNDKUSDT | 15m | trend.momentum_breakout | 4.000 | 41 | 0.436 | 0.475 | 0.293 | 1.616 | 5.002 | 3.982 | 8.708 | 1.235 | 0.161 | WEAK: positive but not distinguishable from zero |
| 53 | BINANCE-SNDKUSDT | 5m | breakout.opening_range | 0.750 | 34 | 0.218 | 0.243 | 0.706 | 1.740 | 3.277 | 3.833 | 5.228 | 1.591 | 0.194 | WEAK: positive but not distinguishable from zero |
| 119 | BINANCE-SNDKUSDT | 15m | trend.ema_cross | 1.000 | 40 | 0.189 | 0.225 | 0.600 | 1.489 | 4.055 | 3.918 | 6.490 | 1.247 | 0.031 | REJECTED: fails out of sample |

## BINANCE-SOLUSDT

219 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 7 | BINANCE-SOLUSDT | 4h | vsa.no_supply_no_demand | 1.750 | 33 | 0.462 | 0.540 | 0.545 | 2.041 | 3.516 | 3.318 | 6.948 | 1.980 | -0.020 | REJECTED: no edge in training |
| 18 | BINANCE-SOLUSDT | 5m | ict.power_of_three | 1.500 | 49 | 0.317 | 0.375 | 0.551 | 1.700 | 3.736 | 2.963 | 5.583 | 1.828 | -0.124 | REJECTED: no edge in training |
| 80 | BINANCE-SOLUSDT | 1h | smc.equal_lows | 2.000 | 46 | 0.225 | 0.337 | 0.435 | 1.395 | 3.025 | 1.813 | 3.142 | 1.072 | -0.036 | REJECTED: fails walk-forward |
| 85 | BINANCE-SOLUSDT | 30m | smc.inducement | 4.000 | 89 | 0.381 | 0.578 | 0.303 | 1.542 | 8.088 | 2.802 | 6.129 | 1.695 | -0.095 | REJECTED: fails out of sample |
| 116 | BINANCE-SOLUSDT | 1h | ict.ote | 4.750 | 47 | 0.302 | 0.422 | 0.255 | 1.396 | 5.092 | 1.428 | 3.513 | 0.887 | 0.070 | REJECTED: fails out of sample |

## BINANCE-SPCXUSDT

113 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 75 | BINANCE-SPCXUSDT | 15m | ict.liquidity_sweep | 4.500 | 53 | 0.602 | 0.847 | 0.321 | 1.883 | 7.017 | 6.786 | 17.212 | 1.853 | 0.204 | REJECTED: fails out of sample |
| 141 | BINANCE-SPCXUSDT | 15m | mean_reversion.vwap | 1.750 | 52 | 0.321 | 0.399 | 0.500 | 1.640 | 7.029 | 4.870 | 12.840 | 1.730 | 0.201 | REJECTED: fails out of sample |
| 481 | BINANCE-SPCXUSDT | 15m | price_action.inside_bar | 1.000 | 75 | 0.081 | 0.164 | 0.573 | 1.189 | 6.419 | 2.574 | 4.284 | 0.741 | 0.177 | REJECTED: no edge in training |
| 506 | BINANCE-SPCXUSDT | 15m | mean_reversion.keltner | 2.750 | 55 | 0.192 | 0.262 | 0.327 | 1.291 | 9.042 | 2.667 | 4.335 | 0.838 | -0.128 | REJECTED: fails out of sample |
| 612 | BINANCE-SPCXUSDT | 5m | fibonacci.retracement | 3.750 | 69 | 0.202 | 0.330 | 0.275 | 1.278 | 11.171 | 3.227 | 6.576 | 0.848 | -0.060 | REJECTED: no edge in training |

## BINANCE-SPYUSDT

132 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 45 | BINANCE-SPYUSDT | 30m | mean_reversion.zscore | 2.500 | 32 | 0.679 | 0.945 | 0.531 | 2.435 | 5.013 | 6.049 | 15.557 | 2.375 | -0.096 | REJECTED: no edge in training |
| 90 | BINANCE-SPYUSDT | 30m | trend.momentum_breakout | 1.500 | 36 | 0.208 | 0.360 | 0.528 | 1.433 | 3.039 | 3.078 | 5.886 | 1.059 | -0.163 | REJECTED: no edge in training |
| 102 | BINANCE-SPYUSDT | 30m | trend.supertrend | 1.750 | 35 | 0.279 | 0.443 | 0.514 | 1.566 | 4.921 | 3.743 | 7.310 | 1.288 | -0.171 | REJECTED: no edge in training |
| 207 | BINANCE-SPYUSDT | 1h | mean_reversion.bollinger | 2.000 | 34 | 0.217 | 0.369 | 0.441 | 1.385 | 5.045 | 2.810 | 4.436 | 0.903 | -0.079 | REJECTED: no edge in training |
| 299 | BINANCE-SPYUSDT | 15m | mean_reversion.ma_reversion | 4.500 | 36 | 0.739 | 1.039 | 0.361 | 2.148 | 8.238 | 5.249 | 13.028 | 1.873 | -0.178 | REJECTED: no edge in training |

## BINANCE-TSLAUSDT

136 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 17 | BINANCE-TSLAUSDT | 15m | trend.ema_cross | 3.250 | 34 | 0.535 | 0.663 | 0.382 | 1.862 | 4.027 | 4.151 | 9.310 | 1.569 | 0.264 | REJECTED: fails out of sample |
| 35 | BINANCE-TSLAUSDT | 5m | breakout.opening_range | 1.500 | 33 | 0.250 | 0.303 | 0.515 | 1.514 | 2.194 | 2.895 | 4.972 | 1.163 | 0.046 | REJECTED: fails out of sample |
| 36 | BINANCE-TSLAUSDT | 15m | trend.momentum_breakout | 4.500 | 53 | 0.607 | 0.780 | 0.321 | 1.889 | 6.043 | 5.163 | 11.825 | 1.855 | 0.166 | REJECTED: fails out of sample |
| 44 | BINANCE-TSLAUSDT | 15m | breakout.vwap_reclaim | 3.750 | 37 | 1.066 | 1.260 | 0.459 | 3.014 | 5.446 | 6.509 | 18.290 | 2.874 | -0.016 | REJECTED: fails out of sample |
| 73 | BINANCE-TSLAUSDT | 15m | ict.mss | 1.500 | 63 | 0.220 | 0.307 | 0.508 | 1.455 | 4.090 | 4.086 | 6.942 | 1.459 | 0.120 | WEAK: positive but not distinguishable from zero |

## BINANCE-TSMUSDT

132 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 65 | BINANCE-TSMUSDT | 30m | mean_reversion.vwap | 1.000 | 48 | 0.197 | 0.274 | 0.625 | 1.525 | 3.006 | 4.203 | 7.497 | 1.454 | -0.119 | REJECTED: no edge in training |
| 92 | BINANCE-TSMUSDT | 30m | trend.pullback | 1.750 | 60 | 0.218 | 0.330 | 0.483 | 1.407 | 4.005 | 3.539 | 6.104 | 1.279 | 0.016 | REJECTED: no edge in training |
| 104 | BINANCE-TSMUSDT | 30m | breakout.asian_range | 1.250 | 33 | 0.195 | 0.241 | 0.545 | 1.427 | 3.017 | 3.377 | 5.951 | 1.007 | 0.012 | REJECTED: no edge in training |
| 174 | BINANCE-TSMUSDT | 5m | breakout.asian_range | 2.000 | 35 | 0.243 | 0.303 | 0.429 | 1.425 | 5.198 | 2.829 | 5.234 | 0.986 | -0.106 | REJECTED: fails out of sample |
| 209 | BINANCE-TSMUSDT | 1h | trend.donchian | 0.750 | 50 | 0.124 | 0.156 | 0.660 | 1.365 | 4.009 | 2.563 | 3.877 | 1.073 | -0.174 | REJECTED: no edge in training |

## BINANCE-XAGUSDT

144 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 27 | BINANCE-XAGUSDT | 30m | breakout.volatility | 4.750 | 48 | 0.493 | 0.603 | 0.271 | 1.673 | 5.031 | 3.605 | 9.019 | 1.375 | 0.263 | WEAK: positive but not distinguishable from zero |
| 72 | BINANCE-XAGUSDT | 15m | trend.turtle_55 | 4.250 | 52 | 1.002 | 1.108 | 0.404 | 2.674 | 7.015 | 6.522 | 19.136 | 2.901 | 0.021 | REJECTED: fails out of sample |
| 162 | BINANCE-XAGUSDT | 1h | price_action.inside_bar | 0.750 | 39 | 0.229 | 0.276 | 0.718 | 1.806 | 5.966 | 3.779 | 5.708 | 1.822 | 0.018 | REJECTED: no edge in training |
| 222 | BINANCE-XAGUSDT | 1h | trend.turtle_55 | 0.750 | 37 | 0.165 | 0.193 | 0.676 | 1.506 | 5.328 | 2.493 | 4.107 | 1.221 | 0.158 | REJECTED: fails out of sample |
| 228 | BINANCE-XAGUSDT | 15m | price_action.breakout_retest | 5.000 | 124 | 0.345 | 0.513 | 0.242 | 1.453 | 12.075 | 3.866 | 7.256 | 1.599 | 0.074 | REJECTED: no edge in training |

## BINANCE-XAUUSDT

158 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 94 | BINANCE-XAUUSDT | 30m | mean_reversion.zscore | 3.000 | 56 | 0.414 | 0.570 | 0.375 | 1.663 | 7.060 | 3.849 | 7.256 | 1.682 | 0.010 | REJECTED: no edge in training |
| 187 | BINANCE-XAUUSDT | 15m | price_action.double_bottom | 4.750 | 45 | 0.611 | 0.761 | 0.311 | 1.879 | 8.021 | 3.752 | 8.933 | 1.640 | 0.007 | REJECTED: no edge in training |
| 389 | BINANCE-XAUUSDT | 1h | trend.donchian | 2.250 | 38 | 0.189 | 0.258 | 0.395 | 1.308 | 6.610 | 1.680 | 3.174 | 0.758 | 0.011 | REJECTED: fails out of sample |
| 487 | BINANCE-XAUUSDT | 1h | breakout.asian_range | 2.000 | 31 | 0.211 | 0.284 | 0.419 | 1.359 | 7.082 | 1.941 | 3.489 | 0.803 | 0.194 | REJECTED: fails out of sample |
| 493 | BINANCE-XAUUSDT | 15m | breakout.asian_range | 2.250 | 40 | 0.216 | 0.289 | 0.400 | 1.357 | 8.115 | 1.936 | 3.460 | 0.889 | 0.341 | WEAK: positive but not distinguishable from zero |

## BINANCE-XPTUSDT

148 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 200 | BINANCE-XPTUSDT | 5m | breakout.asian_range | 1.250 | 41 | 0.180 | 0.226 | 0.537 | 1.386 | 5.016 | 2.923 | 5.044 | 1.033 | -0.194 | REJECTED: no edge in training |
| 221 | BINANCE-XPTUSDT | 30m | ict.order_block | 3.750 | 39 | 0.223 | 0.323 | 0.282 | 1.310 | 5.033 | 1.703 | 3.275 | 0.693 | -0.162 | REJECTED: fails out of sample |
| 243 | BINANCE-XPTUSDT | 1h | ict.mitigation | 1.250 | 36 | 0.148 | 0.216 | 0.528 | 1.312 | 4.009 | 2.273 | 3.627 | 0.803 | 0.095 | WEAK: positive but not distinguishable from zero |
| 244 | BINANCE-XPTUSDT | 5m | fibonacci.retracement | 5.000 | 108 | 0.266 | 0.435 | 0.231 | 1.344 | 10.012 | 2.946 | 5.386 | 1.175 | 0.069 | WEAK: positive but not distinguishable from zero |
| 304 | BINANCE-XPTUSDT | 15m | breakout.opening_range | 2.500 | 46 | 0.220 | 0.299 | 0.370 | 1.347 | 6.966 | 2.437 | 4.570 | 0.917 | 0.058 | REJECTED: no edge in training |

## BINANCE-ZECUSDT

213 tests with enough trades, 0 pass every check.

| # | Instrument | TF | Setup | R:R (train) | OOS trades | OOS exp R | before costs | Win rate | PF | Max DD R | Sharpe | Sortino | t | WF exp R | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | BINANCE-ZECUSDT | 1h | ict.mss | 0.750 | 31 | 0.378 | 0.400 | 0.806 | 2.941 | 2.564 | 4.528 | 7.847 | 3.029 | 0.272 | CANDIDATE (fails multiple-testing check) |
| 26 | BINANCE-ZECUSDT | 30m | trend.momentum_breakout | 4.250 | 58 | 0.790 | 0.849 | 0.362 | 2.225 | 6.109 | 3.976 | 11.572 | 2.449 | 0.407 | CANDIDATE (fails multiple-testing check) |
| 29 | BINANCE-ZECUSDT | 1h | ict.ifvg | 1.500 | 71 | 0.303 | 0.352 | 0.535 | 1.649 | 5.224 | 3.584 | 6.514 | 2.079 | 0.116 | CANDIDATE (fails multiple-testing check) |
| 62 | BINANCE-ZECUSDT | 1h | price_action.inside_bar | 3.500 | 75 | 0.404 | 0.450 | 0.320 | 1.589 | 7.042 | 2.729 | 6.610 | 1.687 | 0.120 | WEAK: positive but not distinguishable from zero |
| 70 | BINANCE-ZECUSDT | 1h | vsa.stopping_volume | 2.000 | 55 | 0.281 | 0.319 | 0.436 | 1.497 | 5.008 | 2.491 | 4.784 | 1.414 | 0.036 | REJECTED: no edge in training |
