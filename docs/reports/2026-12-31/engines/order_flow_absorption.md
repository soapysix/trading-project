# Order flow absorption

**Not promoted: unproven.** Decision on 2027-07-01; 0 trades counted so far. Paper only, Binance prices, not Vest. All costs include the price move while the order waits, which can also be favourable.

Heavy aggressive selling that no longer moves the price means a large buyer is absorbing it.

Entry: over 30 seconds aggressive selling is twice normal and 65% of all volume, yet price falls less than 0.4 ATR; then a candle closes above the previous high with more buying than selling. Stop: 0.6 ATR under the absorption low. Own target: the 2-minute high. Exit: a close below the absorption low. Uses real buy and sell volume of individual trades; no order-book depth and no footprint is claimed.

Regimes (for longs; mirrored for shorts): range, mixed, high vol. 15-second bias: not used. Primary target: 1.5R. Longest hold: 300 s. Parameters: `{"window": 6, "volume_x": 2.0, "sell_share": 0.65, "progress_atr": 0.4, "stop_atr": 0.6}`

## Real quotes 2023-24

BTC, ETH and SOL, 90 market-days, real bid and ask. Retired data, proves nothing. 90 market-days, 2023-06-05 to 2024-03-25.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 246 | 37% | +0.032 | -0.074 | 0.099 | 0.106 | 0.80 | 22.4 | 99 | -1.6 | -0.104 |
| 1.5R (primary) | 244 | 31% | +0.048 | -0.059 | 0.099 | 0.107 | 0.84 | 21.8 | 125 | -1.2 | -0.101 |
| 2R | 244 | 31% | +0.051 | -0.060 | 0.099 | 0.112 | 0.84 | 25.4 | 139 | -1.1 | -0.092 |
| OWN | 243 | 43% | -0.003 | -0.100 | 0.099 | 0.097 | 0.66 | 27.3 | 67 | -2.4 | -0.111 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 244 | 33% | +0.035 | -0.071 | 0.099 | 0.106 | 0.81 | 24.6 | 124 | -1.4 |
| delay 250 ms | 244 | 33% | +0.050 | -0.058 | 0.099 | 0.108 | 0.85 | 21.4 | 124 | -1.2 |
| delay 500 ms | 244 | 31% | +0.048 | -0.059 | 0.099 | 0.107 | 0.84 | 21.8 | 125 | -1.2 |
| delay 1000 ms | 244 | 31% | +0.040 | -0.057 | 0.100 | 0.098 | 0.85 | 23.0 | 124 | -1.1 |
| high vol | 59 | 36% | +0.135 | +0.033 | 0.095 | 0.101 | 1.11 | 5.6 | 134 | 0.4 |
| mixed | 79 | 27% | -0.045 | -0.139 | 0.102 | 0.094 | 0.68 | 14.1 | 106 | -1.7 |
| range | 106 | 32% | +0.070 | -0.050 | 0.100 | 0.120 | 0.87 | 9.9 | 134 | -0.9 |
| Asia 00-07 | 50 | 36% | +0.175 | +0.070 | 0.090 | 0.105 | 1.19 | 2.8 | 118 | 0.7 |
| Late 21-24 | 34 | 41% | +0.187 | +0.083 | 0.097 | 0.104 | 1.27 | 3.6 | 142 | 0.6 |
| London 07-13 | 56 | 30% | +0.017 | -0.090 | 0.103 | 0.107 | 0.77 | 8.5 | 128 | -0.9 |
| New York 13-21 | 104 | 26% | -0.042 | -0.150 | 0.102 | 0.109 | 0.63 | 16.6 | 121 | -2.1 |
| BTCUSDT | 55 | 35% | +0.109 | -0.021 | 0.110 | 0.130 | 0.94 | 8.0 | 133 | -0.2 |
| ETHUSDT | 62 | 31% | +0.078 | -0.024 | 0.110 | 0.101 | 0.93 | 5.9 | 119 | -0.3 |
| SOLUSDT | 127 | 30% | +0.008 | -0.092 | 0.089 | 0.100 | 0.77 | 16.7 | 124 | -1.3 |

Ends of trades: invalidated 151, target 47, time 39, stop 7. Signals 1558; refused: expected cost too high 1278, position already open 21, own target already reached 12, open at the end of the data 2, no fresh bid and ask 1.

Without the cost limit (cannot be traded): +0.035R before costs over 1342 trades.

Own $500 account: +3.95 dollars, 82 trades of 267 offered, largest fall $4.50.

