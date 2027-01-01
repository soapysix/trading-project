# Momentum exhaustion

**Not promoted: loses after costs in every data set.** Decision on 2027-07-01; 0 trades counted so far. Paper only, Binance prices, not Vest. All costs include the price move while the order waits, which can also be favourable.

A fast drop ends in a selling climax; a new low on less selling shows the move is spent.

Entry: price fell at least 3 ATR within 3 minutes with a selling climax of 3 times normal; the newest low came on at most 60% of that climax volume, and a candle closes above the previous two highs. Stop: under the low. Own target: half of the drop. Exit: a close below the low.

Regimes (for longs; mirrored for shorts): high vol, trend down. 15-second bias: not used. Primary target: 1.5R. Longest hold: 300 s. Parameters: `{"window": 36, "drop_atr": 3.0, "climax_x": 3.0, "weaker": 0.6, "stop_atr": 0.2}`

## Real quotes 2023-24

BTC, ETH and SOL, 90 market-days, real bid and ask. Retired data, proves nothing. 90 market-days, 2023-06-05 to 2024-03-25.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 441 | 49% | +0.014 | -0.099 | 0.088 | 0.113 | 0.79 | 47.8 | 126 | -1.9 | -0.012 |
| 1.5R (primary) | 439 | 44% | +0.001 | -0.110 | 0.088 | 0.111 | 0.78 | 53.9 | 163 | -1.8 | +0.014 |
| 2R | 438 | 41% | -0.008 | -0.120 | 0.088 | 0.112 | 0.77 | 57.4 | 181 | -1.7 | -0.013 |
| OWN | 441 | 55% | +0.020 | -0.087 | 0.088 | 0.107 | 0.77 | 42.7 | 77 | -1.9 | -0.050 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 440 | 43% | -0.003 | -0.117 | 0.088 | 0.114 | 0.77 | 56.9 | 162 | -1.9 |
| delay 250 ms | 440 | 44% | +0.001 | -0.105 | 0.088 | 0.106 | 0.79 | 51.4 | 163 | -1.8 |
| delay 500 ms | 439 | 44% | +0.001 | -0.110 | 0.088 | 0.111 | 0.78 | 53.9 | 163 | -1.8 |
| delay 1000 ms | 440 | 43% | -0.004 | -0.111 | 0.088 | 0.107 | 0.78 | 54.5 | 163 | -1.8 |
| high vol | 106 | 38% | -0.121 | -0.235 | 0.075 | 0.115 | 0.57 | 27.5 | 161 | -2.9 |
| trend down | 160 | 49% | +0.065 | -0.027 | 0.090 | 0.092 | 0.94 | 12.7 | 167 | -0.3 |
| trend up | 173 | 42% | +0.016 | -0.111 | 0.095 | 0.128 | 0.78 | 24.6 | 161 | -1.0 |
| Asia 00-07 | 74 | 42% | -0.045 | -0.135 | 0.083 | 0.090 | 0.74 | 14.6 | 168 | -1.5 |
| Late 21-24 | 64 | 39% | -0.030 | -0.175 | 0.093 | 0.145 | 0.69 | 13.1 | 166 | -1.1 |
| London 07-13 | 79 | 44% | +0.024 | -0.077 | 0.101 | 0.101 | 0.85 | 8.9 | 142 | -0.9 |
| New York 13-21 | 222 | 45% | +0.017 | -0.096 | 0.084 | 0.112 | 0.81 | 30.0 | 168 | -1.1 |
| BTCUSDT | 141 | 40% | -0.107 | -0.221 | 0.098 | 0.114 | 0.59 | 35.0 | 163 | -3.3 |
| ETHUSDT | 127 | 37% | -0.131 | -0.242 | 0.095 | 0.111 | 0.59 | 32.1 | 157 | -2.1 |
| SOLUSDT | 171 | 51% | +0.187 | +0.078 | 0.075 | 0.109 | 1.18 | 12.4 | 168 | 1.0 |

Ends of trades: stop 138, time 127, target 97, invalidated 77. Signals 2248; refused: expected cost too high 1494, position already open 310, three entries in 15 minutes 3, own target already reached 2.

Without the cost limit (cannot be traded): +0.043R before costs over 1288 trades.

Own $500 account: -7.52 dollars, 17 trades of 752 offered, largest fall $10.33, stopped at the safety floor.

## November 2026

