# Fibonacci micro-pullback

**Not promoted: loses after costs in every data set.** Decision on 2027-07-01; 0 trades counted so far. Paper only, Binance prices, not Vest. All costs include the price move while the order waits, which can also be favourable.

After a strong leg, buyers return at a 50 to 65% retracement.

Entry: a leg of at least 3 ATR inside the last 5 minutes retraces 50 to 65%, never closing below 78.6%, and a rising candle closes above the previous high. Stop: just under the 78.6% level. Own target: the 127.2% extension. Exit: a close below the 78.6% level.

Regimes (for longs; mirrored for shorts): trend up, mixed. 15-second bias: must not oppose. Primary target: 2R. Longest hold: 600 s. Parameters: `{"window": 60, "leg_atr": 3.0, "leg_max": 48, "shallow": 0.5, "deep": 0.65, "fail": 0.786, "extension": 1.272, "stop_atr": 0.1}`

## Real quotes 2023-24

BTC, ETH and SOL, 90 market-days, real bid and ask. Retired data, proves nothing. 90 market-days, 2023-06-05 to 2024-03-25.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 433 | 47% | +0.027 | -0.063 | 0.087 | 0.090 | 0.86 | 40.9 | 258 | -1.4 | -0.098 |
| 1.5R | 431 | 43% | +0.101 | -0.001 | 0.087 | 0.102 | 1.00 | 26.7 | 310 | -0.0 | -0.110 |
| 2R (primary) | 428 | 39% | +0.081 | -0.022 | 0.088 | 0.103 | 0.96 | 40.3 | 359 | -0.4 | -0.094 |
| OWN | 431 | 40% | +0.071 | -0.030 | 0.087 | 0.101 | 0.94 | 36.1 | 336 | -0.5 | -0.092 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 429 | 40% | +0.086 | -0.017 | 0.088 | 0.103 | 0.97 | 39.0 | 356 | -0.3 |
| delay 250 ms | 429 | 39% | +0.085 | -0.018 | 0.088 | 0.102 | 0.97 | 39.9 | 358 | -0.3 |
| delay 500 ms | 428 | 39% | +0.081 | -0.022 | 0.088 | 0.103 | 0.96 | 40.3 | 359 | -0.4 |
| delay 1000 ms | 429 | 40% | +0.089 | -0.016 | 0.088 | 0.105 | 0.97 | 37.3 | 356 | -0.3 |
| mixed | 211 | 45% | +0.176 | +0.068 | 0.091 | 0.108 | 1.14 | 13.4 | 352 | 0.9 |
| trend down | 123 | 33% | -0.081 | -0.181 | 0.083 | 0.100 | 0.66 | 29.2 | 385 | -1.7 |
| trend up | 94 | 37% | +0.079 | -0.014 | 0.087 | 0.093 | 0.97 | 15.2 | 341 | -0.1 |
| Asia 00-07 | 57 | 40% | +0.100 | -0.016 | 0.092 | 0.116 | 0.97 | 8.2 | 335 | -0.1 |
| Late 21-24 | 50 | 42% | +0.229 | +0.121 | 0.089 | 0.108 | 1.24 | 9.4 | 330 | 0.5 |
| London 07-13 | 111 | 42% | +0.151 | +0.040 | 0.092 | 0.111 | 1.08 | 13.3 | 348 | 0.4 |
| New York 13-21 | 210 | 37% | +0.004 | -0.090 | 0.084 | 0.093 | 0.83 | 33.1 | 378 | -1.2 |
| BTCUSDT | 84 | 40% | +0.164 | +0.046 | 0.104 | 0.118 | 1.10 | 8.8 | 356 | 0.6 |
| ETHUSDT | 117 | 35% | +0.034 | -0.081 | 0.107 | 0.115 | 0.85 | 21.3 | 337 | -0.8 |
| SOLUSDT | 227 | 41% | +0.075 | -0.016 | 0.072 | 0.090 | 0.97 | 19.9 | 371 | -0.2 |

Ends of trades: time 137, stop 125, target 91, invalidated 75. Signals 2375; refused: expected cost too high 1314, position already open 624, open at the end of the data 8, no fresh bid and ask 1.

Without the cost limit (cannot be traded): +0.098R before costs over 1005 trades.

Own $500 account: -7.50 dollars, 87 trades of 1060 offered, largest fall $7.50, stopped at the safety floor.

## November 2026

