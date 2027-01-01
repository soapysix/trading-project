# VWAP reclaim

**Not promoted: loses after costs in every data set.** Decision on 2027-07-01; 0 trades counted so far. Paper only, Binance prices, not Vest. All costs include the price move while the order waits, which can also be favourable.

When price recovers the average price paid, recent sellers are under water and buy back.

Entry: price spent most of the last 5 minutes under the rolling two-hour VWAP (at least 1 ATR away at some point), crossed it, and the next candle also closes above it with 60% buying. Stop: under the lowest price of the last minute. Own target: one standard deviation above VWAP. Exit: a close 0.25 ATR below VWAP. VWAP uses real traded volume.

Regimes (for longs; mirrored for shorts): trend up, mixed, range. 15-second bias: must not oppose. Primary target: 1.5R. Longest hold: 600 s. Parameters: `{"below": 48, "window": 60, "away_atr": 1.0, "buy_share": 0.6, "stop_atr": 0.1, "lose_atr": 0.25}`

## Real quotes 2023-24

BTC, ETH and SOL, 90 market-days, real bid and ask. Retired data, proves nothing. 90 market-days, 2023-06-05 to 2024-03-25.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 918 | 34% | +0.025 | -0.065 | 0.091 | 0.090 | 0.81 | 74.0 | 133 | -2.2 | -0.106 |
| 1.5R (primary) | 899 | 27% | +0.019 | -0.075 | 0.091 | 0.094 | 0.80 | 84.4 | 175 | -2.2 | -0.096 |
| 2R | 887 | 24% | -0.011 | -0.105 | 0.091 | 0.094 | 0.74 | 100.1 | 208 | -2.8 | -0.093 |
| OWN | 923 | 42% | +0.000 | -0.084 | 0.091 | 0.084 | 0.72 | 80.3 | 88 | -3.8 | -0.094 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 911 | 28% | +0.027 | -0.071 | 0.090 | 0.098 | 0.81 | 81.7 | 177 | -2.4 |
| delay 250 ms | 900 | 28% | +0.025 | -0.074 | 0.091 | 0.099 | 0.81 | 83.5 | 174 | -2.4 |
| delay 500 ms | 899 | 27% | +0.019 | -0.075 | 0.091 | 0.094 | 0.80 | 84.4 | 175 | -2.2 |
| delay 1000 ms | 899 | 28% | +0.009 | -0.071 | 0.092 | 0.080 | 0.81 | 76.8 | 177 | -2.3 |
| mixed | 253 | 29% | +0.050 | -0.057 | 0.092 | 0.107 | 0.85 | 24.0 | 171 | -1.1 |
| range | 586 | 26% | -0.006 | -0.093 | 0.090 | 0.087 | 0.76 | 65.2 | 174 | -2.4 |
| trend down | 33 | 39% | +0.226 | +0.100 | 0.092 | 0.126 | 1.30 | 2.7 | 224 | 0.6 |
| trend up | 27 | 30% | +0.018 | -0.069 | 0.095 | 0.087 | 0.85 | 6.3 | 177 | -0.4 |
| Asia 00-07 | 159 | 30% | +0.092 | -0.011 | 0.089 | 0.102 | 0.97 | 13.6 | 181 | -0.2 |
| Late 21-24 | 115 | 34% | +0.111 | +0.005 | 0.094 | 0.106 | 1.01 | 12.5 | 187 | 0.1 |
| London 07-13 | 219 | 23% | -0.078 | -0.146 | 0.091 | 0.068 | 0.64 | 32.0 | 177 | -2.7 |
| New York 13-21 | 406 | 27% | +0.017 | -0.084 | 0.091 | 0.101 | 0.78 | 46.2 | 168 | -2.0 |
| BTCUSDT | 189 | 31% | +0.079 | -0.028 | 0.105 | 0.107 | 0.92 | 20.4 | 198 | -0.4 |
| ETHUSDT | 217 | 20% | -0.087 | -0.201 | 0.103 | 0.114 | 0.50 | 43.6 | 170 | -2.8 |
| SOLUSDT | 493 | 29% | +0.042 | -0.037 | 0.080 | 0.080 | 0.90 | 39.5 | 168 | -1.0 |

Ends of trades: rule 608, target 192, time 77, stop 22. Signals 3922; refused: expected cost too high 2899, position already open 111, three entries in 15 minutes 5, no fresh bid and ask 4, own target already reached 3, open at the end of the data 1.

Without the cost limit (cannot be traded): +0.018R before costs over 3201 trades.

Own $500 account: +6.38 dollars, 100 trades of 1016 offered, largest fall $9.03.

## November 2026

