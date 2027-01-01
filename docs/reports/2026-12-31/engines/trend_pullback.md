# Trend pullback

**Not promoted: loses after costs in every data set.** Decision on 2027-07-01; 0 trades counted so far. Paper only, Binance prices, not Vest. All costs include the price move while the order waits, which can also be favourable.

In an established trend, a dip to the average is bought.

Entry: in a 1-minute uptrend with upward 15-second bias, price was at least 1 ATR above the 15-second EMA21, came back to it within the last 30 seconds and closes above the previous two highs with 55% buying. Stop: under the pullback low. Own target: half an ATR beyond the 5-minute high. Exit: the 15-second bias turns down. (Different rules from SCALPER_5S_15S, same family.)

Regimes (for longs; mirrored for shorts): trend up. 15-second bias: must agree. Primary target: 2R. Longest hold: 600 s. Parameters: `{"away_atr": 1.0, "near": 6, "buy_share": 0.55, "stop_atr": 0.2}`

## Real quotes 2023-24

BTC, ETH and SOL, 90 market-days, real bid and ask. Retired data, proves nothing. 90 market-days, 2023-06-05 to 2024-03-25.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 494 | 43% | +0.045 | -0.052 | 0.090 | 0.097 | 0.88 | 41.2 | 160 | -0.9 | -0.096 |
| 1.5R | 481 | 32% | +0.025 | -0.075 | 0.090 | 0.100 | 0.84 | 43.3 | 200 | -1.3 | -0.112 |
| 2R (primary) | 472 | 28% | +0.027 | -0.077 | 0.090 | 0.104 | 0.85 | 48.8 | 226 | -1.1 | -0.105 |
| OWN | 508 | 46% | +0.045 | -0.059 | 0.090 | 0.103 | 0.85 | 34.6 | 133 | -1.1 | -0.103 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 471 | 28% | +0.030 | -0.074 | 0.090 | 0.104 | 0.85 | 47.5 | 227 | -1.1 |
| delay 250 ms | 473 | 29% | +0.027 | -0.083 | 0.090 | 0.110 | 0.83 | 50.8 | 227 | -1.2 |
| delay 500 ms | 472 | 28% | +0.027 | -0.077 | 0.090 | 0.104 | 0.85 | 48.8 | 226 | -1.1 |
| delay 1000 ms | 471 | 28% | +0.022 | -0.079 | 0.090 | 0.101 | 0.84 | 48.1 | 227 | -1.2 |
| trend down | 219 | 25% | -0.006 | -0.116 | 0.090 | 0.110 | 0.77 | 27.1 | 207 | -1.4 |
| trend up | 253 | 31% | +0.055 | -0.043 | 0.091 | 0.098 | 0.91 | 32.7 | 243 | -0.5 |
| Asia 00-07 | 89 | 21% | -0.149 | -0.259 | 0.087 | 0.110 | 0.53 | 24.7 | 234 | -1.9 |
| Late 21-24 | 81 | 31% | +0.108 | +0.029 | 0.095 | 0.079 | 1.06 | 8.0 | 255 | 0.2 |
| London 07-13 | 102 | 33% | +0.112 | -0.004 | 0.091 | 0.116 | 0.99 | 12.5 | 246 | -0.0 |
| New York 13-21 | 200 | 28% | +0.029 | -0.076 | 0.089 | 0.105 | 0.85 | 17.3 | 200 | -1.0 |
| BTCUSDT | 101 | 28% | +0.080 | -0.045 | 0.109 | 0.126 | 0.90 | 11.6 | 224 | -0.3 |
| ETHUSDT | 104 | 29% | +0.082 | -0.031 | 0.108 | 0.113 | 0.93 | 13.0 | 234 | -0.3 |
| SOLUSDT | 267 | 28% | -0.015 | -0.107 | 0.076 | 0.092 | 0.79 | 40.8 | 224 | -1.2 |

Ends of trades: rule 251, target 104, stop 102, time 15. Signals 2600; refused: expected cost too high 1700, position already open 427, own target already reached 1.

Without the cost limit (cannot be traded): +0.058R before costs over 1272 trades.

Own $500 account: -7.50 dollars, 34 trades of 899 offered, largest fall $9.13, stopped at the safety floor.

## November 2026