Ten markets, executed prices, indicative only. Retired data, proves nothing. 300 market-days, 2026-11-01 to 2026-11-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 1132 | 48% | +0.017 | -0.066 | 0.081 | 0.083 | 0.86 | 90.0 | 263 | -2.4 | -0.046 |
| 1.5R | 1127 | 41% | +0.033 | -0.049 | 0.081 | 0.082 | 0.91 | 88.6 | 325 | -1.5 | -0.038 |
| 2R (primary) | 1119 | 39% | +0.059 | -0.025 | 0.081 | 0.084 | 0.95 | 70.8 | 361 | -0.7 | -0.041 |
| OWN | 1126 | 40% | +0.039 | -0.044 | 0.081 | 0.083 | 0.92 | 78.0 | 349 | -1.3 | -0.031 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 1119 | 39% | +0.058 | -0.019 | 0.081 | 0.077 | 0.96 | 64.8 | 362 | -0.6 |
| delay 250 ms | 1117 | 39% | +0.058 | -0.026 | 0.081 | 0.083 | 0.95 | 72.1 | 362 | -0.7 |
| delay 500 ms | 1119 | 39% | +0.059 | -0.025 | 0.081 | 0.084 | 0.95 | 70.8 | 361 | -0.7 |
| delay 1000 ms | 1118 | 39% | +0.058 | -0.024 | 0.081 | 0.081 | 0.95 | 65.8 | 362 | -0.7 |
| mixed | 566 | 40% | +0.091 | -0.001 | 0.081 | 0.092 | 1.00 | 23.6 | 362 | -0.0 |
| trend down | 309 | 37% | -0.018 | -0.101 | 0.079 | 0.083 | 0.82 | 41.8 | 353 | -1.4 |
| trend up | 244 | 37% | +0.085 | +0.017 | 0.082 | 0.067 | 1.03 | 31.0 | 368 | 0.2 |
| Asia 00-07 | 230 | 37% | -0.015 | -0.112 | 0.083 | 0.097 | 0.80 | 41.4 | 363 | -1.5 |
| Late 21-24 | 136 | 41% | +0.147 | +0.062 | 0.083 | 0.085 | 1.13 | 16.1 | 389 | 0.5 |
| London 07-13 | 308 | 35% | +0.002 | -0.088 | 0.090 | 0.090 | 0.84 | 35.2 | 351 | -1.1 |
| New York 13-21 | 445 | 41% | +0.111 | +0.038 | 0.072 | 0.073 | 1.07 | 22.6 | 357 | 0.5 |
| BTCUSDT | 134 | 37% | -0.048 | -0.151 | 0.106 | 0.103 | 0.73 | 26.7 | 354 | -1.6 |
| CLUSDT | 15 | 47% | +0.004 | +0.020 | 0.019 | -0.016 | 1.05 | 3.1 | 491 | 0.1 |
| ETHUSDT | 227 | 36% | +0.012 | -0.100 | 0.101 | 0.112 | 0.81 | 31.7 | 366 | -1.7 |
| HYPEUSDT | 163 | 38% | +0.011 | -0.084 | 0.086 | 0.095 | 0.85 | 29.3 | 348 | -0.9 |
| NVDAUSDT | 44 | 52% | +0.441 | +0.386 | 0.064 | 0.055 | 1.90 | 4.1 | 384 | 2.1 |
| SOLUSDT | 29 | 45% | +0.155 | +0.078 | 0.047 | 0.077 | 1.18 | 3.8 | 410 | 0.4 |
| TSLAUSDT | 21 | 29% | -0.075 | -0.132 | 0.088 | 0.057 | 0.77 | 6.2 | 388 | -0.6 |
| XAGUSDT | 3 | 67% | +0.221 | +0.241 | 0.011 | -0.020 | 1.73 | 1.0 | 416 | 0.4 |
| XAUUSDT | 178 | 44% | +0.239 | +0.155 | 0.080 | 0.084 | 1.30 | 7.8 | 351 | 1.8 |
| ZECUSDT | 305 | 36% | +0.009 | -0.053 | 0.061 | 0.062 | 0.90 | 27.6 | 355 | -0.7 |

Ends of trades: stop 341, time 340, target 243, invalidated 195. Signals 6096; refused: expected cost too high 3139, position already open 1441, no fresh bid and ask 379, missed: no fill in time 12, open at the end of the data 5, stop too close 1.

Without the cost limit (cannot be traded): +0.069R before costs over 2404 trades.

Own $500 account: -7.58 dollars, 36 trades of 2577 offered, largest fall $9.40, stopped at the safety floor.

## December 2026

