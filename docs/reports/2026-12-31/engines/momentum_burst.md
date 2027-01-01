# Momentum burst

**Not promoted: loses after costs in every data set.** Decision on 2027-07-01; 0 trades counted so far. Paper only, Binance prices, not Vest. All costs include the price move while the order waits, which can also be favourable.

A sudden 15-second push on heavy, one-sided buying tends to run a little further.

Entry: the last 15 seconds rose at least 1.2 one-minute ATR on 2.5 times normal volume, 65% of it aggressive buying, closing near the high. Stop: middle of the burst. Own target: one burst height. Exit: a close below the previous candle's low with more selling than buying.

Regimes (for longs; mirrored for shorts): trend up, high vol. 15-second bias: must agree. Primary target: 1.5R. Longest hold: 120 s. Parameters: `{"move_atr": 1.2, "volume_x": 2.5, "buy_share": 0.65, "close_top": 0.25}`

## Real quotes 2023-24

BTC, ETH and SOL, 90 market-days, real bid and ask. Retired data, proves nothing. 90 market-days, 2023-06-05 to 2024-03-25.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 133 | 29% | -0.148 | -0.288 | 0.091 | 0.141 | 0.43 | 38.4 | 13 | -5.2 | -0.099 |
| 1.5R (primary) | 128 | 23% | -0.163 | -0.293 | 0.092 | 0.129 | 0.45 | 37.4 | 15 | -4.4 | -0.099 |
| 2R | 127 | 23% | -0.147 | -0.272 | 0.093 | 0.125 | 0.49 | 34.6 | 17 | -4.1 | -0.102 |
| OWN | 126 | 22% | -0.198 | -0.329 | 0.093 | 0.131 | 0.40 | 41.5 | 17 | -5.2 | -0.121 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 131 | 27% | -0.085 | -0.214 | 0.091 | 0.129 | 0.59 | 28.1 | 14 | -2.9 |
| delay 250 ms | 129 | 26% | -0.121 | -0.274 | 0.091 | 0.152 | 0.48 | 35.3 | 14 | -3.9 |
| delay 500 ms | 128 | 23% | -0.163 | -0.293 | 0.092 | 0.129 | 0.45 | 37.4 | 15 | -4.4 |
| delay 1000 ms | 129 | 28% | -0.235 | -0.223 | 0.104 | -0.012 | 0.55 | 28.7 | 14 | -3.6 |
| high vol | 48 | 31% | -0.058 | -0.187 | 0.089 | 0.129 | 0.65 | 9.0 | 16 | -1.6 |
| trend down | 29 | 14% | -0.317 | -0.511 | 0.086 | 0.193 | 0.22 | 14.8 | 11 | -4.4 |
| trend up | 51 | 22% | -0.175 | -0.268 | 0.098 | 0.093 | 0.44 | 15.7 | 17 | -2.4 |
| Asia 00-07 | 22 | 18% | -0.139 | -0.246 | 0.094 | 0.106 | 0.50 | 6.5 | 12 | -2.3 |
| Late 21-24 | 16 | 19% | -0.245 | -0.313 | 0.107 | 0.068 | 0.40 | 7.0 | 17 | -1.5 |
| London 07-13 | 18 | 22% | -0.150 | -0.310 | 0.087 | 0.160 | 0.36 | 5.9 | 18 | -2.6 |
| New York 13-21 | 72 | 26% | -0.156 | -0.298 | 0.089 | 0.142 | 0.47 | 21.4 | 15 | -2.7 |
| BTCUSDT | 44 | 20% | -0.329 | -0.417 | 0.113 | 0.089 | 0.31 | 18.4 | 16 | -3.8 |
| ETHUSDT | 31 | 26% | -0.112 | -0.285 | 0.096 | 0.173 | 0.48 | 9.9 | 15 | -3.1 |
| SOLUSDT | 53 | 25% | -0.056 | -0.193 | 0.073 | 0.137 | 0.59 | 12.9 | 14 | -1.6 |

Ends of trades: rule 69, stop 36, target 23. Signals 2427; refused: expected cost too high 2266, position already open 31, stop too close 1, three entries in 15 minutes 1.

Without the cost limit (cannot be traded): -0.010R before costs over 1379 trades.

Own $500 account: -7.50 dollars, 19 trades of 160 offered, largest fall $7.50, stopped at the safety floor.

