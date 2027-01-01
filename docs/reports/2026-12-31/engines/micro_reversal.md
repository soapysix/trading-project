# Microstructure reversal

**Not promoted: loses after costs in every data set.** Decision on 2027-07-01; 0 trades counted so far. Paper only, Binance prices, not Vest. All costs include the price move while the order waits, which can also be favourable.

One-sided selling over a minute that suddenly fades leaves price stretched and it snaps back.

Entry: over the last minute 75% of volume was aggressive selling and price is 1.5 ATR under the 15-second EMA9; the previous candle's selling has halved from its peak, and now a candle of at least 5 trades closes above the previous high with 60% buying. Stop: under the minute's low. Own target: the EMA9. Exit: selling returns (70% of the last 15 seconds). Unlike absorption, price must have moved a lot here.

Regimes (for longs; mirrored for shorts): range, mixed, high vol. 15-second bias: not used. Primary target: 1R. Longest hold: 90 s. Parameters: `{"window": 12, "sell_share": 0.75, "stretch_atr": 1.5, "fade": 0.5, "buy_share": 0.6, "min_trades": 5, "stop_atr": 0.1}`

## Real quotes 2023-24

BTC, ETH and SOL, 90 market-days, real bid and ask. Retired data, proves nothing. 90 market-days, 2023-06-05 to 2024-03-25.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R (primary) | 80 | 39% | -0.007 | -0.120 | 0.106 | 0.113 | 0.51 | 12.2 | 47 | -2.4 | -0.100 |
| 1.5R | 80 | 39% | -0.007 | -0.128 | 0.106 | 0.121 | 0.47 | 13.0 | 48 | -2.6 | -0.111 |
| 2R | 80 | 39% | +0.001 | -0.120 | 0.106 | 0.121 | 0.51 | 13.0 | 48 | -2.4 | -0.108 |
| OWN | 79 | 44% | -0.014 | -0.123 | 0.105 | 0.109 | 0.43 | 11.1 | 37 | -3.3 | -0.117 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 80 | 39% | -0.012 | -0.123 | 0.106 | 0.111 | 0.50 | 12.3 | 47 | -2.4 |
| delay 250 ms | 80 | 40% | -0.010 | -0.126 | 0.106 | 0.116 | 0.49 | 12.6 | 47 | -2.5 |
| delay 500 ms | 80 | 39% | -0.007 | -0.120 | 0.106 | 0.113 | 0.51 | 12.2 | 47 | -2.4 |
| delay 1000 ms | 80 | 39% | -0.007 | -0.126 | 0.106 | 0.118 | 0.48 | 12.5 | 46 | -2.6 |
| high vol | 14 | 57% | -0.031 | -0.129 | 0.099 | 0.098 | 0.40 | 2.9 | 62 | -1.2 |
| mixed | 35 | 37% | +0.032 | -0.104 | 0.112 | 0.136 | 0.56 | 5.2 | 47 | -1.2 |
| range | 31 | 32% | -0.039 | -0.134 | 0.102 | 0.095 | 0.49 | 5.7 | 39 | -1.9 |
| Asia 00-07 | 18 | 22% | -0.212 | -0.310 | 0.100 | 0.098 | 0.18 | 6.1 | 48 | -3.3 |
| Late 21-24 | 23 | 57% | +0.178 | +0.072 | 0.099 | 0.106 | 1.61 | 1.7 | 47 | 0.9 |
| London 07-13 | 17 | 24% | -0.099 | -0.248 | 0.116 | 0.149 | 0.24 | 4.5 | 48 | -2.8 |
| New York 13-21 | 22 | 45% | +0.039 | -0.066 | 0.110 | 0.106 | 0.66 | 2.8 | 44 | -0.9 |
| BTCUSDT | 28 | 46% | -0.014 | -0.119 | 0.117 | 0.105 | 0.46 | 4.2 | 56 | -1.6 |
| ETHUSDT | 20 | 30% | +0.028 | -0.128 | 0.120 | 0.156 | 0.42 | 4.1 | 38 | -1.3 |
| SOLUSDT | 32 | 38% | -0.022 | -0.116 | 0.088 | 0.093 | 0.58 | 6.8 | 44 | -1.2 |

Ends of trades: rule 57, time 13, target 6, stop 4. Signals 1747; refused: expected cost too high 1637, position already open 24, stop too close 4, own target already reached 1, no fresh bid and ask 1.

