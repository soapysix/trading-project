# Liquidity sweep

**Not promoted: loses after costs in every data set.** Decision on 2027-07-01; 0 trades counted so far. Paper only, Binance prices, not Vest. All costs include the price move while the order waits, which can also be favourable.

Stops under an obvious low are triggered, the selling dries up and price snaps back.

Entry: price trades below the lowest price of the last 15 minutes (ignoring the newest minute) on 2.5 times normal selling and closes back above it within 3 candles. Stop: just under the sweep's low. Own target: the 5-minute high. Exit: a close below the swept level.

Regimes (for longs; mirrored for shorts): range, high vol, mixed. 15-second bias: not used. Primary target: 2R. Longest hold: 300 s. Parameters: `{"window": 180, "skip": 12, "pierce_atr": 0.05, "volume_x": 2.5, "reclaim": 3, "stop_atr": 0.1, "target_window": 60}`

## Real quotes 2023-24

BTC, ETH and SOL, 90 market-days, real bid and ask. Retired data, proves nothing. 90 market-days, 2023-06-05 to 2024-03-25.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 359 | 33% | -0.011 | -0.114 | 0.095 | 0.103 | 0.70 | 45.7 | 51 | -2.1 | -0.103 |
| 1.5R | 359 | 26% | -0.043 | -0.158 | 0.095 | 0.115 | 0.63 | 65.0 | 75 | -2.8 | -0.077 |
| 2R (primary) | 359 | 23% | -0.048 | -0.167 | 0.095 | 0.118 | 0.62 | 70.4 | 86 | -2.8 | -0.088 |
| OWN | 359 | 23% | -0.064 | -0.180 | 0.095 | 0.116 | 0.60 | 72.8 | 87 | -3.3 | -0.092 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 358 | 23% | -0.038 | -0.148 | 0.095 | 0.110 | 0.66 | 65.6 | 84 | -2.2 |
| delay 250 ms | 359 | 23% | -0.040 | -0.152 | 0.095 | 0.112 | 0.65 | 67.4 | 85 | -2.4 |
| delay 500 ms | 359 | 23% | -0.048 | -0.167 | 0.095 | 0.118 | 0.62 | 70.4 | 86 | -2.8 |
| delay 1000 ms | 359 | 25% | -0.063 | -0.183 | 0.096 | 0.120 | 0.60 | 76.4 | 85 | -3.1 |
| high vol | 88 | 25% | -0.093 | -0.203 | 0.085 | 0.109 | 0.53 | 20.3 | 93 | -2.8 |
| mixed | 91 | 26% | +0.038 | -0.081 | 0.093 | 0.119 | 0.81 | 14.1 | 84 | -0.7 |
| range | 180 | 21% | -0.069 | -0.192 | 0.101 | 0.123 | 0.58 | 46.8 | 84 | -2.7 |
| Asia 00-07 | 50 | 18% | -0.212 | -0.341 | 0.094 | 0.130 | 0.31 | 19.4 | 95 | -3.3 |
| Late 21-24 | 38 | 21% | -0.022 | -0.118 | 0.100 | 0.096 | 0.68 | 7.7 | 95 | -0.9 |
| London 07-13 | 74 | 19% | -0.084 | -0.206 | 0.096 | 0.121 | 0.54 | 18.1 | 74 | -1.6 |
| New York 13-21 | 197 | 27% | +0.002 | -0.117 | 0.094 | 0.119 | 0.74 | 33.5 | 87 | -1.7 |
| BTCUSDT | 76 | 26% | +0.017 | -0.093 | 0.111 | 0.110 | 0.76 | 13.6 | 86 | -1.2 |
| ETHUSDT | 66 | 30% | +0.015 | -0.106 | 0.104 | 0.122 | 0.73 | 11.2 | 107 | -0.9 |
| SOLUSDT | 217 | 20% | -0.090 | -0.211 | 0.087 | 0.120 | 0.56 | 53.0 | 80 | -3.1 |

Ends of trades: invalidated 239, time 45, target 42, stop 33. Signals 2999; refused: expected cost too high 2637, three entries in 15 minutes 2, own target already reached 1.

Without the cost limit (cannot be traded): -0.033R before costs over 2974 trades.

Own $500 account: -7.66 dollars, 20 trades of 361 offered, largest fall $7.66, stopped at the safety floor.

## November 2026