Ten markets, executed prices, indicative only. Retired data, proves nothing. 300 market-days, 2026-11-01 to 2026-11-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 2627 | 33% | +0.010 | -0.059 | 0.081 | 0.070 | 0.82 | 162.2 | 133 | -3.8 | -0.061 |
| 1.5R (primary) | 2597 | 27% | +0.003 | -0.066 | 0.081 | 0.069 | 0.82 | 183.0 | 176 | -3.8 | -0.063 |
| 2R | 2588 | 25% | +0.006 | -0.064 | 0.081 | 0.070 | 0.83 | 179.0 | 200 | -3.2 | -0.069 |
| OWN | 2627 | 40% | -0.018 | -0.085 | 0.081 | 0.068 | 0.71 | 228.9 | 87 | -5.7 | -0.068 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 2597 | 27% | +0.007 | -0.065 | 0.081 | 0.072 | 0.82 | 180.8 | 174 | -3.6 |
| delay 250 ms | 2599 | 27% | +0.006 | -0.065 | 0.081 | 0.071 | 0.82 | 179.8 | 175 | -3.7 |
| delay 500 ms | 2597 | 27% | +0.003 | -0.066 | 0.081 | 0.069 | 0.82 | 183.0 | 176 | -3.8 |
| delay 1000 ms | 2598 | 27% | -0.003 | -0.069 | 0.081 | 0.066 | 0.81 | 189.6 | 177 | -4.2 |
| mixed | 763 | 27% | -0.002 | -0.071 | 0.080 | 0.069 | 0.81 | 56.2 | 183 | -2.1 |
| range | 1606 | 27% | +0.015 | -0.054 | 0.081 | 0.068 | 0.85 | 101.6 | 174 | -2.8 |
| trend down | 110 | 25% | -0.020 | -0.109 | 0.083 | 0.089 | 0.73 | 18.5 | 160 | -1.3 |
| trend up | 118 | 24% | -0.091 | -0.159 | 0.080 | 0.068 | 0.62 | 22.6 | 161 | -2.1 |
| Asia 00-07 | 461 | 26% | -0.016 | -0.088 | 0.086 | 0.073 | 0.76 | 47.8 | 185 | -2.9 |
| Late 21-24 | 272 | 28% | +0.018 | -0.042 | 0.082 | 0.061 | 0.88 | 20.6 | 185 | -0.9 |
| London 07-13 | 677 | 26% | -0.004 | -0.078 | 0.086 | 0.075 | 0.79 | 61.5 | 183 | -3.1 |
| New York 13-21 | 1187 | 27% | +0.012 | -0.055 | 0.076 | 0.067 | 0.85 | 70.5 | 166 | -2.1 |
| BTCUSDT | 293 | 25% | -0.023 | -0.127 | 0.107 | 0.104 | 0.66 | 40.4 | 191 | -3.3 |
| CLUSDT | 29 | 38% | +0.185 | +0.169 | 0.017 | 0.016 | 1.91 | 1.7 | 302 | 1.5 |
| ETHUSDT | 344 | 24% | -0.009 | -0.100 | 0.099 | 0.091 | 0.73 | 35.3 | 161 | -2.6 |
| HYPEUSDT | 473 | 26% | -0.026 | -0.090 | 0.084 | 0.064 | 0.75 | 42.7 | 180 | -2.5 |
| NVDAUSDT | 123 | 36% | +0.159 | +0.092 | 0.062 | 0.067 | 1.30 | 5.4 | 233 | 1.4 |
| SOLUSDT | 37 | 22% | -0.051 | -0.080 | 0.043 | 0.030 | 0.73 | 3.5 | 212 | -0.8 |
| TSLAUSDT | 70 | 30% | +0.024 | -0.013 | 0.078 | 0.037 | 0.96 | 4.0 | 197 | -0.2 |
| XAGUSDT | 3 | 67% | +0.013 | -0.039 | 0.011 | 0.052 | 0.61 | 0.3 | 410 | -0.3 |
| XAUUSDT | 459 | 25% | -0.036 | -0.104 | 0.079 | 0.068 | 0.74 | 55.7 | 168 | -3.0 |
| ZECUSDT | 766 | 28% | +0.030 | -0.028 | 0.069 | 0.058 | 0.93 | 37.9 | 160 | -0.9 |

Ends of trades: rule 1784, target 506, time 241, stop 66. Signals 10981; refused: expected cost too high 6579, no fresh bid and ask 1505, position already open 207, stop too close 42, own target already reached 22, three entries in 15 minutes 14, missed: no fill in time 11, open at the end of the data 4.

Without the cost limit (cannot be traded): +0.026R before costs over 7533 trades.

Own $500 account: -7.50 dollars, 74 trades of 2833 offered, largest fall $7.50, stopped at the safety floor.

## December 2026