Without the cost limit (cannot be traded): +0.027R before costs over 1392 trades.

Own $500 account: -5.61 dollars, 55 trades of 104 offered, largest fall $7.13.

## November 2026

Ten markets, executed prices, indicative only. Retired data, proves nothing. 300 market-days, 2026-11-01 to 2026-11-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R (primary) | 410 | 38% | +0.018 | -0.050 | 0.099 | 0.068 | 0.78 | 27.7 | 42 | -2.2 | -0.082 |
| 1.5R | 409 | 38% | +0.028 | -0.038 | 0.100 | 0.066 | 0.83 | 24.4 | 44 | -1.6 | -0.089 |
| 2R | 408 | 38% | +0.021 | -0.047 | 0.100 | 0.068 | 0.80 | 26.7 | 45 | -2.1 | -0.088 |
| OWN | 399 | 42% | +0.011 | -0.059 | 0.100 | 0.069 | 0.73 | 28.2 | 34 | -2.5 | -0.086 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 411 | 40% | +0.028 | -0.048 | 0.098 | 0.076 | 0.78 | 26.2 | 41 | -2.5 |
| delay 250 ms | 410 | 39% | +0.025 | -0.058 | 0.098 | 0.084 | 0.74 | 31.3 | 42 | -3.0 |
| delay 500 ms | 410 | 38% | +0.018 | -0.050 | 0.099 | 0.068 | 0.78 | 27.7 | 42 | -2.2 |
| delay 1000 ms | 408 | 39% | +0.014 | -0.055 | 0.100 | 0.070 | 0.76 | 28.9 | 42 | -2.5 |
| high vol | 36 | 50% | +0.097 | +0.008 | 0.090 | 0.089 | 1.03 | 3.1 | 41 | 0.1 |
| mixed | 170 | 43% | +0.018 | -0.036 | 0.099 | 0.055 | 0.84 | 12.1 | 42 | -1.0 |
| range | 204 | 32% | +0.005 | -0.071 | 0.101 | 0.076 | 0.66 | 15.4 | 42 | -2.7 |
| Asia 00-07 | 66 | 47% | +0.126 | +0.059 | 0.100 | 0.066 | 1.30 | 6.7 | 40 | 0.8 |
| Late 21-24 | 68 | 38% | -0.026 | -0.105 | 0.094 | 0.079 | 0.60 | 9.8 | 40 | -1.9 |
| London 07-13 | 111 | 34% | +0.011 | -0.064 | 0.101 | 0.076 | 0.69 | 9.0 | 44 | -1.7 |
| New York 13-21 | 165 | 38% | -0.002 | -0.061 | 0.100 | 0.060 | 0.74 | 14.0 | 42 | -1.6 |
| BTCUSDT | 54 | 28% | -0.094 | -0.199 | 0.122 | 0.105 | 0.34 | 11.7 | 42 | -3.0 |
| ETHUSDT | 76 | 45% | +0.059 | -0.027 | 0.116 | 0.086 | 0.86 | 5.5 | 49 | -0.5 |
| HYPEUSDT | 87 | 37% | +0.099 | +0.051 | 0.096 | 0.048 | 1.29 | 4.2 | 39 | 0.7 |
| NVDAUSDT | 5 | 80% | +0.384 | +0.247 | 0.060 | 0.137 | 1.82 | 1.5 | 32 | - |
| SOLUSDT | 2 | 0% | -0.183 | -0.235 | 0.051 | 0.052 | 0.00 | 0.5 | 65 | - |
| TSLAUSDT | 1 | 100% | +0.347 | +0.252 | 0.069 | 0.095 | - | 0.0 | 91 | - |
| XAUUSDT | 50 | 34% | -0.042 | -0.128 | 0.100 | 0.086 | 0.53 | 7.9 | 32 | -1.4 |
| ZECUSDT | 135 | 40% | -0.002 | -0.050 | 0.085 | 0.048 | 0.78 | 11.2 | 43 | -1.3 |

Ends of trades: rule 282, time 53, target 49, stop 26. Signals 4097; refused: expected cost too high 3259, no fresh bid and ask 261, position already open 127, own target already reached 24, stop too close 12, missed: no fill in time 3, missed: price already through the stop 1.

Without the cost limit (cannot be traded): +0.082R before costs over 2752 trades.

