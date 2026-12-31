# Strategy correlation analysis

> Data class: **COMPARABLE_EXTERNAL**. **These are NOT Vest prices.** Same underlyings, traded as perpetuals on another venue (see config/data_registry.json); tracking error against Vest is unmeasured. Taker fees and base funding are Vest's published figures; spread (1 bp) and slippage (1 bp per side) are assumptions (config/fees.json, run.json). R is net of costs unless stated.

Correlation of daily OOS R between setups on the same dataset. Mean: same confluence group 0.20, different groups 0.04.

## Highest pairs

| Setup A | Setup B | Mean daily correlation | Datasets | Same group |
|---|---|---|---|---|
| trend.donchian | trend.turtle_55 | 0.496 | 139 | True |
| mean_reversion.rsi | mean_reversion.keltner | 0.478 | 136 | False |
| ict.fvg | ict.fvg_ce | 0.458 | 143 | True |
| ict.ote | fibonacci.retracement | 0.424 | 132 | True |
| mean_reversion.rsi | mean_reversion.ma_reversion | 0.408 | 134 | False |
| mean_reversion.keltner | mean_reversion.ma_reversion | 0.399 | 165 | True |
| trend.donchian | trend.momentum_breakout | 0.391 | 131 | True |
| trend.turtle_55 | trend.momentum_breakout | 0.372 | 124 | True |
| ict.breaker | ict.unicorn | 0.372 | 81 | True |
| trend.momentum_breakout | breakout.volatility | 0.370 | 127 | True |
| mean_reversion.rsi | mean_reversion.zscore | 0.355 | 133 | False |
| ict.asian_range_sweep | ict.judas_swing | 0.353 | 25 | True |
| mean_reversion.keltner | mean_reversion.zscore | 0.311 | 145 | True |
| mean_reversion.zscore | mean_reversion.ma_reversion | 0.301 | 143 | True |
| trend.donchian | breakout.asian_range | 0.291 | 154 | False |
| mean_reversion.bollinger | mean_reversion.keltner | 0.290 | 166 | True |
| ict.mitigation | price_action.breakout_retest | 0.290 | 161 | False |
| trend.turtle_55 | breakout.asian_range | 0.286 | 124 | False |
| mean_reversion.rsi | mean_reversion.bollinger | 0.282 | 134 | False |
| breakout.asian_range | breakout.london | 0.282 | 22 | True |
| ict.mss | ict.model_2022 | 0.280 | 82 | False |
| vsa.no_supply_no_demand | trend.turtle_55 | 0.266 | 136 | False |
| ict.mitigation | trend.donchian | 0.265 | 162 | False |
| price_action.breakout_retest | trend.donchian | 0.262 | 178 | False |
| trend.ema_cross | trend.donchian | 0.259 | 96 | False |

## Different groups but correlated above 0.5

The confluence engine currently counts these as independent; treat that with caution.

_none_

## Aliases (identical rules, counted once)

| Setup | Same as |
|---|---|
| smc.order_block | ict.order_block |
| smc.fvg | ict.fvg |
| smc.ifvg | ict.ifvg |
| smc.bos | ict.bos |
| smc.choch | ict.choch |
| smc.mss | ict.mss |
| smc.breaker | ict.breaker |
| smc.liquidity_grab | ict.liquidity_sweep |
| price_action.false_breakout | ict.liquidity_sweep |
