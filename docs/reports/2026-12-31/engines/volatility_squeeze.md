# Volatility squeeze

**Not promoted: unproven.** Decision on 2027-07-01; 0 trades counted so far. Paper only, Binance prices, not Vest. All costs include the price move while the order waits, which can also be favourable.

Very quiet periods end in a directional move.

Entry: for at least 6 of the last 8 fifteen-second candles the Bollinger bands were inside the Keltner channel; then a close above the upper band on double volume. Stop: the middle band. Own target: one full band width. Exit: a close below the middle band.

Regimes (for longs; mirrored for shorts): range, mixed. 15-second bias: not used. Primary target: 2R. Longest hold: 300 s. Parameters: `{"quiet": 6, "volume_x": 2.0}`

## Real quotes 2023-24

BTC, ETH and SOL, 90 market-days, real bid and ask. Retired data, proves nothing. 90 market-days, 2023-06-05 to 2024-03-25.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 167 | 53% | +0.192 | +0.056 | 0.089 | 0.136 | 1.15 | 6.8 | 82 | 1.0 | -0.029 |
| 1.5R | 165 | 44% | +0.195 | +0.063 | 0.089 | 0.131 | 1.15 | 10.4 | 111 | 0.8 | -0.015 |
| 2R (primary) | 165 | 40% | +0.187 | +0.059 | 0.089 | 0.127 | 1.13 | 10.8 | 132 | 0.8 | +0.007 |
| OWN | 166 | 44% | +0.171 | +0.042 | 0.089 | 0.129 | 1.10 | 10.6 | 109 | 0.7 | -0.012 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 165 | 39% | +0.181 | +0.075 | 0.091 | 0.106 | 1.17 | 10.3 | 131 | 1.0 |
| delay 250 ms | 165 | 40% | +0.191 | +0.060 | 0.090 | 0.131 | 1.13 | 11.1 | 131 | 0.8 |
| delay 500 ms | 165 | 40% | +0.187 | +0.059 | 0.089 | 0.127 | 1.13 | 10.8 | 132 | 0.8 |
| delay 1000 ms | 165 | 41% | +0.207 | +0.076 | 0.089 | 0.131 | 1.17 | 11.0 | 131 | 0.8 |
| mixed | 57 | 32% | +0.076 | -0.049 | 0.082 | 0.124 | 0.90 | 7.0 | 132 | -0.3 |
| range | 108 | 44% | +0.246 | +0.116 | 0.093 | 0.129 | 1.28 | 10.2 | 132 | 1.5 |
| Asia 00-07 | 18 | 33% | +0.012 | -0.128 | 0.089 | 0.140 | 0.77 | 5.2 | 116 | -0.3 |
| Late 21-24 | 20 | 45% | +0.233 | +0.125 | 0.091 | 0.108 | 1.31 | 3.5 | 154 | 0.5 |
| London 07-13 | 32 | 41% | +0.172 | +0.065 | 0.093 | 0.107 | 1.13 | 5.8 | 132 | 0.3 |
| New York 13-21 | 95 | 40% | +0.215 | +0.079 | 0.088 | 0.136 | 1.18 | 10.1 | 131 | 0.9 |
| BTCUSDT | 10 | 50% | +0.037 | -0.061 | 0.101 | 0.098 | 0.82 | 2.4 | 173 | -0.6 |
| ETHUSDT | 9 | 22% | -0.082 | -0.201 | 0.096 | 0.119 | 0.68 | 3.9 | 134 | - |
| SOLUSDT | 146 | 40% | +0.214 | +0.084 | 0.088 | 0.130 | 1.19 | 10.6 | 129 | 1.0 |

Ends of trades: rule 81, target 41, stop 31, time 12. Signals 538; refused: expected cost too high 352, position already open 16, no fresh bid and ask 4, stop too close 1.

Without the cost limit (cannot be traded): +0.134R before costs over 479 trades.

Own $500 account: -0.53 dollars, 58 trades of 181 offered, largest fall $11.37.

## November 2026