Own $500 account: -7.59 dollars, 114 trades of 541 offered, largest fall $8.13, stopped at the safety floor.

## December 2026

Ten markets, executed prices, indicative only. First look with frozen rules, not confirmation. 300 market-days, 2026-12-01 to 2026-12-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R (primary) | 386 | 36% | +0.018 | -0.059 | 0.094 | 0.076 | 0.74 | 23.3 | 41 | -2.1 | -0.100 |
| 1.5R | 385 | 36% | +0.024 | -0.050 | 0.094 | 0.074 | 0.78 | 21.5 | 42 | -1.8 | -0.095 |
| 2R | 385 | 36% | +0.024 | -0.050 | 0.094 | 0.074 | 0.78 | 21.4 | 43 | -1.8 | -0.097 |
| OWN | 384 | 40% | +0.006 | -0.073 | 0.094 | 0.079 | 0.66 | 30.8 | 31 | -2.8 | -0.092 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 385 | 37% | +0.022 | -0.057 | 0.094 | 0.079 | 0.74 | 23.1 | 40 | -2.3 |
| delay 250 ms | 386 | 36% | +0.017 | -0.060 | 0.094 | 0.077 | 0.73 | 24.1 | 40 | -2.2 |
| delay 500 ms | 386 | 36% | +0.018 | -0.059 | 0.094 | 0.076 | 0.74 | 23.3 | 41 | -2.1 |
| delay 1000 ms | 385 | 37% | +0.010 | -0.063 | 0.094 | 0.073 | 0.72 | 25.2 | 41 | -2.5 |
| high vol | 36 | 53% | +0.261 | +0.193 | 0.087 | 0.068 | 2.16 | 3.0 | 46 | 1.5 |
| mixed | 171 | 39% | +0.044 | -0.037 | 0.098 | 0.082 | 0.82 | 10.6 | 44 | -0.9 |
| range | 179 | 30% | -0.056 | -0.129 | 0.092 | 0.073 | 0.48 | 24.0 | 36 | -4.6 |
| Asia 00-07 | 75 | 35% | -0.011 | -0.077 | 0.092 | 0.066 | 0.66 | 6.2 | 44 | -1.7 |
| Late 21-24 | 72 | 43% | +0.114 | +0.040 | 0.090 | 0.075 | 1.23 | 3.1 | 40 | 0.7 |
| London 07-13 | 112 | 27% | -0.062 | -0.144 | 0.097 | 0.082 | 0.47 | 16.2 | 38 | -4.1 |
| New York 13-21 | 127 | 42% | +0.051 | -0.028 | 0.096 | 0.079 | 0.87 | 10.3 | 41 | -0.5 |
| BTCUSDT | 62 | 35% | +0.049 | -0.036 | 0.106 | 0.085 | 0.85 | 6.7 | 47 | -0.5 |
| ETHUSDT | 77 | 32% | +0.033 | -0.068 | 0.106 | 0.101 | 0.71 | 5.8 | 45 | -1.2 |
| HYPEUSDT | 92 | 36% | -0.003 | -0.059 | 0.094 | 0.056 | 0.69 | 7.1 | 31 | -1.2 |
| NVDAUSDT | 1 | 100% | +0.193 | +0.133 | 0.072 | 0.059 | - | 0.0 | 64 | - |
| SOLUSDT | 5 | 60% | +0.149 | +0.067 | 0.040 | 0.083 | 2.08 | 0.3 | 55 | 0.7 |
| TSLAUSDT | 3 | 67% | +0.022 | -0.020 | 0.080 | 0.042 | 0.94 | 1.0 | 27 | -0.0 |
| XAUUSDT | 41 | 46% | +0.125 | +0.054 | 0.095 | 0.071 | 1.28 | 2.7 | 32 | 0.5 |
| ZECUSDT | 105 | 33% | -0.043 | -0.118 | 0.082 | 0.075 | 0.55 | 12.6 | 45 | -2.3 |

Ends of trades: rule 279, time 41, target 41, stop 25. Signals 3052; refused: expected cost too high 2262, no fresh bid and ask 247, position already open 126, stop too close 16, own target already reached 12, missed: no fill in time 3.

Without the cost limit (cannot be traded): +0.053R before costs over 1969 trades.

Own $500 account: -7.55 dollars, 92 trades of 515 offered, largest fall $7.55, stopped at the safety floor.
