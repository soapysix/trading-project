# Opening range

**Not promoted: unproven.** Decision on 2027-07-01; 0 trades counted so far. Paper only, Binance prices, not Vest. All costs include the price move while the order waits, which can also be favourable.

The first five minutes after London or New York opens set a range; leaving it shows the session direction.

Entry: the first close above the high of the opening five minutes (London 08:00, New York 09:30, local time, weekdays) within an hour, on 1.5 times normal volume and upward bias. One trade per session and side. Stop: middle of the opening range. Own target: one range height. Exit: the 15-second bias turns down.

Regimes (for longs; mirrored for shorts): trend up, high vol, mixed, range. 15-second bias: must agree. Primary target: 2R. Longest hold: 900 s. Parameters: `{"minutes": 5, "valid_minutes": 60, "volume_x": 1.5}`

## Real quotes 2023-24

BTC, ETH and SOL, 90 market-days, real bid and ask. Retired data, proves nothing. 90 market-days, 2023-06-05 to 2024-03-25.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 76 | 39% | -0.090 | -0.186 | 0.083 | 0.096 | 0.63 | 20.6 | 209 | -1.7 | -0.010 |
| 1.5R | 76 | 29% | -0.185 | -0.297 | 0.083 | 0.112 | 0.50 | 24.9 | 249 | -2.7 | +0.023 |
| 2R (primary) | 76 | 26% | -0.259 | -0.358 | 0.084 | 0.099 | 0.41 | 30.0 | 291 | -3.4 | +0.028 |
| OWN | 76 | 29% | -0.163 | -0.251 | 0.083 | 0.088 | 0.58 | 24.2 | 263 | -2.1 | +0.030 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 76 | 26% | -0.242 | -0.332 | 0.084 | 0.090 | 0.45 | 27.8 | 293 | -3.0 |
| delay 250 ms | 76 | 26% | -0.256 | -0.349 | 0.083 | 0.093 | 0.42 | 29.2 | 292 | -3.3 |
| delay 500 ms | 76 | 26% | -0.259 | -0.358 | 0.084 | 0.099 | 0.41 | 30.0 | 291 | -3.4 |
| delay 1000 ms | 76 | 26% | -0.238 | -0.336 | 0.084 | 0.098 | 0.45 | 29.1 | 290 | -3.0 |
| high vol | 8 | 38% | -0.279 | -0.380 | 0.084 | 0.101 | 0.38 | 4.4 | 242 | -2.6 |
| mixed | 16 | 38% | -0.025 | -0.139 | 0.098 | 0.114 | 0.75 | 5.1 | 316 | -0.7 |
| range | 43 | 23% | -0.267 | -0.365 | 0.081 | 0.098 | 0.40 | 18.3 | 292 | -2.3 |
| trend down | 5 | 20% | -0.568 | -0.637 | 0.069 | 0.070 | 0.00 | 3.2 | 339 | -2.7 |
| trend up | 4 | 0% | -0.675 | -0.769 | 0.071 | 0.094 | 0.00 | 3.1 | 224 | -5.2 |
| London 07-13 | 34 | 21% | -0.289 | -0.391 | 0.090 | 0.102 | 0.40 | 14.0 | 312 | -2.4 |
| New York 13-21 | 42 | 31% | -0.235 | -0.332 | 0.079 | 0.097 | 0.42 | 21.0 | 275 | -1.9 |
| BTCUSDT | 19 | 37% | -0.159 | -0.262 | 0.098 | 0.103 | 0.57 | 9.9 | 260 | -0.9 |
| ETHUSDT | 24 | 29% | -0.222 | -0.341 | 0.102 | 0.119 | 0.41 | 11.1 | 265 | -2.2 |
| SOLUSDT | 33 | 18% | -0.344 | -0.426 | 0.062 | 0.083 | 0.32 | 15.0 | 329 | -3.7 |

Ends of trades: rule 40, stop 26, target 9, time 1. Signals 139; refused: expected cost too high 63.

Without the cost limit (cannot be traded): -0.138R before costs over 139 trades.

Own $500 account: -7.50 dollars, 21 trades of 76 offered, largest fall $8.01, stopped at the safety floor.

## November 2026

