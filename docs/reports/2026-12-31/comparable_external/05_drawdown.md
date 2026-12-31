# Drawdown comparison

> Data class: **COMPARABLE_EXTERNAL**. **These are NOT Vest prices.** Same underlyings, traded as perpetuals on another venue (see config/data_registry.json); tracking error against Vest is unmeasured. Taker fees and base funding are Vest's published figures; spread (1 bp) and slippage (1 bp per side) are assumptions (config/fees.json, run.json). R is net of costs unless stated.

92% of tests drew down 6R or more out of sample. At 0.25% risk per trade 6R is the bot's $7.50 emergency stop on a $500 account.

## Smallest 25

| Instrument | TF | Setup | OOS trades | Max DD R | approx. at 0.25% risk | Max losing streak | OOS exp R | Verdict |
|---|---|---|---|---|---|---|---|---|
| BINANCE-NVDAUSDT | 5m | breakout.opening_range | 34 | 1.157 | 0.3% | 1.000 | 0.420 | REJECTED: fails out of sample |
| BINANCE-IWMUSDT | 1h | trend.pullback | 36 | 1.240 | 0.3% | 1.000 | 0.161 | REJECTED: no edge in training |
| BINANCE-EWYUSDT | 5m | breakout.asian_range | 34 | 1.600 | 0.4% | 1.000 | 0.164 | WEAK: positive but not distinguishable from zero |
| BINANCE-IRENUSDT | 1h | trend.donchian | 41 | 2.001 | 0.5% | 2.000 | 0.184 | REJECTED: no edge in training |
| BINANCE-ASTSUSDT | 30m | ict.turtle_soup | 32 | 2.002 | 0.5% | 2.000 | 0.352 | REJECTED: no edge in training |
| BINANCE-IRENUSDT | 30m | breakout.asian_range | 35 | 2.002 | 0.5% | 2.000 | 0.043 | REJECTED: no edge in training |
| BINANCE-IRENUSDT | 15m | ict.mss | 34 | 2.004 | 0.5% | 2.000 | 0.158 | REJECTED: no edge in training |
| BINANCE-NVDAUSDT | 15m | ict.mss | 47 | 2.005 | 0.5% | 2.000 | 0.171 | REJECTED: no edge in training |
| BINANCE-HYPEUSDT | 1h | price_action.double_bottom | 34 | 2.007 | 0.5% | 2.000 | 0.560 | REJECTED: fails out of sample |
| BINANCE-BTCUSDT | 4h | ict.power_of_three | 41 | 2.019 | 0.5% | 2.000 | 0.163 | REJECTED: no edge in training |
| BINANCE-ZECUSDT | 5m | ict.power_of_three | 67 | 2.045 | 0.5% | 2.000 | 0.103 | REJECTED: no edge in training |
| BINANCE-HOODUSDT | 30m | ict.mss | 34 | 2.048 | 0.5% | 1.000 | 0.128 | REJECTED: fails out of sample |
| BINANCE-NVDAUSDT | 15m | breakout.opening_range | 32 | 2.085 | 0.5% | 2.000 | 0.133 | REJECTED: fails walk-forward |
| BINANCE-NVDAUSDT | 30m | breakout.opening_range | 36 | 2.093 | 0.5% | 1.000 | 0.134 | REJECTED: fails walk-forward |
| BINANCE-IRENUSDT | 15m | ict.bos | 38 | 2.111 | 0.5% | 1.000 | 0.131 | REJECTED: no edge in training |
| BINANCE-ASTSUSDT | 5m | wyckoff.reaccum_redistrib | 35 | 2.143 | 0.5% | 2.000 | 0.125 | REJECTED: no edge in training |
| BINANCE-ZECUSDT | 4h | ict.fvg | 44 | 2.180 | 0.5% | 2.000 | 0.043 | REJECTED: fails out of sample |
| BINANCE-TSLAUSDT | 5m | breakout.opening_range | 33 | 2.194 | 0.5% | 2.000 | 0.250 | REJECTED: fails out of sample |
| BINANCE-HIMSUSDT | 30m | fibonacci.retracement | 31 | 2.200 | 0.5% | 2.000 | 0.032 | REJECTED: no edge in training |
| BINANCE-HOODUSDT | 15m | ict.model_2022 | 36 | 2.258 | 0.6% | 2.000 | 0.079 | REJECTED: fails out of sample |
| BINANCE-ORCLUSDT | 30m | ict.ote | 38 | 2.269 | 0.6% | 2.000 | -0.009 | REJECTED: no edge in training |
| BINANCE-ORCLUSDT | 15m | trend.adx_trend | 38 | 2.296 | 0.6% | 2.000 | 0.157 | REJECTED: no edge in training |
| BINANCE-SOLUSDT | 4h | mean_reversion.bollinger | 50 | 2.315 | 0.6% | 2.000 | 0.122 | REJECTED: fails out of sample |
| BINANCE-NVDAUSDT | 1h | breakout.vwap_reclaim | 60 | 2.319 | 0.6% | 2.000 | 0.094 | REJECTED: no edge in training |
| BINANCE-NATGASUSDT | 5m | breakout.prev_day_sweep | 37 | 2.460 | 0.6% | 2.000 | 0.175 | REJECTED: no edge in training |

