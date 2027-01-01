# Range reversal

**Not promoted: loses after costs in every data set.** Decision on 2027-07-01; 0 trades counted so far. Paper only, Binance prices, not Vest. All costs include the price move while the order waits, which can also be favourable.

In a sideways market the edges of the range are defended, so price returns to the middle.

Entry: a 10-minute range at least 3 ATR high; price dips into its lowest tenth and closes back out above the previous candle's high. Stop: 0.3 ATR below the range. Own target: the middle of the range. Exit: a close below the range low.

Regimes (for longs; mirrored for shorts): range. 15-second bias: not used. Primary target: 1R. Longest hold: 600 s. Parameters: `{"window": 120, "width_atr": 3.0, "edge": 0.1, "stop_atr": 0.3}`

## Real quotes 2023-24

BTC, ETH and SOL, 90 market-days, real bid and ask. Retired data, proves nothing. 90 market-days, 2023-06-05 to 2024-03-25.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R (primary) | 1958 | 44% | -0.004 | -0.110 | 0.101 | 0.106 | 0.77 | 224.7 | 129 | -4.8 | -0.112 |
| 1.5R | 1927 | 36% | +0.004 | -0.107 | 0.101 | 0.111 | 0.80 | 217.3 | 183 | -4.0 | -0.111 |
| 2R | 1898 | 32% | +0.006 | -0.108 | 0.101 | 0.113 | 0.81 | 227.2 | 223 | -3.9 | -0.113 |
| OWN | 1933 | 39% | -0.014 | -0.122 | 0.101 | 0.108 | 0.76 | 245.0 | 154 | -5.3 | -0.110 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 1958 | 44% | -0.002 | -0.119 | 0.101 | 0.117 | 0.75 | 238.4 | 125 | -5.4 |
| delay 250 ms | 1957 | 44% | -0.007 | -0.115 | 0.101 | 0.107 | 0.76 | 233.3 | 128 | -5.1 |
| delay 500 ms | 1958 | 44% | -0.004 | -0.110 | 0.101 | 0.106 | 0.77 | 224.7 | 129 | -4.8 |
| delay 1000 ms | 1961 | 43% | -0.012 | -0.112 | 0.102 | 0.100 | 0.77 | 232.1 | 131 | -4.7 |
| range | 1958 | 44% | -0.004 | -0.110 | 0.101 | 0.106 | 0.77 | 224.7 | 129 | -4.8 |
| Asia 00-07 | 347 | 43% | -0.008 | -0.104 | 0.101 | 0.096 | 0.78 | 39.6 | 117 | -2.6 |
| Late 21-24 | 254 | 39% | -0.064 | -0.187 | 0.100 | 0.123 | 0.64 | 50.3 | 133 | -4.2 |
| London 07-13 | 430 | 40% | -0.056 | -0.162 | 0.103 | 0.107 | 0.68 | 76.9 | 128 | -4.2 |
| New York 13-21 | 927 | 47% | +0.037 | -0.066 | 0.101 | 0.104 | 0.85 | 78.5 | 132 | -1.9 |
| BTCUSDT | 357 | 43% | -0.025 | -0.145 | 0.116 | 0.120 | 0.70 | 57.7 | 136 | -3.0 |
| ETHUSDT | 372 | 41% | -0.055 | -0.165 | 0.117 | 0.109 | 0.67 | 61.3 | 135 | -3.5 |
| SOLUSDT | 1229 | 45% | +0.017 | -0.083 | 0.092 | 0.100 | 0.82 | 116.5 | 125 | -4.2 |

Ends of trades: target 836, invalidated 834, stop 250, time 38. Signals 20016; refused: expected cost too high 15815, position already open 1791, three entries in 15 minutes 439, open at the end of the data 8, no fresh bid and ask 5.

Without the cost limit (cannot be traded): -0.007R before costs over 8727 trades.

Own $500 account: -7.50 dollars, 34 trades of 4196 offered, largest fall $9.48, stopped at the safety floor.

## November 2026