Ten markets, executed prices, indicative only. Retired data, proves nothing. 300 market-days, 2026-11-01 to 2026-11-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 185 | 41% | +0.000 | -0.044 | 0.052 | 0.044 | 0.89 | 11.1 | 263 | -0.6 | -0.045 |
| 1.5R | 185 | 36% | +0.033 | -0.009 | 0.052 | 0.042 | 0.98 | 13.9 | 316 | -0.1 | -0.063 |
| 2R (primary) | 185 | 34% | +0.032 | -0.017 | 0.052 | 0.049 | 0.96 | 17.6 | 351 | -0.2 | -0.065 |
| OWN | 185 | 34% | +0.017 | -0.025 | 0.052 | 0.042 | 0.94 | 17.2 | 332 | -0.3 | -0.062 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 185 | 34% | +0.027 | -0.022 | 0.052 | 0.050 | 0.94 | 17.3 | 354 | -0.3 |
| delay 250 ms | 185 | 35% | +0.047 | -0.011 | 0.052 | 0.058 | 0.97 | 16.5 | 350 | -0.1 |
| delay 500 ms | 185 | 34% | +0.032 | -0.017 | 0.052 | 0.049 | 0.96 | 17.6 | 351 | -0.2 |
| delay 1000 ms | 184 | 35% | +0.022 | -0.026 | 0.052 | 0.049 | 0.94 | 17.7 | 350 | -0.3 |
| high vol | 47 | 51% | +0.240 | +0.205 | 0.037 | 0.035 | 1.85 | 4.9 | 494 | 1.3 |
| mixed | 41 | 17% | -0.307 | -0.344 | 0.053 | 0.037 | 0.30 | 15.5 | 327 | -2.6 |
| range | 75 | 35% | +0.130 | +0.068 | 0.058 | 0.062 | 1.15 | 9.0 | 297 | 0.5 |
| trend down | 13 | 31% | +0.000 | -0.064 | 0.066 | 0.064 | 0.88 | 3.7 | 274 | -0.2 |
| trend up | 9 | 11% | -0.276 | -0.331 | 0.058 | 0.054 | 0.40 | 3.5 | 270 | -1.1 |
| London 07-13 | 57 | 28% | -0.058 | -0.130 | 0.079 | 0.072 | 0.72 | 12.3 | 325 | -0.7 |
| New York 13-21 | 128 | 36% | +0.072 | +0.033 | 0.040 | 0.039 | 1.09 | 13.4 | 362 | 0.3 |
| BTCUSDT | 28 | 25% | -0.088 | -0.180 | 0.087 | 0.092 | 0.62 | 7.8 | 318 | -1.0 |
| CLUSDT | 7 | 29% | -0.124 | -0.115 | 0.017 | -0.008 | 0.74 | 2.7 | 357 | -0.3 |
| ETHUSDT | 34 | 44% | +0.242 | +0.195 | 0.067 | 0.046 | 1.59 | 3.4 | 358 | 0.8 |
| HYPEUSDT | 18 | 39% | +0.254 | +0.190 | 0.050 | 0.064 | 1.53 | 3.9 | 328 | 0.7 |
| NVDAUSDT | 8 | 38% | +0.243 | +0.195 | 0.027 | 0.048 | 1.89 | 0.9 | 505 | 0.6 |
| SOLUSDT | 13 | 46% | +0.149 | +0.073 | 0.040 | 0.076 | 1.18 | 3.5 | 410 | 0.2 |
| TSLAUSDT | 9 | 44% | -0.092 | -0.094 | 0.019 | 0.003 | 0.58 | 1.8 | 536 | -0.6 |
| XAGUSDT | 1 | 0% | -0.494 | -0.506 | 0.012 | 0.012 | 0.00 | 0.5 | 382 | - |
| XAUUSDT | 29 | 24% | -0.128 | -0.170 | 0.048 | 0.042 | 0.67 | 9.3 | 297 | -0.9 |
| ZECUSDT | 38 | 29% | -0.063 | -0.096 | 0.043 | 0.033 | 0.80 | 6.3 | 322 | -0.8 |

Ends of trades: rule 110, stop 37, target 33, time 5. Signals 320; refused: expected cost too high 130, no fresh bid and ask 5.

Without the cost limit (cannot be traded): +0.078R before costs over 310 trades.

Own $500 account: +1.63 dollars, 53 trades of 185 offered, largest fall $5.07.

