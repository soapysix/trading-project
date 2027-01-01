# Breakout and retest

**Not promoted: loses after costs in every data set.** Decision on 2027-07-01; 0 trades counted so far. Paper only, Binance prices, not Vest. All costs include the price move while the order waits, which can also be favourable.

A level that was tested, broken on volume and then holds from the other side attracts buyers.

Entry: a close through the 5-minute high (touched twice, at least 30 seconds old) on double volume, then within 3 minutes a dip to the level that holds and closes above the previous candle's high. Stop: half an ATR under the level or under the dip, whichever is lower. Own target: the height of the range before the breakout. Exit: a 5-second close back below the level.

Regimes (for longs; mirrored for shorts): trend up, mixed, high vol. 15-second bias: must not oppose. Primary target: 2R. Longest hold: 300 s. Parameters: `{"window": 60, "skip": 6, "touch_atr": 0.15, "break_atr": 0.1, "volume_x": 2.0, "wait_min": 3, "wait_max": 36, "stop_atr": 0.5}`

## Real quotes 2023-24

BTC, ETH and SOL, 90 market-days, real bid and ask. Retired data, proves nothing. 90 market-days, 2023-06-05 to 2024-03-25.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 269 | 37% | -0.019 | -0.126 | 0.092 | 0.107 | 0.71 | 40.6 | 68 | -2.6 | -0.158 |
| 1.5R | 266 | 29% | -0.047 | -0.160 | 0.091 | 0.114 | 0.67 | 49.9 | 92 | -3.3 | -0.157 |
| 2R (primary) | 264 | 27% | -0.038 | -0.142 | 0.091 | 0.105 | 0.72 | 47.2 | 108 | -2.4 | -0.136 |
| OWN | 268 | 29% | -0.018 | -0.119 | 0.092 | 0.101 | 0.76 | 47.7 | 97 | -1.9 | -0.145 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 264 | 28% | -0.007 | -0.113 | 0.091 | 0.106 | 0.78 | 40.9 | 105 | -1.9 |
| delay 250 ms | 264 | 28% | -0.017 | -0.128 | 0.091 | 0.111 | 0.75 | 42.0 | 107 | -2.2 |
| delay 500 ms | 264 | 27% | -0.038 | -0.142 | 0.091 | 0.105 | 0.72 | 47.2 | 108 | -2.4 |
| delay 1000 ms | 264 | 26% | -0.033 | -0.136 | 0.092 | 0.103 | 0.73 | 45.8 | 108 | -2.4 |
| high vol | 69 | 32% | +0.091 | +0.001 | 0.089 | 0.090 | 1.00 | 9.9 | 100 | 0.0 |
| mixed | 107 | 23% | -0.127 | -0.241 | 0.092 | 0.114 | 0.54 | 25.8 | 124 | -2.9 |
| trend down | 44 | 34% | +0.196 | +0.093 | 0.090 | 0.102 | 1.19 | 9.4 | 95 | 0.4 |
| trend up | 44 | 18% | -0.255 | -0.361 | 0.094 | 0.105 | 0.38 | 17.6 | 97 | -3.1 |
| Asia 00-07 | 42 | 31% | +0.201 | +0.068 | 0.085 | 0.133 | 1.15 | 9.8 | 110 | 0.3 |
| Late 21-24 | 30 | 20% | -0.236 | -0.315 | 0.091 | 0.079 | 0.45 | 11.2 | 118 | -2.5 |
| London 07-13 | 56 | 34% | -0.004 | -0.091 | 0.097 | 0.087 | 0.80 | 8.0 | 115 | -0.9 |
| New York 13-21 | 136 | 24% | -0.081 | -0.190 | 0.091 | 0.108 | 0.64 | 28.4 | 103 | -2.3 |
| BTCUSDT | 59 | 29% | -0.030 | -0.152 | 0.102 | 0.122 | 0.70 | 10.5 | 116 | -1.5 |
| ETHUSDT | 50 | 28% | +0.025 | -0.071 | 0.110 | 0.096 | 0.86 | 11.1 | 101 | -0.5 |
| SOLUSDT | 155 | 25% | -0.061 | -0.161 | 0.081 | 0.101 | 0.69 | 29.5 | 108 | -2.3 |

Ends of trades: invalidated 167, target 44, time 31, stop 22. Signals 1393; refused: expected cost too high 1114, position already open 13, no fresh bid and ask 2.

Without the cost limit (cannot be traded): +0.027R before costs over 1333 trades.

Own $500 account: -7.50 dollars, 62 trades of 277 offered, largest fall $9.14, stopped at the safety floor.