## November 2026

Ten markets, executed prices, indicative only. Retired data, proves nothing. 300 market-days, 2026-11-01 to 2026-11-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 1176 | 34% | +0.016 | -0.054 | 0.090 | 0.070 | 0.84 | 77.4 | 90 | -2.2 | -0.060 |
| 1.5R (primary) | 1171 | 29% | +0.021 | -0.053 | 0.090 | 0.073 | 0.86 | 76.6 | 115 | -2.1 | -0.054 |
| 2R | 1169 | 27% | +0.008 | -0.064 | 0.090 | 0.072 | 0.83 | 91.3 | 130 | -2.4 | -0.056 |
| OWN | 1169 | 43% | +0.001 | -0.067 | 0.090 | 0.068 | 0.77 | 90.7 | 68 | -3.3 | -0.076 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 1173 | 30% | +0.029 | -0.046 | 0.090 | 0.075 | 0.88 | 69.1 | 115 | -1.8 |
| delay 250 ms | 1174 | 29% | +0.021 | -0.054 | 0.090 | 0.076 | 0.86 | 79.0 | 115 | -2.1 |
| delay 500 ms | 1171 | 29% | +0.021 | -0.053 | 0.090 | 0.073 | 0.86 | 76.6 | 115 | -2.1 |
| delay 1000 ms | 1175 | 30% | +0.016 | -0.051 | 0.090 | 0.067 | 0.86 | 72.3 | 116 | -2.0 |
| high vol | 242 | 27% | -0.015 | -0.057 | 0.073 | 0.042 | 0.84 | 28.0 | 114 | -1.2 |
| mixed | 399 | 29% | -0.010 | -0.098 | 0.092 | 0.088 | 0.75 | 41.7 | 120 | -2.1 |
| range | 530 | 31% | +0.060 | -0.017 | 0.095 | 0.077 | 0.95 | 22.7 | 113 | -0.4 |
| Asia 00-07 | 221 | 33% | +0.080 | +0.007 | 0.092 | 0.073 | 1.02 | 12.3 | 118 | 0.1 |
| Late 21-24 | 134 | 28% | +0.056 | -0.016 | 0.087 | 0.072 | 0.96 | 10.1 | 116 | -0.3 |
| London 07-13 | 294 | 27% | -0.030 | -0.118 | 0.098 | 0.088 | 0.70 | 40.0 | 111 | -2.3 |
| New York 13-21 | 522 | 30% | +0.016 | -0.050 | 0.084 | 0.066 | 0.86 | 47.1 | 116 | -1.2 |
| BTCUSDT | 92 | 24% | -0.057 | -0.154 | 0.106 | 0.096 | 0.59 | 17.9 | 134 | -2.1 |
| CLUSDT | 7 | 43% | -0.203 | -0.225 | 0.014 | 0.023 | 0.36 | 1.6 | 181 | -1.8 |
| ETHUSDT | 111 | 30% | +0.003 | -0.096 | 0.107 | 0.099 | 0.75 | 16.9 | 137 | -1.3 |
| HYPEUSDT | 255 | 28% | -0.003 | -0.069 | 0.090 | 0.067 | 0.81 | 21.1 | 112 | -1.3 |
| NVDAUSDT | 38 | 24% | -0.105 | -0.122 | 0.060 | 0.016 | 0.67 | 7.5 | 147 | -1.1 |
| SOLUSDT | 10 | 50% | +0.214 | +0.164 | 0.051 | 0.049 | 1.58 | 1.6 | 183 | 0.7 |
| TSLAUSDT | 36 | 31% | +0.074 | +0.033 | 0.075 | 0.040 | 1.10 | 4.9 | 133 | 0.2 |
| XAGUSDT | 1 | 0% | -0.574 | -0.583 | 0.010 | 0.010 | 0.00 | 0.6 | 60 | - |
| XAUUSDT | 258 | 34% | +0.127 | +0.048 | 0.094 | 0.079 | 1.13 | 8.3 | 103 | 0.9 |
| ZECUSDT | 363 | 27% | -0.004 | -0.076 | 0.084 | 0.072 | 0.81 | 29.5 | 106 | -2.5 |

Ends of trades: invalidated 761, target 233, time 148, stop 29. Signals 8023; refused: expected cost too high 5007, no fresh bid and ask 1630, position already open 125, own target already reached 60, stop too close 16, missed: no fill in time 12, three entries in 15 minutes 2.

Without the cost limit (cannot be traded): +0.054R before costs over 5030 trades.

