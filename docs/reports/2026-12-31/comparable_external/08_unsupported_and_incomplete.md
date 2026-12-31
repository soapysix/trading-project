# Unsupported or incomplete setups

> Data class: **COMPARABLE_EXTERNAL**. **These are NOT Vest prices.** Same underlyings, traded as perpetuals on another venue (see config/data_registry.json); tracking error against Vest is unmeasured. Taker fees and base funding are Vest's published figures; spread (1 bp) and slippage (1 bp per side) are assumptions (config/fees.json, run.json). R is net of costs unless stated.

## Not testable (57)

| Setup | Status | Reason |
|---|---|---|
| amt.failed_auction | not_implemented | Market-profile engine not built yet. |
| amt.initial_balance | not_implemented | Market-profile engine not built yet. |
| amt.naked_poc | not_implemented | Market-profile engine not built yet. |
| amt.point_of_control | not_implemented | Market-profile engine not built yet. |
| amt.value_area | not_implemented | Market-profile engine not built yet. |
| amt.volume_nodes | not_implemented | Market-profile engine not built yet. |
| breakout.london_reversal | not_implemented | Covered partly by ict.judas_swing; own rules not yet formalized. |
| breakout.new_york_reversal | not_implemented | Covered partly by ict.judas_swing; own rules not yet formalized. |
| elliott.corrective | not_implemented | Experimental wave counting not built yet. |
| elliott.diagonals | not_implemented | Experimental wave counting not built yet. |
| elliott.impulse | not_implemented | Experimental wave counting not built yet. |
| elliott.triangles | not_implemented | Experimental wave counting not built yet. |
| fibonacci.confluence | not_implemented | Rules not yet formalized. |
| fibonacci.extensions | not_implemented | Rules not yet formalized. |
| gann.angles | not_implemented | Not built yet. |
| gann.square_of_nine | not_implemented | Not built yet. |
| gann.time_cycles | not_implemented | Not built yet. |
| harmonic.abcd | not_implemented | Not built yet. |
| harmonic.bat | not_implemented | Not built yet. |
| harmonic.butterfly | not_implemented | Not built yet. |
| harmonic.crab | not_implemented | Not built yet. |
| harmonic.cypher | not_implemented | Not built yet. |
| harmonic.gartley | not_implemented | Not built yet. |
| harmonic.shark | not_implemented | Not built yet. |
| harmonic.three_drives | not_implemented | Not built yet. |
| ict.balanced_price_range | not_implemented | Rules not yet formalized. |
| ict.htf_bias | filter | Available as a filter on every setup (params pd_filter / sessions; HTF bias in data.htf_bias), not a standalone entry. |
| ict.kill_zones | filter | Available as a filter on every setup (params pd_filter / sessions; HTF bias in data.htf_bias), not a standalone entry. |
| ict.mmxm | not_implemented | Rules not yet formalized. |
| ict.premium_discount | filter | Available as a filter on every setup (params pd_filter / sessions; HTF bias in data.htf_bias), not a standalone entry. |
| ict.rejection_block | not_implemented | Rules not yet formalized. |
| ict.smt_divergence | unsupported_data | Needs a synchronized feed for a second correlated instrument. |
| mean_reversion.pairs_trading | unsupported_data | Needs a synchronized feed for a second instrument. |
| orderflow.absorption | unsupported_data | Needs tick-level bid/ask or depth data; candle volume cannot provide it. |
| orderflow.cvd | unsupported_data | Needs tick-level bid/ask or depth data; candle volume cannot provide it. |
| orderflow.delta_divergence | unsupported_data | Needs tick-level bid/ask or depth data; candle volume cannot provide it. |
| orderflow.dom_imbalance | unsupported_data | Needs tick-level bid/ask or depth data; candle volume cannot provide it. |
| orderflow.footprint | unsupported_data | Needs tick-level bid/ask or depth data; candle volume cannot provide it. |
| orderflow.iceberg | unsupported_data | Needs tick-level bid/ask or depth data; candle volume cannot provide it. |
| orderflow.stacked_imbalance | unsupported_data | Needs tick-level bid/ask or depth data; candle volume cannot provide it. |
| orderflow.trapped_traders | unsupported_data | Needs tick-level bid/ask or depth data; candle volume cannot provide it. |
| price_action.bull_bear_flag | not_implemented | Rules not yet formalized. |
| price_action.head_and_shoulders | not_implemented | Rules not yet formalized. |
| price_action.outside_bar | not_implemented | Rules not yet formalized. |
| price_action.range_trading | not_implemented | Rules not yet formalized. |
| price_action.reversal_123 | not_implemented | Rules not yet formalized. |
| price_action.trendline_bounce | not_implemented | Rules not yet formalized. |
| price_action.wedges | not_implemented | Rules not yet formalized. |
| smc.premium_discount | filter | Use param pd_filter=True on any setup. |
| statarb.pairs | unsupported_data | Needs synchronized multi-instrument data. |
| vsa.effort_vs_result | not_implemented | Rules not yet formalized. |
| vsa.hidden_buying_selling | not_implemented | Rules not yet formalized. |
| vsa.upthrust_bar | not_implemented | Rules not yet formalized. |
| wyckoff.buying_climax | not_implemented | Rules not yet formalized. |
| wyckoff.secondary_test | not_implemented | Rules not yet formalized. |
| wyckoff.selling_climax | not_implemented | Rules not yet formalized. |
| wyckoff.upthrust | not_implemented | Rules not yet formalized. |