Ten markets, executed prices, indicative only. Retired data, proves nothing. 300 market-days, 2026-11-01 to 2026-11-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R (primary) | 5841 | 45% | +0.013 | -0.067 | 0.098 | 0.080 | 0.85 | 407.2 | 118 | -5.9 | -0.064 |
| 1.5R | 5738 | 37% | +0.018 | -0.065 | 0.098 | 0.082 | 0.88 | 396.3 | 167 | -5.1 | -0.068 |
| 2R | 5681 | 33% | +0.025 | -0.058 | 0.098 | 0.083 | 0.90 | 342.1 | 204 | -3.9 | -0.064 |
| OWN | 5752 | 39% | +0.019 | -0.062 | 0.098 | 0.082 | 0.88 | 376.3 | 145 | -4.6 | -0.070 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 5840 | 45% | +0.024 | -0.056 | 0.097 | 0.080 | 0.87 | 352.4 | 115 | -4.7 |
| delay 250 ms | 5840 | 45% | +0.020 | -0.064 | 0.097 | 0.084 | 0.86 | 388.4 | 117 | -5.4 |
| delay 500 ms | 5841 | 45% | +0.013 | -0.067 | 0.098 | 0.080 | 0.85 | 407.2 | 118 | -5.9 |
| delay 1000 ms | 5841 | 45% | +0.015 | -0.060 | 0.098 | 0.076 | 0.87 | 375.6 | 118 | -5.0 |
| range | 5841 | 45% | +0.013 | -0.067 | 0.098 | 0.080 | 0.85 | 407.2 | 118 | -5.9 |
| Asia 00-07 | 1190 | 47% | +0.058 | -0.029 | 0.102 | 0.087 | 0.93 | 57.5 | 118 | -1.1 |
| Late 21-24 | 639 | 45% | +0.038 | -0.037 | 0.097 | 0.075 | 0.92 | 34.5 | 123 | -0.9 |
| London 07-13 | 1314 | 45% | +0.011 | -0.086 | 0.104 | 0.098 | 0.82 | 124.0 | 128 | -4.1 |
| New York 13-21 | 2698 | 44% | -0.011 | -0.081 | 0.093 | 0.070 | 0.83 | 242.8 | 111 | -4.1 |
| BTCUSDT | 433 | 44% | -0.004 | -0.129 | 0.121 | 0.125 | 0.73 | 57.4 | 118 | -4.7 |
| CLUSDT | 10 | 60% | +0.318 | +0.358 | 0.020 | -0.040 | 2.32 | 0.9 | 148 | 2.0 |
| ETHUSDT | 622 | 45% | +0.013 | -0.091 | 0.113 | 0.104 | 0.80 | 64.2 | 139 | -3.0 |
| HYPEUSDT | 1065 | 47% | +0.058 | -0.016 | 0.100 | 0.074 | 0.96 | 44.3 | 120 | -0.5 |
| NVDAUSDT | 180 | 47% | -0.003 | -0.017 | 0.069 | 0.014 | 0.96 | 11.9 | 147 | -0.2 |
| SOLUSDT | 26 | 27% | -0.279 | -0.371 | 0.047 | 0.092 | 0.41 | 11.0 | 205 | -2.7 |
| TSLAUSDT | 119 | 43% | -0.030 | -0.094 | 0.095 | 0.064 | 0.80 | 18.7 | 120 | -1.4 |
| XAGUSDT | 2 | 0% | -0.788 | -0.965 | 0.009 | 0.177 | 0.00 | 1.9 | 225 | - |
| XAUUSDT | 1258 | 44% | +0.006 | -0.083 | 0.098 | 0.089 | 0.83 | 111.1 | 105 | -3.1 |
| ZECUSDT | 2126 | 44% | +0.006 | -0.063 | 0.091 | 0.069 | 0.86 | 149.4 | 114 | -3.3 |

Ends of trades: target 2566, invalidated 2398, stop 796, time 81. Signals 61700; refused: expected cost too high 43597, no fresh bid and ask 6917, position already open 3754, three entries in 15 minutes 929, stop too close 613, missed: no fill in time 29, own target already reached 12, open at the end of the data 5, missed: price already through the stop 3.

Without the cost limit (cannot be traded): +0.067R before costs over 23176 trades.

Own $500 account: -7.50 dollars, 165 trades of 10561 offered, largest fall $14.19, stopped at the safety floor.

## December 2026