## December 2026

Ten markets, executed prices, indicative only. First look with frozen rules, not confirmation. 300 market-days, 2026-12-01 to 2026-12-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 213 | 41% | +0.022 | -0.032 | 0.051 | 0.055 | 0.92 | 17.6 | 259 | -0.6 | -0.058 |
| 1.5R | 213 | 35% | +0.020 | -0.034 | 0.051 | 0.055 | 0.92 | 15.6 | 315 | -0.5 | -0.053 |
| 2R (primary) | 213 | 34% | +0.067 | +0.009 | 0.051 | 0.057 | 1.02 | 11.8 | 337 | 0.1 | -0.069 |
| OWN | 213 | 35% | +0.061 | +0.009 | 0.051 | 0.053 | 1.02 | 12.7 | 321 | 0.1 | -0.063 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 213 | 33% | +0.085 | +0.032 | 0.051 | 0.053 | 1.08 | 11.7 | 334 | 0.4 |
| delay 250 ms | 213 | 33% | +0.068 | +0.012 | 0.051 | 0.056 | 1.03 | 11.6 | 336 | 0.1 |
| delay 500 ms | 213 | 34% | +0.067 | +0.009 | 0.051 | 0.057 | 1.02 | 11.8 | 337 | 0.1 |
| delay 1000 ms | 213 | 33% | +0.047 | -0.007 | 0.051 | 0.055 | 0.98 | 12.7 | 341 | -0.1 |
| high vol | 63 | 30% | -0.061 | -0.110 | 0.036 | 0.048 | 0.74 | 9.4 | 375 | -0.8 |
| mixed | 44 | 25% | -0.056 | -0.104 | 0.062 | 0.047 | 0.79 | 13.3 | 264 | -0.6 |
| range | 83 | 42% | +0.296 | +0.235 | 0.054 | 0.061 | 1.68 | 5.1 | 365 | 2.1 |
| trend down | 16 | 38% | +0.016 | -0.089 | 0.065 | 0.106 | 0.80 | 5.1 | 265 | -0.4 |
| trend up | 7 | 14% | -0.617 | -0.663 | 0.045 | 0.046 | 0.01 | 4.6 | 272 | -4.8 |
| London 07-13 | 70 | 36% | +0.112 | +0.040 | 0.074 | 0.073 | 1.09 | 9.0 | 311 | 0.3 |
| New York 13-21 | 143 | 33% | +0.044 | -0.006 | 0.040 | 0.050 | 0.99 | 13.7 | 349 | -0.0 |
| BTCUSDT | 43 | 23% | -0.215 | -0.278 | 0.063 | 0.063 | 0.47 | 12.0 | 325 | -2.3 |
| CLUSDT | 4 | 50% | -0.042 | -0.097 | 0.018 | 0.055 | 0.64 | 0.8 | 435 | -0.5 |
| ETHUSDT | 37 | 41% | +0.220 | +0.163 | 0.065 | 0.058 | 1.42 | 4.3 | 295 | 0.9 |
| HYPEUSDT | 26 | 42% | +0.320 | +0.253 | 0.067 | 0.067 | 1.60 | 3.5 | 316 | 1.2 |
| NVDAUSDT | 13 | 38% | +0.089 | +0.057 | 0.031 | 0.032 | 1.17 | 3.0 | 383 | 0.2 |
| SOLUSDT | 9 | 22% | -0.060 | -0.133 | 0.037 | 0.073 | 0.76 | 2.2 | 422 | -0.4 |
| TSLAUSDT | 15 | 27% | +0.126 | +0.120 | 0.029 | 0.006 | 1.33 | 2.3 | 361 | 0.4 |
| XAUUSDT | 35 | 31% | -0.067 | -0.104 | 0.042 | 0.037 | 0.74 | 9.1 | 351 | -0.8 |
| ZECUSDT | 31 | 39% | +0.224 | +0.129 | 0.041 | 0.095 | 1.34 | 3.5 | 336 | 0.7 |

Ends of trades: rule 130, target 44, stop 36, time 3. Signals 366; refused: expected cost too high 145, no fresh bid and ask 7, stop too close 1.

Without the cost limit (cannot be traded): +0.058R before costs over 350 trades.

Own $500 account: -4.48 dollars, 69 trades of 213 offered, largest fall $9.20.