Ten markets, executed prices, indicative only. Retired data, proves nothing. 300 market-days, 2026-11-01 to 2026-11-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 424 | 45% | +0.043 | -0.048 | 0.089 | 0.091 | 0.89 | 34.0 | 91 | -1.1 | -0.038 |
| 1.5R | 424 | 39% | +0.068 | -0.009 | 0.089 | 0.077 | 0.98 | 18.8 | 114 | -0.2 | -0.042 |
| 2R (primary) | 424 | 35% | +0.085 | +0.008 | 0.089 | 0.076 | 1.02 | 19.2 | 133 | 0.1 | -0.047 |
| OWN | 424 | 38% | +0.038 | -0.032 | 0.089 | 0.070 | 0.93 | 30.1 | 111 | -0.6 | -0.050 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 425 | 35% | +0.094 | +0.013 | 0.089 | 0.081 | 1.03 | 18.3 | 131 | 0.3 |
| delay 250 ms | 425 | 35% | +0.086 | +0.010 | 0.089 | 0.076 | 1.02 | 20.5 | 132 | 0.2 |
| delay 500 ms | 424 | 35% | +0.085 | +0.008 | 0.089 | 0.076 | 1.02 | 19.2 | 133 | 0.1 |
| delay 1000 ms | 424 | 35% | +0.059 | -0.010 | 0.090 | 0.070 | 0.98 | 26.2 | 135 | -0.2 |
| mixed | 150 | 39% | +0.093 | +0.028 | 0.089 | 0.066 | 1.06 | 10.7 | 135 | 0.3 |
| range | 274 | 34% | +0.080 | -0.002 | 0.089 | 0.082 | 1.00 | 15.1 | 131 | -0.0 |
| Asia 00-07 | 62 | 29% | -0.051 | -0.139 | 0.092 | 0.088 | 0.75 | 15.8 | 123 | -1.0 |
| Late 21-24 | 33 | 48% | +0.306 | +0.204 | 0.085 | 0.103 | 1.49 | 4.6 | 162 | 1.1 |
| London 07-13 | 95 | 35% | +0.105 | +0.041 | 0.097 | 0.064 | 1.08 | 10.8 | 134 | 0.3 |
| New York 13-21 | 234 | 35% | +0.081 | +0.006 | 0.086 | 0.075 | 1.01 | 14.5 | 130 | 0.1 |
| BTCUSDT | 21 | 19% | -0.261 | -0.409 | 0.122 | 0.149 | 0.40 | 9.8 | 125 | -2.0 |
| ETHUSDT | 39 | 46% | +0.295 | +0.182 | 0.101 | 0.113 | 1.47 | 6.5 | 157 | 0.9 |
| HYPEUSDT | 44 | 41% | +0.086 | +0.020 | 0.089 | 0.067 | 1.04 | 6.9 | 144 | 0.1 |
| NVDAUSDT | 10 | 40% | +0.243 | +0.118 | 0.060 | 0.126 | 1.38 | 1.4 | 215 | 0.4 |
| TSLAUSDT | 6 | 33% | +0.221 | +0.166 | 0.090 | 0.055 | 1.40 | 2.5 | 140 | 0.3 |
| XAUUSDT | 47 | 30% | +0.100 | -0.012 | 0.088 | 0.113 | 0.98 | 7.9 | 135 | -0.1 |
| ZECUSDT | 257 | 35% | +0.068 | +0.010 | 0.086 | 0.059 | 1.02 | 18.1 | 124 | 0.1 |

Ends of trades: rule 199, target 102, stop 96, time 27. Signals 2807; refused: expected cost too high 1991, no fresh bid and ask 228, stop too close 144, position already open 14, own target already reached 2, three entries in 15 minutes 2, missed: price already through the stop 1, open at the end of the data 1.

Without the cost limit (cannot be traded): +0.131R before costs over 2119 trades.

Own $500 account: -7.51 dollars, 20 trades of 442 offered, largest fall $8.44, stopped at the safety floor.

## December 2026