Ten markets, executed prices, indicative only. Retired data, proves nothing. 300 market-days, 2026-11-01 to 2026-11-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 1281 | 50% | +0.036 | -0.049 | 0.079 | 0.086 | 0.89 | 88.7 | 117 | -1.6 | +0.005 |
| 1.5R (primary) | 1264 | 44% | +0.038 | -0.053 | 0.079 | 0.091 | 0.89 | 90.1 | 151 | -1.5 | -0.002 |
| 2R | 1260 | 42% | +0.036 | -0.055 | 0.079 | 0.091 | 0.89 | 91.4 | 169 | -1.5 | -0.008 |
| OWN | 1260 | 53% | +0.039 | -0.046 | 0.079 | 0.085 | 0.89 | 81.3 | 95 | -1.5 | -0.009 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 1266 | 44% | +0.034 | -0.036 | 0.079 | 0.070 | 0.92 | 71.9 | 150 | -1.1 |
| delay 250 ms | 1265 | 44% | +0.038 | -0.052 | 0.079 | 0.090 | 0.90 | 91.3 | 150 | -1.5 |
| delay 500 ms | 1264 | 44% | +0.038 | -0.053 | 0.079 | 0.091 | 0.89 | 90.1 | 151 | -1.5 |
| delay 1000 ms | 1265 | 44% | +0.032 | -0.054 | 0.079 | 0.086 | 0.89 | 92.5 | 151 | -1.5 |
| high vol | 410 | 42% | -0.026 | -0.101 | 0.066 | 0.075 | 0.81 | 52.0 | 150 | -1.6 |
| trend down | 423 | 46% | +0.092 | -0.002 | 0.082 | 0.095 | 1.00 | 31.3 | 144 | -0.0 |
| trend up | 431 | 44% | +0.045 | -0.057 | 0.088 | 0.102 | 0.88 | 38.6 | 158 | -1.1 |
| Asia 00-07 | 241 | 45% | +0.099 | -0.020 | 0.082 | 0.119 | 0.96 | 29.1 | 153 | -0.3 |
| Late 21-24 | 175 | 46% | +0.021 | -0.068 | 0.086 | 0.089 | 0.86 | 17.5 | 162 | -1.2 |
| London 07-13 | 256 | 48% | +0.080 | -0.022 | 0.090 | 0.102 | 0.95 | 20.0 | 165 | -0.2 |
| New York 13-21 | 592 | 41% | -0.000 | -0.075 | 0.071 | 0.075 | 0.86 | 53.0 | 141 | -1.5 |
| BTCUSDT | 192 | 43% | +0.012 | -0.112 | 0.103 | 0.125 | 0.78 | 29.5 | 155 | -1.7 |
| CLUSDT | 19 | 53% | +0.091 | +0.124 | 0.016 | -0.033 | 1.28 | 3.0 | 166 | 0.7 |
| ETHUSDT | 204 | 48% | +0.014 | -0.091 | 0.087 | 0.105 | 0.81 | 22.5 | 171 | -1.4 |
| HYPEUSDT | 169 | 42% | +0.011 | -0.083 | 0.084 | 0.094 | 0.84 | 19.9 | 145 | -0.9 |
| NVDAUSDT | 69 | 39% | -0.046 | -0.109 | 0.055 | 0.063 | 0.81 | 12.5 | 115 | -0.8 |
| SOLUSDT | 50 | 46% | -0.019 | -0.117 | 0.045 | 0.098 | 0.74 | 11.2 | 203 | -0.7 |
| TSLAUSDT | 50 | 40% | -0.007 | -0.045 | 0.069 | 0.038 | 0.91 | 8.5 | 132 | -0.3 |
| XAGUSDT | 5 | 40% | -0.370 | -0.451 | 0.011 | 0.082 | 0.28 | 2.9 | 175 | -1.2 |
| XAUUSDT | 242 | 41% | +0.100 | +0.003 | 0.085 | 0.097 | 1.01 | 21.3 | 128 | 0.0 |
| ZECUSDT | 264 | 47% | +0.080 | +0.007 | 0.067 | 0.072 | 1.02 | 21.6 | 159 | 0.1 |

Ends of trades: stop 392, time 324, target 317, invalidated 231. Signals 6995; refused: expected cost too high 4239, position already open 730, no fresh bid and ask 694, three entries in 15 minutes 23, stop too close 19, own target already reached 17, open at the end of the data 5, missed: no fill in time 4.

Without the cost limit (cannot be traded): +0.088R before costs over 3657 trades.

Own $500 account: -7.56 dollars, 72 trades of 2026 offered, largest fall $8.10, stopped at the safety floor.