Ten markets, executed prices, indicative only. First look with frozen rules, not confirmation. 300 market-days, 2026-12-01 to 2026-12-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 1286 | 51% | +0.068 | -0.012 | 0.082 | 0.080 | 0.97 | 50.2 | 265 | -0.4 | -0.038 |
| 1.5R | 1275 | 42% | +0.034 | -0.048 | 0.082 | 0.082 | 0.90 | 72.1 | 332 | -1.8 | -0.036 |
| 2R (primary) | 1271 | 39% | +0.036 | -0.052 | 0.082 | 0.088 | 0.90 | 81.3 | 367 | -1.7 | -0.050 |
| OWN | 1278 | 40% | +0.034 | -0.057 | 0.082 | 0.091 | 0.89 | 85.3 | 352 | -1.9 | -0.055 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 1272 | 38% | +0.043 | -0.039 | 0.082 | 0.081 | 0.92 | 64.3 | 365 | -1.3 |
| delay 250 ms | 1271 | 39% | +0.036 | -0.051 | 0.082 | 0.087 | 0.90 | 76.4 | 366 | -1.7 |
| delay 500 ms | 1271 | 39% | +0.036 | -0.052 | 0.082 | 0.088 | 0.90 | 81.3 | 367 | -1.7 |
| delay 1000 ms | 1272 | 38% | +0.032 | -0.053 | 0.082 | 0.086 | 0.90 | 85.3 | 366 | -1.7 |
| mixed | 618 | 37% | -0.001 | -0.097 | 0.084 | 0.096 | 0.82 | 61.1 | 359 | -2.4 |
| trend down | 296 | 41% | +0.048 | -0.043 | 0.079 | 0.091 | 0.91 | 40.2 | 387 | -0.7 |
| trend up | 357 | 39% | +0.090 | +0.019 | 0.081 | 0.071 | 1.04 | 25.6 | 364 | 0.4 |
| Asia 00-07 | 247 | 35% | -0.023 | -0.117 | 0.087 | 0.094 | 0.79 | 39.9 | 372 | -1.6 |
| Late 21-24 | 169 | 39% | +0.085 | -0.021 | 0.081 | 0.105 | 0.96 | 17.7 | 360 | -0.2 |
| London 07-13 | 369 | 40% | +0.048 | -0.047 | 0.085 | 0.095 | 0.91 | 26.7 | 374 | -0.9 |
| New York 13-21 | 486 | 39% | +0.039 | -0.034 | 0.078 | 0.073 | 0.93 | 39.2 | 362 | -0.6 |
| BTCUSDT | 294 | 38% | +0.045 | -0.065 | 0.097 | 0.110 | 0.87 | 27.0 | 378 | -1.1 |
| CLUSDT | 1 | 0% | -0.928 | -1.004 | 0.017 | 0.077 | 0.00 | 1.0 | 406 | - |
| ETHUSDT | 294 | 41% | +0.070 | -0.025 | 0.097 | 0.095 | 0.95 | 30.4 | 373 | -0.4 |
| HYPEUSDT | 181 | 39% | +0.045 | -0.050 | 0.081 | 0.095 | 0.91 | 17.6 | 359 | -0.6 |
| NVDAUSDT | 27 | 15% | -0.496 | -0.610 | 0.064 | 0.114 | 0.12 | 17.5 | 413 | -4.5 |
| SOLUSDT | 24 | 46% | +0.191 | +0.149 | 0.040 | 0.042 | 1.36 | 5.0 | 421 | 0.5 |
| TSLAUSDT | 16 | 62% | +0.522 | +0.450 | 0.097 | 0.071 | 2.42 | 2.0 | 371 | 2.2 |
| XAGUSDT | 3 | 33% | +0.010 | -0.000 | 0.011 | 0.010 | 1.00 | 1.1 | 183 | - |
| XAUUSDT | 129 | 38% | +0.053 | -0.037 | 0.075 | 0.089 | 0.94 | 16.8 | 349 | -0.3 |
| ZECUSDT | 302 | 38% | -0.007 | -0.064 | 0.063 | 0.057 | 0.88 | 40.5 | 355 | -1.0 |

Ends of trades: time 416, stop 395, target 254, invalidated 206. Signals 6435; refused: expected cost too high 2989, position already open 1812, no fresh bid and ask 342, missed: no fill in time 11, open at the end of the data 10.

Without the cost limit (cannot be traded): +0.052R before costs over 2413 trades.

Own $500 account: -7.50 dollars, 42 trades of 3104 offered, largest fall $12.34, stopped at the safety floor.