Ten markets, executed prices, indicative only. First look with frozen rules, not confirmation. 300 market-days, 2026-12-01 to 2026-12-30.

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t | Random entries, R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1R (primary) | 5857 | 45% | +0.018 | -0.066 | 0.097 | 0.085 | 0.86 | 399.6 | 127 | -6.0 | -0.055 |
| 1.5R | 5744 | 36% | +0.018 | -0.067 | 0.097 | 0.085 | 0.87 | 398.9 | 177 | -5.1 | -0.050 |
| 2R | 5676 | 32% | +0.027 | -0.059 | 0.097 | 0.086 | 0.89 | 366.6 | 214 | -3.7 | -0.047 |
| OWN | 5776 | 39% | +0.022 | -0.063 | 0.097 | 0.085 | 0.87 | 384.9 | 157 | -4.3 | -0.055 |

|  | Trades | Win rate | Before costs, R | After costs, R | Fees, R | All costs, R | Profit factor | Max drawdown, R | Seconds held | t |
|---|---|---|---|---|---|---|---|---|---|---|
| delay 0 ms | 5856 | 45% | +0.029 | -0.056 | 0.097 | 0.084 | 0.88 | 332.0 | 125 | -6.1 |
| delay 250 ms | 5854 | 45% | +0.023 | -0.064 | 0.097 | 0.087 | 0.86 | 386.4 | 126 | -6.2 |
| delay 500 ms | 5857 | 45% | +0.018 | -0.066 | 0.097 | 0.085 | 0.86 | 399.6 | 127 | -6.0 |
| delay 1000 ms | 5860 | 45% | +0.010 | -0.070 | 0.098 | 0.080 | 0.85 | 425.3 | 128 | -6.4 |
| range | 5857 | 45% | +0.018 | -0.066 | 0.097 | 0.085 | 0.86 | 399.6 | 127 | -6.0 |
| Asia 00-07 | 1214 | 46% | +0.037 | -0.055 | 0.101 | 0.091 | 0.88 | 78.1 | 125 | -2.4 |
| Late 21-24 | 604 | 44% | -0.011 | -0.084 | 0.093 | 0.073 | 0.82 | 61.6 | 138 | -2.2 |
| London 07-13 | 1433 | 45% | +0.025 | -0.065 | 0.103 | 0.090 | 0.86 | 109.8 | 134 | -2.8 |
| New York 13-21 | 2606 | 45% | +0.013 | -0.068 | 0.093 | 0.081 | 0.85 | 184.5 | 121 | -4.4 |
| BTCUSDT | 945 | 46% | +0.028 | -0.072 | 0.110 | 0.100 | 0.84 | 87.8 | 138 | -2.5 |
| ETHUSDT | 805 | 45% | +0.016 | -0.087 | 0.108 | 0.103 | 0.81 | 80.6 | 141 | -2.5 |
| HYPEUSDT | 1041 | 46% | +0.043 | -0.024 | 0.096 | 0.067 | 0.94 | 39.1 | 122 | -0.8 |
| NVDAUSDT | 43 | 58% | +0.208 | +0.174 | 0.067 | 0.034 | 1.50 | 3.5 | 160 | 1.4 |
| SOLUSDT | 36 | 39% | -0.176 | -0.221 | 0.042 | 0.046 | 0.59 | 10.0 | 170 | -2.9 |
| TSLAUSDT | 41 | 51% | +0.048 | +0.015 | 0.093 | 0.033 | 1.04 | 7.4 | 119 | 0.1 |
| XAGUSDT | 1 | 0% | -0.855 | -1.061 | 0.006 | 0.206 | 0.00 | 1.1 | 38 | - |
| XAUUSDT | 1145 | 47% | +0.072 | -0.025 | 0.101 | 0.097 | 0.94 | 34.8 | 112 | -1.4 |
| ZECUSDT | 1800 | 42% | -0.036 | -0.109 | 0.086 | 0.073 | 0.77 | 203.9 | 125 | -5.8 |

Ends of trades: target 2589, invalidated 2256, stop 911, time 101. Signals 59652; refused: expected cost too high 40357, no fresh bid and ask 8015, position already open 3835, three entries in 15 minutes 960, stop too close 590, open at the end of the data 14, own target already reached 12, missed: no fill in time 12.

Without the cost limit (cannot be traded): +0.053R before costs over 21723 trades.

Own $500 account: -7.50 dollars, 61 trades of 10678 offered, largest fall $11.75, stopped at the safety floor.