Own $500 account: -7.50 dollars, 68 trades of 1310 offered, largest fall $7.92, stopped at the safety floor.

## December 2026

Ten markets, executed prices, indicative only. First look with frozen rules, not confirmation. 300 market-days, 2026-12-01 to 2026-12-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 1108 | 37% | +0.054 | -0.024 | 0.089 | 0.077 | 0.93 | 45.1 | 89 | -1.2 | -0.047 |
| 1.5R (primary) | 1098 | 32% | +0.079 | +0.010 | 0.089 | 0.070 | 1.03 | 43.0 | 113 | 0.4 | -0.052 |
| 2R | 1095 | 30% | +0.087 | +0.018 | 0.089 | 0.069 | 1.05 | 38.2 | 129 | 0.7 | -0.053 |
| OWN | 1108 | 47% | +0.064 | -0.008 | 0.089 | 0.072 | 0.97 | 25.0 | 64 | -0.5 | -0.063 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 1099 | 32% | +0.086 | +0.012 | 0.089 | 0.074 | 1.03 | 32.0 | 113 | 0.5 |
| delay 250 ms | 1098 | 32% | +0.079 | +0.005 | 0.089 | 0.074 | 1.01 | 43.4 | 114 | 0.2 |
| delay 500 ms | 1098 | 32% | +0.079 | +0.010 | 0.089 | 0.070 | 1.03 | 43.0 | 113 | 0.4 |
| delay 1000 ms | 1095 | 32% | +0.068 | -0.007 | 0.089 | 0.074 | 0.98 | 51.8 | 115 | -0.3 |
| high vol | 209 | 30% | +0.030 | -0.015 | 0.072 | 0.046 | 0.96 | 15.9 | 117 | -0.3 |
| mixed | 344 | 36% | +0.149 | +0.070 | 0.093 | 0.079 | 1.20 | 14.4 | 107 | 1.6 |
| range | 545 | 30% | +0.054 | -0.019 | 0.093 | 0.073 | 0.95 | 36.9 | 116 | -0.4 |
| Asia 00-07 | 232 | 31% | +0.083 | +0.009 | 0.095 | 0.074 | 1.03 | 12.2 | 113 | 0.1 |
| Late 21-24 | 122 | 34% | +0.145 | +0.079 | 0.088 | 0.066 | 1.24 | 4.2 | 120 | 1.4 |
| London 07-13 | 268 | 32% | +0.064 | -0.036 | 0.096 | 0.100 | 0.91 | 23.9 | 118 | -0.6 |
| New York 13-21 | 476 | 32% | +0.069 | +0.018 | 0.082 | 0.052 | 1.05 | 27.7 | 110 | 0.4 |
| BTCUSDT | 127 | 31% | +0.075 | -0.020 | 0.098 | 0.095 | 0.95 | 10.9 | 119 | -0.3 |
| ETHUSDT | 100 | 25% | -0.044 | -0.121 | 0.094 | 0.077 | 0.69 | 16.6 | 113 | -1.8 |
| HYPEUSDT | 212 | 33% | +0.117 | +0.068 | 0.086 | 0.048 | 1.20 | 15.8 | 119 | 0.9 |
| NVDAUSDT | 24 | 42% | +0.119 | +0.077 | 0.055 | 0.042 | 1.25 | 3.5 | 154 | 0.5 |
| SOLUSDT | 6 | 17% | -0.140 | -0.230 | 0.036 | 0.090 | 0.50 | 2.8 | 85 | -0.5 |
| TSLAUSDT | 24 | 33% | -0.054 | -0.044 | 0.072 | -0.009 | 0.86 | 3.5 | 127 | -0.3 |
| XAUUSDT | 309 | 31% | +0.084 | -0.004 | 0.099 | 0.088 | 0.99 | 18.9 | 100 | -0.1 |
| ZECUSDT | 296 | 33% | +0.104 | +0.043 | 0.081 | 0.061 | 1.12 | 12.0 | 117 | 1.1 |

Ends of trades: invalidated 693, target 261, time 119, stop 25. Signals 7612; refused: expected cost too high 4314, no fresh bid and ask 1987, position already open 119, own target already reached 69, stop too close 13, missed: no fill in time 7, open at the end of the data 3, three entries in 15 minutes 2.

Without the cost limit (cannot be traded): +0.061R before costs over 4348 trades.

Own $500 account: -7.50 dollars, 97 trades of 1229 offered, largest fall $8.38.