Ten markets, executed prices, indicative only. First look with frozen rules, not confirmation. 300 market-days, 2026-12-01 to 2026-12-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 2413 | 34% | +0.033 | -0.037 | 0.081 | 0.070 | 0.89 | 104.0 | 133 | -2.7 | -0.051 |
| 1.5R (primary) | 2372 | 28% | +0.017 | -0.054 | 0.081 | 0.071 | 0.85 | 132.2 | 181 | -2.8 | -0.060 |
| 2R | 2350 | 25% | +0.005 | -0.066 | 0.081 | 0.071 | 0.83 | 156.7 | 208 | -3.4 | -0.059 |
| OWN | 2421 | 41% | +0.001 | -0.067 | 0.081 | 0.067 | 0.77 | 164.5 | 88 | -4.5 | -0.058 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 2368 | 27% | +0.021 | -0.053 | 0.081 | 0.075 | 0.85 | 128.6 | 180 | -2.7 |
| delay 250 ms | 2370 | 28% | +0.018 | -0.054 | 0.081 | 0.073 | 0.85 | 129.9 | 180 | -2.8 |
| delay 500 ms | 2372 | 28% | +0.017 | -0.054 | 0.081 | 0.071 | 0.85 | 132.2 | 181 | -2.8 |
| delay 1000 ms | 2371 | 28% | +0.021 | -0.048 | 0.081 | 0.069 | 0.87 | 124.7 | 181 | -2.4 |
| mixed | 643 | 29% | +0.033 | -0.037 | 0.080 | 0.070 | 0.90 | 34.7 | 187 | -1.2 |
| range | 1539 | 27% | +0.012 | -0.060 | 0.082 | 0.072 | 0.84 | 100.7 | 181 | -2.6 |
| trend down | 120 | 25% | +0.005 | -0.066 | 0.080 | 0.071 | 0.83 | 12.8 | 151 | -1.1 |
| trend up | 70 | 24% | -0.017 | -0.069 | 0.071 | 0.052 | 0.82 | 8.1 | 165 | -0.7 |
| Asia 00-07 | 412 | 29% | +0.016 | -0.060 | 0.081 | 0.075 | 0.84 | 29.0 | 199 | -1.9 |
| Late 21-24 | 263 | 23% | -0.058 | -0.129 | 0.084 | 0.071 | 0.65 | 36.7 | 175 | -2.7 |
| London 07-13 | 703 | 29% | +0.059 | -0.017 | 0.086 | 0.076 | 0.95 | 21.9 | 181 | -0.5 |
| New York 13-21 | 994 | 27% | +0.007 | -0.059 | 0.077 | 0.066 | 0.84 | 59.9 | 174 | -2.3 |
| BTCUSDT | 422 | 26% | +0.005 | -0.084 | 0.097 | 0.089 | 0.77 | 44.0 | 179 | -1.6 |
| CLUSDT | 6 | 17% | -0.213 | -0.149 | 0.017 | -0.064 | 0.37 | 0.9 | 155 | -1.1 |
| ETHUSDT | 390 | 30% | +0.053 | -0.040 | 0.095 | 0.092 | 0.89 | 20.5 | 193 | -1.1 |
| HYPEUSDT | 424 | 25% | -0.031 | -0.091 | 0.081 | 0.060 | 0.76 | 40.6 | 180 | -2.8 |
| NVDAUSDT | 54 | 13% | -0.172 | -0.228 | 0.061 | 0.057 | 0.38 | 12.3 | 161 | -2.4 |
| SOLUSDT | 31 | 23% | -0.026 | -0.042 | 0.039 | 0.016 | 0.85 | 5.0 | 216 | -0.2 |
| TSLAUSDT | 37 | 19% | -0.126 | -0.164 | 0.082 | 0.038 | 0.52 | 7.9 | 210 | -1.8 |
| XAGUSDT | 1 | 0% | -0.513 | -0.480 | 0.010 | -0.033 | 0.00 | 0.5 | 24 | - |
| XAUUSDT | 404 | 31% | +0.063 | -0.008 | 0.075 | 0.071 | 0.98 | 20.1 | 187 | -0.2 |
| ZECUSDT | 603 | 29% | +0.034 | -0.025 | 0.069 | 0.059 | 0.93 | 29.0 | 168 | -0.8 |

Ends of trades: rule 1605, target 482, time 215, stop 70. Signals 10234; refused: expected cost too high 5954, no fresh bid and ask 1580, position already open 239, stop too close 33, own target already reached 28, missed: no fill in time 11, three entries in 15 minutes 10, open at the end of the data 6, missed: price already through the stop 1.

Without the cost limit (cannot be traded): +0.041R before costs over 6767 trades.

Own $500 account: -0.40 dollars, 114 trades of 2639 offered, largest fall $7.52.