Ten markets, executed prices, indicative only. Retired data, proves nothing. 300 market-days, 2026-11-01 to 2026-11-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 1428 | 42% | -0.012 | -0.093 | 0.085 | 0.080 | 0.80 | 144.1 | 159 | -3.9 | -0.105 |
| 1.5R | 1383 | 33% | -0.016 | -0.094 | 0.085 | 0.078 | 0.81 | 140.1 | 198 | -3.2 | -0.112 |
| 2R (primary) | 1352 | 29% | -0.018 | -0.101 | 0.085 | 0.083 | 0.80 | 149.4 | 226 | -3.3 | -0.127 |
| OWN | 1432 | 47% | -0.000 | -0.080 | 0.085 | 0.080 | 0.80 | 138.5 | 134 | -2.8 | -0.097 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 1347 | 29% | -0.017 | -0.093 | 0.085 | 0.075 | 0.82 | 136.8 | 225 | -3.1 |
| delay 250 ms | 1350 | 29% | -0.021 | -0.103 | 0.085 | 0.082 | 0.80 | 150.8 | 226 | -3.4 |
| delay 500 ms | 1352 | 29% | -0.018 | -0.101 | 0.085 | 0.083 | 0.80 | 149.4 | 226 | -3.3 |
| delay 1000 ms | 1349 | 30% | -0.028 | -0.106 | 0.086 | 0.078 | 0.80 | 154.8 | 227 | -3.3 |
| trend down | 754 | 30% | +0.005 | -0.082 | 0.086 | 0.086 | 0.84 | 66.3 | 224 | -1.7 |
| trend up | 598 | 28% | -0.048 | -0.126 | 0.085 | 0.078 | 0.76 | 89.2 | 228 | -2.7 |
| Asia 00-07 | 292 | 33% | +0.095 | +0.003 | 0.090 | 0.092 | 1.01 | 20.9 | 224 | 0.0 |
| Late 21-24 | 159 | 36% | +0.163 | +0.068 | 0.090 | 0.095 | 1.15 | 13.7 | 225 | 0.7 |
| London 07-13 | 319 | 28% | -0.047 | -0.134 | 0.091 | 0.087 | 0.74 | 45.7 | 235 | -2.0 |
| New York 13-21 | 582 | 26% | -0.110 | -0.182 | 0.079 | 0.073 | 0.66 | 106.5 | 222 | -3.8 |
| BTCUSDT | 133 | 29% | -0.011 | -0.114 | 0.112 | 0.103 | 0.78 | 22.4 | 219 | -1.5 |
| CLUSDT | 13 | 38% | +0.123 | +0.074 | 0.018 | 0.049 | 1.20 | 2.4 | 286 | 0.2 |
| ETHUSDT | 149 | 29% | +0.069 | -0.029 | 0.108 | 0.098 | 0.94 | 14.8 | 239 | -0.3 |
| HYPEUSDT | 244 | 26% | -0.142 | -0.227 | 0.089 | 0.086 | 0.59 | 60.6 | 226 | -2.9 |
| NVDAUSDT | 87 | 31% | -0.074 | -0.119 | 0.063 | 0.045 | 0.74 | 15.1 | 279 | -1.4 |
| SOLUSDT | 11 | 45% | +0.192 | +0.137 | 0.048 | 0.055 | 1.38 | 1.9 | 265 | 0.4 |
| TSLAUSDT | 47 | 36% | +0.128 | +0.061 | 0.081 | 0.066 | 1.15 | 4.4 | 317 | 0.5 |
| XAUUSDT | 252 | 35% | +0.135 | +0.034 | 0.084 | 0.101 | 1.06 | 17.2 | 217 | 0.4 |
| ZECUSDT | 416 | 26% | -0.088 | -0.158 | 0.076 | 0.070 | 0.71 | 68.1 | 204 | -4.0 |

Ends of trades: rule 677, stop 343, target 274, time 58. Signals 8685; refused: expected cost too high 5223, no fresh bid and ask 1068, position already open 984, stop too close 30, own target already reached 17, missed: no fill in time 6, open at the end of the data 5.

Without the cost limit (cannot be traded): +0.028R before costs over 3687 trades.

Own $500 account: -7.50 dollars, 42 trades of 2347 offered, largest fall $7.50, stopped at the safety floor.