## November 2026

Ten markets, executed prices, indicative only. Retired data, proves nothing. 300 market-days, 2026-11-01 to 2026-11-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 708 | 35% | -0.035 | -0.107 | 0.087 | 0.072 | 0.74 | 83.5 | 67 | -3.9 | -0.086 |
| 1.5R | 705 | 27% | -0.078 | -0.151 | 0.087 | 0.074 | 0.68 | 117.3 | 92 | -6.1 | -0.085 |
| 2R (primary) | 701 | 24% | -0.093 | -0.160 | 0.087 | 0.068 | 0.67 | 124.1 | 106 | -6.0 | -0.094 |
| OWN | 702 | 27% | -0.062 | -0.137 | 0.087 | 0.075 | 0.71 | 103.3 | 96 | -4.6 | -0.093 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 702 | 24% | -0.085 | -0.161 | 0.087 | 0.076 | 0.67 | 124.0 | 105 | -6.3 |
| delay 250 ms | 701 | 24% | -0.089 | -0.165 | 0.086 | 0.076 | 0.66 | 125.8 | 106 | -6.7 |
| delay 500 ms | 701 | 24% | -0.093 | -0.160 | 0.087 | 0.068 | 0.67 | 124.1 | 106 | -6.0 |
| delay 1000 ms | 700 | 23% | -0.110 | -0.176 | 0.087 | 0.066 | 0.64 | 132.4 | 107 | -6.5 |
| high vol | 178 | 21% | -0.158 | -0.212 | 0.071 | 0.054 | 0.55 | 41.3 | 113 | -3.3 |
| mixed | 288 | 21% | -0.125 | -0.198 | 0.094 | 0.073 | 0.61 | 64.0 | 108 | -4.5 |
| trend down | 139 | 29% | -0.008 | -0.066 | 0.090 | 0.058 | 0.87 | 17.9 | 95 | -0.7 |
| trend up | 96 | 27% | +0.005 | -0.088 | 0.089 | 0.093 | 0.82 | 11.3 | 105 | -0.8 |
| Asia 00-07 | 124 | 28% | +0.002 | -0.065 | 0.089 | 0.067 | 0.86 | 21.1 | 109 | -0.6 |
| Late 21-24 | 73 | 19% | -0.187 | -0.262 | 0.087 | 0.076 | 0.46 | 19.4 | 104 | -2.8 |
| London 07-13 | 118 | 25% | -0.059 | -0.126 | 0.098 | 0.067 | 0.73 | 17.8 | 121 | -1.8 |
| New York 13-21 | 386 | 22% | -0.116 | -0.182 | 0.082 | 0.066 | 0.64 | 75.9 | 101 | -5.4 |
| BTCUSDT | 56 | 20% | -0.127 | -0.215 | 0.110 | 0.088 | 0.58 | 12.4 | 109 | -1.7 |
| CLUSDT | 2 | 0% | -0.499 | -0.438 | 0.019 | -0.062 | 0.00 | 0.9 | 291 | - |
| ETHUSDT | 81 | 27% | -0.008 | -0.098 | 0.097 | 0.090 | 0.79 | 17.5 | 108 | -1.0 |
| HYPEUSDT | 82 | 22% | -0.122 | -0.187 | 0.090 | 0.065 | 0.64 | 18.5 | 109 | -1.9 |
| NVDAUSDT | 39 | 31% | -0.020 | -0.066 | 0.057 | 0.047 | 0.86 | 5.2 | 136 | -0.5 |
| SOLUSDT | 1 | 0% | -0.647 | -0.645 | 0.036 | -0.002 | 0.00 | 0.6 | 40 | - |
| TSLAUSDT | 16 | 19% | -0.293 | -0.289 | 0.074 | -0.004 | 0.44 | 6.0 | 110 | -1.5 |
| XAGUSDT | 2 | 50% | -0.146 | -0.335 | 0.009 | 0.189 | 0.29 | 0.9 | 158 | - |
| XAUUSDT | 164 | 24% | -0.128 | -0.207 | 0.088 | 0.080 | 0.60 | 43.6 | 106 | -3.1 |
| ZECUSDT | 258 | 23% | -0.073 | -0.131 | 0.083 | 0.058 | 0.72 | 40.0 | 99 | -2.4 |

Ends of trades: invalidated 489, target 105, time 77, stop 30. Signals 3734; refused: expected cost too high 2778, no fresh bid and ask 172, stop too close 70, position already open 10, missed: no fill in time 2, own target already reached 1.

