# Best risk/reward per setup

> Data class: **COMPARABLE_EXTERNAL**. **These are NOT Vest prices.** Same underlyings, traded as perpetuals on another venue (see config/data_registry.json); tracking error against Vest is unmeasured. Taker fees and base funding are Vest's published figures; spread (1 bp) and slippage (1 bp per side) are assumptions (config/fees.json, run.json). R is net of costs unless stated.

`Best R:R (OOS)` is the target with the highest pooled out-of-sample expectancy. It is chosen with hindsight, so its expectancy is biased upward. `Honest OOS exp` uses the target chosen on training data only and is the number to trust. A negative value means no target worked.

| Setup | Best R:R (OOS) | its exp R (biased) | Trades | Median R:R from training | Honest OOS exp R |
|---|---|---|---|---|---|
| ict.power_of_three | 3.250 | 0.255 | 262 | 0.625 | 0.041 |
| wyckoff.reaccum_redistrib | 5.000 | 0.134 | 1227 | 2.000 | -0.002 |
| breakout.opening_range | 5.000 | 0.102 | 2467 | 1.625 | -0.001 |
| breakout.london | 2.750 | 0.069 | 1126 | 4.250 | 0.008 |
| breakout.asian_range | 3.000 | 0.034 | 5016 | 1.250 | -0.032 |
| ict.bos | 4.500 | 0.030 | 2957 | 1.250 | -0.020 |
| trend.ema_cross | 5.000 | 0.006 | 6904 | 2.500 | -0.047 |
| trend.turtle_55 | 5.000 | -0.006 | 8709 | 3.000 | -0.043 |
| trend.donchian | 5.000 | -0.011 | 11135 | 3.250 | -0.030 |
| fibonacci.retracement | 5.000 | -0.015 | 7129 | 2.250 | -0.061 |
| trend.momentum_breakout | 5.000 | -0.021 | 8934 | 2.750 | -0.052 |
| trend.sma_cross | 5.000 | -0.023 | 3260 | 2.750 | -0.074 |
| ict.mss | 3.500 | -0.028 | 4250 | 1.250 | -0.065 |
| trend.supertrend | 4.250 | -0.035 | 10689 | 2.375 | -0.062 |
| price_action.double_bottom | 3.500 | -0.047 | 6143 | 2.000 | -0.065 |
| wyckoff.sos_sow | 2.000 | -0.053 | 1980 | 1.125 | -0.077 |
| breakout.vwap_reclaim | 4.000 | -0.060 | 5802 | 1.250 | -0.077 |
| ict.choch | 4.000 | -0.063 | 4672 | 2.000 | -0.067 |
| trend.adx_trend | 4.000 | -0.064 | 5557 | 2.500 | -0.084 |
| ict.model_2022 | 3.250 | -0.066 | 3244 | 1.500 | -0.108 |
| price_action.inside_bar | 4.250 | -0.076 | 11996 | 2.500 | -0.098 |
| ict.mitigation | 5.000 | -0.080 | 13159 | 2.750 | -0.108 |
| ict.ote | 4.500 | -0.092 | 13590 | 3.250 | -0.121 |
| mean_reversion.vwap | 3.000 | -0.094 | 12461 | 3.250 | -0.122 |
| ict.fvg | 4.750 | -0.101 | 14216 | 2.500 | -0.123 |
| trend.pullback | 4.500 | -0.106 | 23277 | 3.000 | -0.122 |
| vsa.no_supply_no_demand | 5.000 | -0.107 | 21461 | 3.500 | -0.115 |
| vsa.stopping_volume | 2.750 | -0.115 | 13613 | 2.500 | -0.151 |
| mean_reversion.rsi | 3.500 | -0.117 | 14119 | 2.750 | -0.131 |
| ict.judas_swing | 5.000 | -0.124 | 1655 | 2.000 | -0.190 |
| mean_reversion.zscore | 3.000 | -0.124 | 17677 | 2.750 | -0.125 |
| ict.breaker | 4.000 | -0.126 | 18582 | 3.250 | -0.149 |
| breakout.prev_week_sweep | 0.750 | -0.130 | 769 | 2.500 | -0.227 |
| mean_reversion.ma_reversion | 3.750 | -0.134 | 15689 | 2.375 | -0.141 |
| ict.fvg_ce | 4.500 | -0.139 | 20295 | 3.000 | -0.169 |
| breakout.volatility | 5.000 | -0.144 | 14714 | 3.500 | -0.158 |
| ict.asian_range_sweep | 2.250 | -0.145 | 8529 | 2.000 | -0.152 |
| mean_reversion.bollinger | 3.500 | -0.146 | 22841 | 3.000 | -0.139 |
| price_action.engulfing | 4.500 | -0.147 | 14957 | 3.250 | -0.160 |
| mean_reversion.keltner | 3.000 | -0.148 | 22049 | 3.000 | -0.134 |
| price_action.breakout_retest | 5.000 | -0.152 | 27782 | 3.250 | -0.173 |
| smc.equal_lows | 5.000 | -0.153 | 7583 | 3.125 | -0.191 |
| wyckoff.lps_lpsy | 3.000 | -0.154 | 2044 | 1.750 | -0.210 |
| ict.ifvg | 5.000 | -0.156 | 14382 | 3.250 | -0.179 |
| smc.inducement | 4.750 | -0.172 | 12731 | 3.000 | -0.207 |
| ict.order_block | 5.000 | -0.172 | 12201 | 3.500 | -0.187 |
| ict.silver_bullet | 4.750 | -0.182 | 2483 | 3.250 | -0.185 |
| ict.unicorn | 4.000 | -0.187 | 8619 | 3.500 | -0.218 |
| ict.liquidity_sweep | 4.500 | -0.193 | 26792 | 3.500 | -0.196 |
| price_action.pin_bar | 5.000 | -0.196 | 21569 | 3.000 | -0.195 |
| breakout.prev_day_sweep | 0.500 | -0.210 | 5621 | 2.000 | -0.218 |
| smc.supply_demand | 4.750 | -0.220 | 7840 | 3.500 | -0.226 |
| ict.turtle_soup | 2.250 | -0.231 | 22817 | 3.250 | -0.221 |
| wyckoff.spring_utad | 1.500 | -0.236 | 7571 | 3.250 | -0.235 |

## All setups pooled, by target

| R:R | OOS trades | Exp R |
|---|---|---|
| 0.500 | 1321780 | -0.184 |
| 0.750 | 1221581 | -0.173 |
| 1.000 | 1133850 | -0.165 |
| 1.250 | 1057097 | -0.159 |
| 1.500 | 987869 | -0.154 |
| 1.750 | 927572 | -0.150 |
| 2.000 | 873756 | -0.147 |
| 2.250 | 822792 | -0.144 |
| 2.500 | 777073 | -0.141 |
| 2.750 | 736392 | -0.137 |
| 3.000 | 700536 | -0.135 |
| 3.250 | 668909 | -0.135 |
| 3.500 | 637875 | -0.135 |
| 3.750 | 612020 | -0.135 |
| 4.000 | 586351 | -0.134 |
| 4.250 | 563405 | -0.133 |
| 4.500 | 543205 | -0.133 |
| 4.750 | 525366 | -0.133 |
| 5.000 | 507727 | -0.131 |