## November 2026

Ten markets, executed prices, indicative only. Retired data, proves nothing. 300 market-days, 2026-11-01 to 2026-11-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 506 | 40% | -0.009 | -0.059 | 0.092 | 0.050 | 0.86 | 36.1 | 16 | -1.4 | -0.086 |
| 1.5R (primary) | 493 | 34% | +0.006 | -0.057 | 0.093 | 0.063 | 0.87 | 33.5 | 19 | -1.3 | -0.080 |
| 2R | 475 | 32% | +0.007 | -0.045 | 0.093 | 0.052 | 0.90 | 25.4 | 21 | -1.0 | -0.076 |
| OWN | 472 | 31% | +0.031 | -0.024 | 0.094 | 0.055 | 0.95 | 20.6 | 23 | -0.5 | -0.067 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 496 | 34% | +0.036 | -0.047 | 0.092 | 0.083 | 0.89 | 31.0 | 18 | -1.1 |
| delay 250 ms | 493 | 33% | +0.029 | -0.052 | 0.090 | 0.082 | 0.88 | 33.0 | 19 | -1.3 |
| delay 500 ms | 493 | 34% | +0.006 | -0.057 | 0.093 | 0.063 | 0.87 | 33.5 | 19 | -1.3 |
| delay 1000 ms | 485 | 36% | -0.029 | -0.050 | 0.097 | 0.021 | 0.88 | 28.5 | 19 | -1.2 |
| high vol | 162 | 38% | +0.061 | -0.003 | 0.083 | 0.065 | 0.99 | 12.5 | 19 | -0.0 |
| trend down | 159 | 33% | -0.015 | -0.095 | 0.093 | 0.080 | 0.80 | 18.0 | 20 | -1.3 |
| trend up | 172 | 31% | -0.028 | -0.073 | 0.101 | 0.045 | 0.83 | 21.0 | 19 | -0.8 |
| Asia 00-07 | 100 | 35% | -0.023 | -0.110 | 0.100 | 0.087 | 0.76 | 12.8 | 19 | -1.2 |
| Late 21-24 | 91 | 30% | -0.097 | -0.104 | 0.087 | 0.007 | 0.78 | 16.7 | 19 | -1.0 |
| London 07-13 | 81 | 35% | +0.061 | +0.049 | 0.106 | 0.012 | 1.13 | 8.4 | 20 | 0.5 |
| New York 13-21 | 221 | 35% | +0.040 | -0.053 | 0.087 | 0.093 | 0.88 | 22.3 | 19 | -0.6 |
| BTCUSDT | 73 | 34% | +0.043 | -0.114 | 0.107 | 0.158 | 0.77 | 10.4 | 18 | -1.0 |
| CLUSDT | 6 | 83% | +0.565 | +1.137 | 0.025 | -0.572 | 13.60 | 0.5 | 16 | 2.3 |
| ETHUSDT | 91 | 29% | -0.112 | -0.159 | 0.100 | 0.047 | 0.68 | 20.9 | 18 | -1.4 |
| HYPEUSDT | 59 | 31% | -0.076 | -0.176 | 0.095 | 0.100 | 0.61 | 13.0 | 22 | -1.7 |
| NVDAUSDT | 14 | 71% | +0.638 | +0.690 | 0.048 | -0.052 | 5.57 | 1.5 | 25 | 2.3 |
| SOLUSDT | 6 | 50% | +0.372 | +0.148 | 0.049 | 0.224 | 1.30 | 2.0 | 13 | 0.3 |
| TSLAUSDT | 5 | 40% | -0.323 | -0.382 | 0.066 | 0.059 | 0.18 | 2.1 | 24 | -1.8 |
| XAUUSDT | 104 | 34% | +0.032 | -0.103 | 0.093 | 0.134 | 0.76 | 16.3 | 20 | -1.6 |
| ZECUSDT | 135 | 32% | -0.014 | +0.002 | 0.089 | -0.016 | 1.01 | 7.7 | 19 | 0.0 |

Ends of trades: rule 268, target 126, stop 99. Signals 6956; refused: expected cost too high 5179, no fresh bid and ask 914, stop too close 199, position already open 158, three entries in 15 minutes 11, missed: price already through the stop 1, open at the end of the data 1.

Without the cost limit (cannot be traded): +0.072R before costs over 3363 trades.