## December 2026

Ten markets, executed prices, indicative only. First look with frozen rules, not confirmation. 300 market-days, 2026-12-01 to 2026-12-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 1167 | 50% | +0.017 | -0.053 | 0.078 | 0.070 | 0.88 | 82.2 | 126 | -2.1 | -0.011 |
| 1.5R (primary) | 1155 | 44% | +0.003 | -0.070 | 0.078 | 0.073 | 0.86 | 96.4 | 159 | -2.7 | +0.016 |
| 2R | 1153 | 42% | -0.007 | -0.077 | 0.078 | 0.070 | 0.85 | 104.9 | 177 | -2.8 | +0.020 |
| OWN | 1155 | 54% | -0.002 | -0.069 | 0.078 | 0.067 | 0.83 | 91.8 | 95 | -3.2 | -0.029 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 1157 | 44% | +0.009 | -0.061 | 0.077 | 0.070 | 0.87 | 84.2 | 159 | -2.6 |
| delay 250 ms | 1157 | 44% | +0.009 | -0.073 | 0.077 | 0.082 | 0.85 | 98.8 | 159 | -2.8 |
| delay 500 ms | 1155 | 44% | +0.003 | -0.070 | 0.078 | 0.073 | 0.86 | 96.4 | 159 | -2.7 |
| delay 1000 ms | 1156 | 44% | -0.011 | -0.076 | 0.078 | 0.064 | 0.84 | 102.7 | 160 | -2.7 |
| high vol | 319 | 41% | -0.077 | -0.135 | 0.061 | 0.058 | 0.73 | 54.0 | 165 | -2.5 |
| trend down | 396 | 44% | -0.004 | -0.068 | 0.087 | 0.064 | 0.86 | 36.9 | 159 | -1.4 |
| trend up | 440 | 47% | +0.067 | -0.026 | 0.082 | 0.092 | 0.95 | 30.7 | 155 | -0.5 |
| Asia 00-07 | 201 | 44% | +0.026 | -0.065 | 0.087 | 0.091 | 0.86 | 18.8 | 171 | -1.1 |
| Late 21-24 | 182 | 45% | -0.022 | -0.089 | 0.078 | 0.067 | 0.81 | 23.8 | 167 | -1.3 |
| London 07-13 | 293 | 49% | +0.080 | +0.014 | 0.081 | 0.066 | 1.03 | 21.5 | 167 | 0.2 |
| New York 13-21 | 479 | 41% | -0.045 | -0.117 | 0.072 | 0.073 | 0.77 | 66.0 | 146 | -2.3 |
| BTCUSDT | 239 | 48% | +0.041 | -0.049 | 0.086 | 0.090 | 0.89 | 20.5 | 165 | -0.8 |
| ETHUSDT | 236 | 46% | +0.030 | -0.065 | 0.084 | 0.095 | 0.86 | 21.0 | 175 | -1.2 |
| HYPEUSDT | 151 | 41% | -0.049 | -0.105 | 0.080 | 0.057 | 0.80 | 31.0 | 135 | -1.2 |
| NVDAUSDT | 46 | 43% | +0.035 | -0.003 | 0.054 | 0.038 | 0.99 | 5.0 | 141 | -0.0 |
| SOLUSDT | 22 | 32% | -0.215 | -0.267 | 0.040 | 0.052 | 0.39 | 6.5 | 219 | -1.6 |
| TSLAUSDT | 39 | 41% | -0.111 | -0.123 | 0.073 | 0.012 | 0.75 | 6.2 | 165 | -0.9 |
| XAGUSDT | 3 | 33% | +0.458 | +0.338 | 0.009 | 0.120 | 3.56 | 0.4 | 239 | - |
| XAUUSDT | 192 | 42% | -0.042 | -0.104 | 0.092 | 0.062 | 0.81 | 23.3 | 143 | -1.4 |
| ZECUSDT | 227 | 45% | +0.034 | -0.039 | 0.060 | 0.073 | 0.92 | 19.6 | 162 | -0.8 |

Ends of trades: stop 379, time 342, target 261, invalidated 173. Signals 5808; refused: expected cost too high 3213, no fresh bid and ask 766, position already open 620, three entries in 15 minutes 23, stop too close 20, own target already reached 9, open at the end of the data 1, missed: no fill in time 1.

Without the cost limit (cannot be traded): +0.072R before costs over 2953 trades.

Own $500 account: -7.51 dollars, 36 trades of 1800 offered, largest fall $9.59, stopped at the safety floor.