## December 2026

Ten markets, executed prices, indicative only. First look with frozen rules, not confirmation. 300 market-days, 2026-12-01 to 2026-12-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 1373 | 45% | +0.043 | -0.039 | 0.085 | 0.082 | 0.91 | 76.4 | 155 | -1.6 | -0.109 |
| 1.5R | 1324 | 38% | +0.063 | -0.025 | 0.085 | 0.087 | 0.95 | 50.5 | 197 | -1.1 | -0.120 |
| 2R (primary) | 1298 | 33% | +0.070 | -0.027 | 0.086 | 0.097 | 0.95 | 52.3 | 225 | -1.1 | -0.122 |
| OWN | 1393 | 48% | +0.026 | -0.064 | 0.085 | 0.090 | 0.85 | 107.6 | 131 | -2.5 | -0.101 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 1299 | 33% | +0.073 | -0.011 | 0.085 | 0.083 | 0.98 | 36.5 | 225 | -0.4 |
| delay 250 ms | 1299 | 33% | +0.071 | -0.020 | 0.086 | 0.091 | 0.96 | 45.6 | 225 | -0.8 |
| delay 500 ms | 1298 | 33% | +0.070 | -0.027 | 0.086 | 0.097 | 0.95 | 52.3 | 225 | -1.1 |
| delay 1000 ms | 1300 | 33% | +0.069 | -0.029 | 0.086 | 0.098 | 0.94 | 47.8 | 226 | -1.2 |
| trend down | 724 | 30% | +0.012 | -0.081 | 0.087 | 0.093 | 0.84 | 60.6 | 226 | -2.3 |
| trend up | 574 | 37% | +0.143 | +0.040 | 0.084 | 0.102 | 1.08 | 35.8 | 223 | 0.8 |
| Asia 00-07 | 278 | 33% | +0.114 | +0.010 | 0.091 | 0.103 | 1.02 | 24.7 | 229 | 0.2 |
| Late 21-24 | 176 | 36% | +0.131 | +0.065 | 0.082 | 0.067 | 1.14 | 12.7 | 232 | 0.9 |
| London 07-13 | 328 | 35% | +0.098 | -0.000 | 0.090 | 0.099 | 1.00 | 15.8 | 225 | -0.0 |
| New York 13-21 | 516 | 31% | +0.007 | -0.096 | 0.081 | 0.104 | 0.82 | 59.1 | 220 | -2.4 |
| BTCUSDT | 201 | 34% | +0.040 | -0.074 | 0.100 | 0.114 | 0.85 | 23.9 | 232 | -1.3 |
| ETHUSDT | 182 | 31% | +0.068 | -0.056 | 0.098 | 0.124 | 0.89 | 18.9 | 225 | -0.8 |
| HYPEUSDT | 262 | 36% | +0.108 | +0.038 | 0.087 | 0.070 | 1.08 | 15.8 | 238 | 0.9 |
| NVDAUSDT | 32 | 31% | -0.012 | -0.103 | 0.064 | 0.091 | 0.74 | 5.0 | 317 | -1.2 |
| SOLUSDT | 16 | 25% | -0.108 | -0.161 | 0.040 | 0.053 | 0.63 | 4.4 | 311 | -1.4 |
| TSLAUSDT | 20 | 30% | -0.061 | -0.110 | 0.087 | 0.050 | 0.74 | 4.3 | 235 | -0.6 |
| XAGUSDT | 2 | 100% | +1.439 | +1.432 | 0.011 | 0.007 | - | 0.0 | 504 | - |
| XAUUSDT | 237 | 32% | +0.093 | -0.054 | 0.086 | 0.147 | 0.91 | 20.9 | 213 | -0.8 |
| ZECUSDT | 346 | 32% | +0.059 | -0.007 | 0.074 | 0.066 | 0.99 | 29.3 | 204 | -0.1 |

Ends of trades: rule 585, stop 343, target 306, time 64. Signals 8502; refused: expected cost too high 4923, no fresh bid and ask 1253, position already open 966, stop too close 35, own target already reached 16, open at the end of the data 8, missed: no fill in time 3.

Without the cost limit (cannot be traded): +0.067R before costs over 3495 trades.

Own $500 account: -1.50 dollars, 103 trades of 2275 offered, largest fall $14.53.