Ten markets, executed prices, indicative only. Retired data, proves nothing. 300 market-days, 2026-11-01 to 2026-11-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 720 | 35% | -0.028 | -0.104 | 0.093 | 0.076 | 0.74 | 78.4 | 56 | -3.8 | -0.064 |
| 1.5R | 719 | 28% | -0.043 | -0.119 | 0.093 | 0.076 | 0.72 | 92.3 | 74 | -4.0 | -0.049 |
| 2R (primary) | 719 | 25% | -0.032 | -0.107 | 0.093 | 0.075 | 0.76 | 90.3 | 85 | -2.9 | -0.055 |
| OWN | 717 | 23% | -0.058 | -0.130 | 0.093 | 0.072 | 0.71 | 98.5 | 90 | -3.0 | -0.046 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 720 | 24% | -0.021 | -0.096 | 0.093 | 0.075 | 0.78 | 76.6 | 85 | -3.0 |
| delay 250 ms | 718 | 25% | -0.022 | -0.105 | 0.093 | 0.083 | 0.77 | 85.7 | 85 | -2.9 |
| delay 500 ms | 719 | 25% | -0.032 | -0.107 | 0.093 | 0.075 | 0.76 | 90.3 | 85 | -2.9 |
| delay 1000 ms | 719 | 25% | -0.049 | -0.113 | 0.094 | 0.064 | 0.75 | 90.0 | 86 | -3.2 |
| high vol | 145 | 19% | -0.202 | -0.256 | 0.080 | 0.054 | 0.46 | 42.2 | 84 | -3.4 |
| mixed | 216 | 31% | +0.094 | +0.036 | 0.096 | 0.058 | 1.10 | 17.3 | 91 | 0.5 |
| range | 358 | 24% | -0.039 | -0.133 | 0.097 | 0.094 | 0.72 | 53.7 | 82 | -2.6 |
| Asia 00-07 | 111 | 26% | +0.033 | -0.102 | 0.096 | 0.135 | 0.79 | 18.3 | 93 | -1.0 |
| Late 21-24 | 91 | 29% | -0.005 | -0.036 | 0.086 | 0.031 | 0.91 | 9.2 | 97 | -0.3 |
| London 07-13 | 142 | 23% | -0.032 | -0.122 | 0.098 | 0.091 | 0.72 | 20.3 | 92 | -1.6 |
| New York 13-21 | 375 | 24% | -0.058 | -0.120 | 0.092 | 0.062 | 0.73 | 55.0 | 77 | -2.9 |
| BTCUSDT | 55 | 20% | -0.196 | -0.299 | 0.105 | 0.104 | 0.41 | 17.0 | 102 | -3.2 |
| CLUSDT | 5 | 40% | -0.239 | -0.252 | 0.019 | 0.013 | 0.25 | 1.7 | 143 | -0.9 |
| ETHUSDT | 106 | 21% | -0.159 | -0.244 | 0.103 | 0.085 | 0.49 | 25.9 | 88 | -2.9 |
| HYPEUSDT | 75 | 29% | +0.014 | -0.077 | 0.089 | 0.091 | 0.83 | 12.8 | 89 | -0.6 |
| NVDAUSDT | 37 | 22% | -0.144 | -0.209 | 0.061 | 0.064 | 0.58 | 13.5 | 89 | -1.3 |
| SOLUSDT | 8 | 25% | +0.096 | -0.056 | 0.042 | 0.152 | 0.87 | 2.1 | 62 | -0.2 |
| TSLAUSDT | 9 | 33% | +0.034 | -0.101 | 0.093 | 0.135 | 0.76 | 2.2 | 70 | -0.5 |
| XAGUSDT | 1 | 0% | -0.378 | -0.621 | 0.008 | 0.243 | 0.00 | 0.6 | 9 | - |
| XAUUSDT | 121 | 24% | -0.045 | -0.100 | 0.100 | 0.055 | 0.78 | 19.7 | 82 | -1.1 |
| ZECUSDT | 302 | 26% | +0.049 | -0.020 | 0.093 | 0.069 | 0.95 | 20.3 | 81 | -0.3 |

Ends of trades: invalidated 471, target 114, stop 68, time 66. Signals 8490; refused: expected cost too high 7353, no fresh bid and ask 402, own target already reached 8, missed: no fill in time 4, stop too close 3, position already open 1.

Without the cost limit (cannot be traded): +0.080R before costs over 7589 trades.

Own $500 account: -3.22 dollars, 103 trades of 724 offered, largest fall $12.73.

## December 2026