Ten markets, executed prices, indicative only. First look with frozen rules, not confirmation. 300 market-days, 2026-12-01 to 2026-12-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R | 497 | 49% | +0.101 | +0.037 | 0.084 | 0.063 | 1.09 | 12.3 | 88 | 1.1 | -0.034 |
| 1.5R | 493 | 41% | +0.135 | +0.061 | 0.085 | 0.074 | 1.14 | 22.7 | 111 | 1.5 | -0.047 |
| 2R (primary) | 492 | 36% | +0.119 | +0.055 | 0.085 | 0.064 | 1.12 | 24.9 | 130 | 1.0 | -0.052 |
| OWN | 492 | 41% | +0.121 | +0.063 | 0.085 | 0.058 | 1.14 | 23.8 | 109 | 1.3 | -0.051 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 492 | 35% | +0.108 | +0.032 | 0.084 | 0.076 | 1.07 | 32.7 | 130 | 0.6 |
| delay 250 ms | 492 | 35% | +0.112 | +0.045 | 0.085 | 0.068 | 1.09 | 29.3 | 130 | 0.8 |
| delay 500 ms | 492 | 36% | +0.119 | +0.055 | 0.085 | 0.064 | 1.12 | 24.9 | 130 | 1.0 |
| delay 1000 ms | 491 | 36% | +0.119 | +0.061 | 0.086 | 0.058 | 1.13 | 24.6 | 128 | 1.1 |
| mixed | 189 | 41% | +0.215 | +0.159 | 0.083 | 0.056 | 1.36 | 9.9 | 125 | 1.9 |
| range | 303 | 33% | +0.058 | -0.011 | 0.086 | 0.069 | 0.98 | 23.9 | 133 | -0.2 |
| Asia 00-07 | 64 | 34% | +0.110 | -0.018 | 0.091 | 0.129 | 0.96 | 9.9 | 124 | -0.1 |
| Late 21-24 | 61 | 43% | +0.314 | +0.213 | 0.073 | 0.101 | 1.55 | 3.4 | 139 | 1.7 |
| London 07-13 | 112 | 37% | +0.149 | +0.140 | 0.090 | 0.009 | 1.32 | 12.1 | 131 | 1.2 |
| New York 13-21 | 255 | 35% | +0.060 | -0.002 | 0.083 | 0.063 | 1.00 | 22.8 | 129 | -0.0 |
| BTCUSDT | 90 | 39% | +0.176 | +0.073 | 0.099 | 0.103 | 1.15 | 11.0 | 121 | 0.6 |
| ETHUSDT | 59 | 29% | -0.013 | -0.142 | 0.098 | 0.130 | 0.73 | 13.1 | 128 | -1.2 |
| HYPEUSDT | 66 | 35% | +0.054 | -0.009 | 0.084 | 0.063 | 0.98 | 10.3 | 153 | -0.1 |
| NVDAUSDT | 3 | 67% | +0.073 | +0.466 | 0.054 | -0.393 | 2.58 | 0.9 | 188 | 0.6 |
| SOLUSDT | 5 | 60% | +0.563 | +0.447 | 0.034 | 0.115 | 3.91 | 0.8 | 197 | 0.7 |
| TSLAUSDT | 3 | 0% | -0.611 | -0.755 | 0.072 | 0.144 | 0.00 | 2.3 | 110 | -2.6 |
| XAUUSDT | 41 | 37% | +0.111 | +0.071 | 0.095 | 0.040 | 1.15 | 6.1 | 109 | 0.5 |
| ZECUSDT | 225 | 37% | +0.151 | +0.111 | 0.076 | 0.039 | 1.25 | 8.2 | 129 | 1.4 |

Ends of trades: rule 246, target 121, stop 98, time 27. Signals 2968; refused: expected cost too high 2150, no fresh bid and ask 206, stop too close 80, position already open 35, own target already reached 4, three entries in 15 minutes 1.

Without the cost limit (cannot be traded): +0.109R before costs over 2362 trades.

Own $500 account: +12.21 dollars, 101 trades of 528 offered, largest fall $9.58.