## Implemented, but too few trades on some datasets

| Setup | Datasets | Timeframes |
|---|---|---|
| breakout.asian_range | 115 | 15m, 1d, 1h, 30m, 4h, 5m |
| breakout.london | 255 | 15m, 1d, 1h, 30m, 4h, 5m |
| breakout.opening_range | 210 | 15m, 1d, 1h, 30m, 4h, 5m |
| breakout.prev_day_sweep | 216 | 15m, 1d, 1h, 30m, 4h, 5m |
| breakout.prev_week_sweep | 264 | 15m, 1d, 1h, 30m, 4h, 5m |
| breakout.volatility | 142 | 15m, 1d, 1h, 30m, 4h |
| breakout.vwap_reclaim | 107 | 15m, 1d, 1h, 30m, 4h, 5m |
| fibonacci.retracement | 149 | 15m, 1d, 1h, 30m, 4h |
| ict.asian_range_sweep | 140 | 15m, 1d, 1h, 30m, 4h, 5m |
| ict.bos | 190 | 15m, 1d, 1h, 30m, 4h, 5m |
| ict.breaker | 136 | 15m, 1d, 1h, 30m, 4h |
| ict.choch | 180 | 15m, 1d, 1h, 30m, 4h, 5m |
| ict.fvg | 124 | 15m, 1d, 1h, 30m, 4h |
| ict.fvg_ce | 136 | 15m, 1d, 1h, 30m, 4h |
| ict.ifvg | 158 | 15m, 1d, 1h, 30m, 4h |
| ict.judas_swing | 253 | 15m, 1d, 1h, 30m, 4h, 5m |
| ict.liquidity_sweep | 111 | 15m, 1d, 1h, 30m, 4h, 5m |
| ict.mitigation | 119 | 15m, 1d, 1h, 30m, 4h |
| ict.model_2022 | 199 | 15m, 1d, 1h, 30m, 4h, 5m |
| ict.mss | 178 | 15m, 1d, 1h, 30m, 4h, 5m |
| ict.order_block | 162 | 15m, 1d, 1h, 30m, 4h |
| ict.ote | 146 | 15m, 1d, 1h, 30m, 4h |
| ict.power_of_three | 258 | 15m, 1d, 1h, 30m, 4h, 5m |
| ict.silver_bullet | 231 | 15m, 1d, 1h, 30m, 4h, 5m |
| ict.turtle_soup | 143 | 15m, 1d, 1h, 30m, 4h, 5m |
| ict.unicorn | 196 | 15m, 1d, 1h, 30m, 4h |
| mean_reversion.bollinger | 108 | 15m, 1d, 1h, 30m, 4h, 5m |
| mean_reversion.keltner | 116 | 15m, 1d, 1h, 30m, 4h |
| mean_reversion.ma_reversion | 108 | 15m, 1d, 1h, 30m, 4h |
| mean_reversion.rsi | 145 | 15m, 1d, 1h, 30m, 4h, 5m |
| mean_reversion.vwap | 155 | 15m, 1d, 1h, 30m, 4h, 5m |
| mean_reversion.zscore | 135 | 15m, 1d, 1h, 30m, 4h |
| price_action.breakout_retest | 97 | 1d, 1h, 30m, 4h |
| price_action.double_bottom | 176 | 15m, 1d, 1h, 30m, 4h, 5m |
| price_action.engulfing | 141 | 15m, 1d, 1h, 30m, 4h, 5m |
| price_action.inside_bar | 137 | 15m, 1d, 1h, 30m, 4h |
| price_action.pin_bar | 116 | 1d, 1h, 30m, 4h |
| smc.equal_lows | 200 | 15m, 1d, 1h, 30m, 4h, 5m |
| smc.inducement | 168 | 15m, 1d, 1h, 30m, 4h |
| smc.supply_demand | 195 | 15m, 1d, 1h, 30m, 4h |
| trend.adx_trend | 186 | 15m, 1d, 1h, 30m, 4h |
| trend.donchian | 103 | 15m, 1d, 1h, 30m, 4h |
| trend.ema_cross | 181 | 15m, 1d, 1h, 30m, 4h |
| trend.momentum_breakout | 148 | 15m, 1d, 1h, 30m, 4h |
| trend.pullback | 106 | 15m, 1d, 1h, 30m, 4h, 5m |
| trend.sma_cross | 223 | 15m, 1d, 1h, 30m, 4h, 5m |
| trend.supertrend | 144 | 15m, 1d, 1h, 30m, 4h |
| trend.turtle_55 | 141 | 15m, 1d, 1h, 30m, 4h |
| vsa.no_supply_no_demand | 101 | 1d, 1h, 30m, 4h |
| vsa.stopping_volume | 156 | 15m, 1d, 1h, 30m, 4h, 5m |
| wyckoff.lps_lpsy | 251 | 15m, 1d, 1h, 30m, 4h, 5m |
| wyckoff.reaccum_redistrib | 236 | 15m, 1d, 1h, 30m, 4h, 5m |
| wyckoff.sos_sow | 238 | 15m, 1d, 1h, 30m, 4h, 5m |
| wyckoff.spring_utad | 208 | 15m, 1d, 1h, 30m, 4h, 5m |