Ten markets, executed prices, indicative only. First look with frozen rules, not confirmation. 300 market-days, 2026-12-01 to 2026-12-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 1033 | 33% | -0.059 | -0.123 | 0.092 | 0.064 | 0.68 | 127.7 | 57 | -5.3 | -0.101 |
| 1.5R | 1033 | 27% | -0.068 | -0.133 | 0.092 | 0.065 | 0.68 | 139.4 | 74 | -3.9 | -0.100 |
| 2R (primary) | 1033 | 24% | -0.074 | -0.139 | 0.092 | 0.065 | 0.68 | 148.1 | 87 | -3.8 | -0.098 |
| OWN | 1033 | 23% | -0.085 | -0.152 | 0.092 | 0.067 | 0.65 | 162.6 | 92 | -5.8 | -0.101 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 1033 | 23% | -0.053 | -0.125 | 0.090 | 0.072 | 0.70 | 135.7 | 86 | -3.5 |
| delay 250 ms | 1032 | 24% | -0.061 | -0.139 | 0.091 | 0.078 | 0.68 | 148.8 | 87 | -3.8 |
| delay 500 ms | 1033 | 24% | -0.074 | -0.139 | 0.092 | 0.065 | 0.68 | 148.1 | 87 | -3.8 |
| delay 1000 ms | 1031 | 25% | -0.092 | -0.146 | 0.094 | 0.053 | 0.67 | 156.6 | 86 | -4.1 |
| high vol | 195 | 26% | -0.010 | -0.081 | 0.082 | 0.071 | 0.82 | 26.3 | 86 | -0.9 |
| mixed | 361 | 20% | -0.151 | -0.209 | 0.093 | 0.058 | 0.55 | 76.3 | 82 | -4.4 |
| range | 477 | 26% | -0.042 | -0.110 | 0.095 | 0.068 | 0.74 | 64.8 | 91 | -2.9 |
| Asia 00-07 | 157 | 18% | -0.148 | -0.255 | 0.093 | 0.108 | 0.48 | 40.4 | 78 | -2.8 |
| Late 21-24 | 149 | 24% | -0.171 | -0.214 | 0.085 | 0.043 | 0.55 | 33.2 | 100 | -2.8 |
| London 07-13 | 222 | 24% | -0.064 | -0.133 | 0.096 | 0.069 | 0.70 | 34.2 | 98 | -2.4 |
| New York 13-21 | 505 | 26% | -0.027 | -0.083 | 0.092 | 0.056 | 0.80 | 56.8 | 81 | -1.8 |
| BTCUSDT | 239 | 23% | -0.059 | -0.146 | 0.101 | 0.087 | 0.67 | 39.3 | 82 | -2.0 |
| CLUSDT | 1 | 0% | -0.911 | -0.710 | 0.020 | -0.201 | 0.00 | 0.7 | 80 | - |
| ETHUSDT | 201 | 23% | -0.100 | -0.189 | 0.096 | 0.090 | 0.56 | 41.2 | 96 | -3.4 |
| HYPEUSDT | 106 | 25% | -0.075 | -0.078 | 0.092 | 0.002 | 0.81 | 13.0 | 89 | -0.9 |
| NVDAUSDT | 19 | 26% | -0.070 | -0.077 | 0.056 | 0.007 | 0.82 | 4.8 | 107 | -0.4 |
| SOLUSDT | 3 | 33% | +0.163 | +0.020 | 0.032 | 0.143 | 1.18 | 0.3 | 241 | 0.1 |
| TSLAUSDT | 14 | 57% | +0.379 | +0.250 | 0.072 | 0.128 | 1.81 | 4.3 | 162 | 0.8 |
| XAGUSDT | 1 | 100% | +0.021 | +0.033 | 0.009 | -0.012 | - | 0.0 | 302 | - |
| XAUUSDT | 107 | 21% | -0.138 | -0.189 | 0.100 | 0.051 | 0.59 | 23.4 | 77 | -2.0 |
| ZECUSDT | 342 | 24% | -0.068 | -0.127 | 0.085 | 0.060 | 0.71 | 48.7 | 81 | -2.8 |

Ends of trades: invalidated 659, target 137, stop 122, time 115. Signals 9298; refused: expected cost too high 7771, no fresh bid and ask 483, three entries in 15 minutes 4, position already open 2, own target already reached 2, missed: price already through the stop 1, open at the end of the data 1, stop too close 1.

Without the cost limit (cannot be traded): +0.056R before costs over 8220 trades.

Own $500 account: -7.50 dollars, 42 trades of 1041 offered, largest fall $7.50, stopped at the safety floor.