Own $500 account: -7.50 dollars, 27 trades of 664 offered, largest fall $7.50, stopped at the safety floor.

## December 2026

Ten markets, executed prices, indicative only. First look with frozen rules, not confirmation. 300 market-days, 2026-12-01 to 2026-12-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 558 | 37% | -0.056 | -0.077 | 0.094 | 0.021 | 0.81 | 50.2 | 16 | -2.4 | -0.088 |
| 1.5R (primary) | 539 | 33% | -0.047 | -0.082 | 0.094 | 0.035 | 0.81 | 52.5 | 18 | -2.3 | -0.084 |
| 2R | 527 | 31% | -0.071 | -0.105 | 0.094 | 0.034 | 0.77 | 66.6 | 20 | -3.0 | -0.087 |
| OWN | 517 | 31% | -0.053 | -0.079 | 0.095 | 0.026 | 0.82 | 59.2 | 21 | -1.8 | -0.095 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 545 | 33% | -0.006 | -0.093 | 0.090 | 0.087 | 0.78 | 58.4 | 18 | -3.3 |
| delay 250 ms | 540 | 32% | -0.031 | -0.109 | 0.090 | 0.077 | 0.76 | 65.8 | 18 | -3.4 |
| delay 500 ms | 539 | 33% | -0.047 | -0.082 | 0.094 | 0.035 | 0.81 | 52.5 | 18 | -2.3 |
| delay 1000 ms | 534 | 34% | -0.094 | -0.057 | 0.099 | -0.037 | 0.87 | 46.5 | 18 | -1.7 |
| high vol | 173 | 29% | -0.147 | -0.196 | 0.085 | 0.049 | 0.58 | 42.5 | 18 | -2.9 |
| trend down | 168 | 33% | -0.082 | -0.091 | 0.100 | 0.009 | 0.80 | 17.6 | 18 | -1.2 |
| trend up | 198 | 37% | +0.069 | +0.023 | 0.097 | 0.045 | 1.06 | 14.8 | 18 | 0.3 |
| Asia 00-07 | 78 | 32% | -0.054 | -0.136 | 0.100 | 0.082 | 0.68 | 16.4 | 21 | -1.4 |
| Late 21-24 | 101 | 34% | -0.020 | -0.055 | 0.088 | 0.035 | 0.87 | 13.7 | 17 | -0.7 |
| London 07-13 | 129 | 33% | -0.087 | -0.084 | 0.101 | -0.004 | 0.82 | 16.6 | 16 | -1.0 |
| New York 13-21 | 231 | 33% | -0.035 | -0.076 | 0.091 | 0.041 | 0.82 | 22.5 | 18 | -1.5 |
| BTCUSDT | 136 | 31% | +0.015 | -0.085 | 0.101 | 0.100 | 0.82 | 19.0 | 16 | -1.6 |
| ETHUSDT | 109 | 29% | -0.107 | -0.168 | 0.101 | 0.061 | 0.64 | 22.6 | 16 | -2.0 |
| HYPEUSDT | 67 | 48% | +0.186 | +0.140 | 0.091 | 0.046 | 1.50 | 3.1 | 24 | 1.8 |
| NVDAUSDT | 9 | 44% | +0.129 | +0.075 | 0.048 | 0.055 | 1.22 | 1.9 | 17 | 0.4 |
| SOLUSDT | 3 | 0% | -0.494 | -0.632 | 0.038 | 0.138 | 0.00 | 1.9 | 23 | - |
| TSLAUSDT | 8 | 0% | -0.997 | -0.904 | 0.077 | -0.093 | 0.00 | 7.2 | 11 | -6.4 |
| XAUUSDT | 85 | 31% | -0.117 | -0.164 | 0.108 | 0.047 | 0.61 | 16.1 | 18 | -1.6 |
| ZECUSDT | 122 | 34% | -0.084 | -0.014 | 0.078 | -0.071 | 0.97 | 11.4 | 18 | -0.2 |

Ends of trades: rule 305, target 125, stop 109. Signals 6157; refused: expected cost too high 4239, no fresh bid and ask 992, stop too close 220, position already open 159, three entries in 15 minutes 7, missed: price already through the stop 1.

Without the cost limit (cannot be traded): +0.033R before costs over 3041 trades.

Own $500 account: -6.90 dollars, 113 trades of 706 offered, largest fall $10.07.