Without the cost limit (cannot be traded): +0.027R before costs over 3219 trades.

Own $500 account: -7.52 dollars, 94 trades of 713 offered, largest fall $13.94, stopped at the safety floor.

## December 2026

Ten markets, executed prices, indicative only. First look with frozen rules, not confirmation. 300 market-days, 2026-12-01 to 2026-12-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 585 | 37% | +0.002 | -0.071 | 0.090 | 0.073 | 0.82 | 43.9 | 67 | -2.6 | -0.058 |
| 1.5R | 581 | 29% | -0.018 | -0.086 | 0.091 | 0.068 | 0.81 | 50.1 | 87 | -2.5 | -0.062 |
| 2R (primary) | 577 | 27% | -0.006 | -0.075 | 0.091 | 0.069 | 0.84 | 43.1 | 102 | -2.0 | -0.066 |
| OWN | 576 | 28% | -0.023 | -0.082 | 0.091 | 0.058 | 0.82 | 47.7 | 98 | -1.9 | -0.052 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 576 | 27% | -0.002 | -0.074 | 0.090 | 0.073 | 0.84 | 42.6 | 102 | -2.1 |
| delay 250 ms | 577 | 27% | -0.001 | -0.072 | 0.090 | 0.071 | 0.85 | 41.3 | 102 | -2.0 |
| delay 500 ms | 577 | 27% | -0.006 | -0.075 | 0.091 | 0.069 | 0.84 | 43.1 | 102 | -2.0 |
| delay 1000 ms | 577 | 26% | -0.026 | -0.087 | 0.092 | 0.061 | 0.82 | 50.2 | 104 | -2.2 |
| high vol | 130 | 25% | -0.046 | -0.091 | 0.081 | 0.045 | 0.78 | 18.4 | 101 | -1.1 |
| mixed | 251 | 25% | -0.032 | -0.121 | 0.092 | 0.089 | 0.75 | 32.0 | 106 | -2.3 |
| trend down | 103 | 26% | -0.005 | -0.067 | 0.095 | 0.062 | 0.86 | 11.0 | 103 | -0.8 |
| trend up | 93 | 31% | +0.118 | +0.065 | 0.094 | 0.053 | 1.14 | 19.0 | 95 | 0.4 |
| Asia 00-07 | 102 | 25% | -0.067 | -0.144 | 0.094 | 0.077 | 0.71 | 16.0 | 115 | -1.7 |
| Late 21-24 | 67 | 25% | -0.008 | -0.046 | 0.092 | 0.038 | 0.90 | 8.3 | 96 | -0.4 |
| London 07-13 | 126 | 27% | -0.020 | -0.103 | 0.099 | 0.083 | 0.79 | 15.0 | 105 | -1.4 |
| New York 13-21 | 282 | 27% | +0.022 | -0.044 | 0.085 | 0.066 | 0.90 | 22.1 | 98 | -0.9 |
| BTCUSDT | 81 | 27% | +0.019 | -0.028 | 0.105 | 0.047 | 0.94 | 11.2 | 93 | -0.3 |
| ETHUSDT | 83 | 19% | -0.116 | -0.191 | 0.102 | 0.075 | 0.61 | 17.3 | 99 | -2.3 |
| HYPEUSDT | 78 | 28% | +0.038 | -0.034 | 0.093 | 0.072 | 0.93 | 6.7 | 103 | -0.3 |
| NVDAUSDT | 11 | 36% | -0.065 | -0.122 | 0.048 | 0.057 | 0.73 | 4.9 | 133 | -0.4 |
| SOLUSDT | 2 | 50% | +0.167 | +0.102 | 0.030 | 0.065 | 1.37 | 0.5 | 253 | - |
| TSLAUSDT | 9 | 44% | +0.208 | +0.170 | 0.079 | 0.038 | 1.60 | 1.0 | 124 | 0.5 |
| XAUUSDT | 114 | 27% | -0.006 | -0.099 | 0.096 | 0.093 | 0.80 | 15.1 | 101 | -0.9 |
| ZECUSDT | 199 | 27% | +0.004 | -0.058 | 0.079 | 0.061 | 0.87 | 15.9 | 104 | -0.8 |

Ends of trades: invalidated 391, target 109, time 55, stop 22. Signals 3432; refused: expected cost too high 2564, no fresh bid and ask 232, stop too close 40, position already open 13, own target already reached 5, open at the end of the data 1.

Without the cost limit (cannot be traded): +0.051R before costs over 2896 trades.

Own $500 account: -7.50 dollars, 47 trades of 591 offered, largest fall $7.50, stopped at the safety floor.