## Largest 25

| Instrument | TF | Setup | OOS trades | Max DD R | approx. at 0.25% risk | Max losing streak | OOS exp R | Verdict |
|---|---|---|---|---|---|---|---|---|
| BINANCE-BTCUSDT | 5m | price_action.breakout_retest | 2268 | 790.149 | 197.5% | 15.000 | -0.347 | REJECTED: no edge in training |
| BINANCE-SOLUSDT | 5m | price_action.breakout_retest | 1386 | 429.334 | 107.3% | 38.000 | -0.308 | REJECTED: no edge in training |
| BINANCE-BTCUSDT | 5m | ict.liquidity_sweep | 1171 | 406.441 | 101.6% | 43.000 | -0.328 | REJECTED: no edge in training |
| BINANCE-SOLUSDT | 5m | price_action.pin_bar | 1569 | 379.419 | 94.9% | 19.000 | -0.235 | REJECTED: no edge in training |
| BINANCE-ETHUSDT | 5m | trend.pullback | 1176 | 378.215 | 94.6% | 40.000 | -0.307 | REJECTED: no edge in training |
| BINANCE-SOLUSDT | 5m | ict.liquidity_sweep | 1306 | 376.749 | 94.2% | 31.000 | -0.267 | REJECTED: no edge in training |
| BINANCE-BTCUSDT | 5m | ict.order_block | 916 | 358.747 | 89.7% | 10.000 | -0.392 | REJECTED: no edge in training |
| BINANCE-HYPEUSDT | 5m | price_action.breakout_retest | 1826 | 342.895 | 85.7% | 13.000 | -0.185 | REJECTED: no edge in training |
| BINANCE-BTCUSDT | 5m | vsa.no_supply_no_demand | 999 | 338.595 | 84.6% | 28.000 | -0.332 | REJECTED: no edge in training |
| BINANCE-BTCUSDT | 5m | price_action.pin_bar | 1189 | 313.334 | 78.3% | 21.000 | -0.262 | REJECTED: no edge in training |
| BINANCE-SOLUSDT | 5m | trend.pullback | 1404 | 313.014 | 78.3% | 29.000 | -0.208 | REJECTED: no edge in training |
| BINANCE-ETHUSDT | 5m | price_action.breakout_retest | 1242 | 310.949 | 77.7% | 28.000 | -0.248 | REJECTED: no edge in training |
| BINANCE-SOLUSDT | 5m | ict.fvg_ce | 1457 | 306.165 | 76.5% | 15.000 | -0.209 | REJECTED: no edge in training |
| BINANCE-BTCUSDT | 5m | ict.breaker | 951 | 300.502 | 75.1% | 27.000 | -0.316 | REJECTED: no edge in training |
| BINANCE-BTCUSDT | 5m | trend.pullback | 1184 | 291.795 | 72.9% | 29.000 | -0.222 | REJECTED: no edge in training |
| BINANCE-BTCUSDT | 5m | ict.turtle_soup | 837 | 288.376 | 72.1% | 30.000 | -0.328 | REJECTED: no edge in training |
| BINANCE-ZECUSDT | 5m | price_action.breakout_retest | 1882 | 285.119 | 71.3% | 19.000 | -0.146 | REJECTED: no edge in training |
| BINANCE-BTCUSDT | 5m | mean_reversion.ma_reversion | 1038 | 276.228 | 69.1% | 19.000 | -0.263 | REJECTED: no edge in training |
| BINANCE-BTCUSDT | 5m | ict.ifvg | 895 | 261.732 | 65.4% | 23.000 | -0.277 | REJECTED: no edge in training |
| BINANCE-ETHUSDT | 5m | breakout.volatility | 729 | 259.570 | 64.9% | 34.000 | -0.327 | REJECTED: no edge in training |
| BINANCE-SPYUSDT | 5m | ict.fvg_ce | 501 | 256.199 | 64.0% | 11.000 | -0.511 | REJECTED: no edge in training |
| BINANCE-ETHUSDT | 5m | vsa.no_supply_no_demand | 1086 | 255.629 | 63.9% | 44.000 | -0.230 | REJECTED: no edge in training |
| BINANCE-HYPEUSDT | 5m | trend.pullback | 1477 | 248.615 | 62.2% | 17.000 | -0.164 | REJECTED: no edge in training |
| BINANCE-HYPEUSDT | 5m | ict.liquidity_sweep | 1207 | 241.774 | 60.4% | 33.000 | -0.175 | REJECTED: no edge in training |
| BINANCE-SOLUSDT | 5m | ict.ifvg | 932 | 238.784 | 59.7% | 23.000 | -0.250 | REJECTED: no edge in training |
