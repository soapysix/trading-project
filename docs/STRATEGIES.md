# Strategy definitions

Generated from the registry. Long side is described; the short side is the mirror image.
Common parameters: swing half-width 3 bars, ATR(14), stop placed 0.1 ATR beyond the structural level, stops under 0.25 ATR or over 10 ATR rejected.
`experimental` = formal rules exist but the methodology is subjective; disabled by default.


## amt

| Setup | Status | Group | Default R:R | Definition | Parameters |
|---|---|---|---|---|---|
| `amt.failed_auction` | not_implemented |  |  | Market-profile engine not built yet. |  |
| `amt.initial_balance` | not_implemented |  |  | Market-profile engine not built yet. |  |
| `amt.naked_poc` | not_implemented |  |  | Market-profile engine not built yet. |  |
| `amt.point_of_control` | not_implemented |  |  | Market-profile engine not built yet. |  |
| `amt.value_area` | not_implemented |  |  | Market-profile engine not built yet. |  |
| `amt.volume_nodes` | not_implemented |  |  | Market-profile engine not built yet. |  |

## breakout

| Setup | Status | Group | Default R:R | Definition | Parameters |
|---|---|---|---|---|---|
| `breakout.asian_range` | implemented | session_break | 2.0 | First close beyond the Asian range after it completes. | tz=UTC, asia=(0.0, 6.0) |
| `breakout.london` | implemented | session_break | 2.0 | London breakout: first close beyond the pre-London range inside the London window. | tz=UTC, pre=(0.0, 7.0), window=(7.0, 10.0) |
| `breakout.london_reversal` | not_implemented |  |  | Covered partly by ict.judas_swing; own rules not yet formalized. |  |
| `breakout.new_york_reversal` | not_implemented |  |  | Covered partly by ict.judas_swing; own rules not yet formalized. |  |
| `breakout.opening_range` | implemented | session_break | 2.0 | Opening range breakout/breakdown: first close beyond the first `minutes` of the session. | tz=America/New_York, open=9.5, minutes=30, close=16.0 |
| `breakout.prev_day_sweep` | implemented | session_sweep | 2.0 | Sweep of the previous day's low/high with a close back inside. | tz=UTC |
| `breakout.prev_week_sweep` | implemented | session_sweep | 2.0 | Sweep of the previous week's low/high with a close back inside. | tz=UTC |
| `breakout.volatility` | implemented | channel_breakout | 2.0 | Range expansion: bar range >= k x prior ATR, close in the top quarter and above the prior 10-bar high. | k=2.0 |
| `breakout.vwap_reclaim` | implemented | vwap | 2.0 | VWAP reclaim (short: rejection): close back above session VWAP after >= m closes below. Needs real volume. | m=5 |

## elliott

| Setup | Status | Group | Default R:R | Definition | Parameters |
|---|---|---|---|---|---|
| `elliott.corrective` | not_implemented |  |  | Experimental wave counting not built yet. |  |
| `elliott.diagonals` | not_implemented |  |  | Experimental wave counting not built yet. |  |
| `elliott.impulse` | not_implemented |  |  | Experimental wave counting not built yet. |  |
| `elliott.triangles` | not_implemented |  |  | Experimental wave counting not built yet. |  |

## fibonacci

| Setup | Status | Group | Default R:R | Definition | Parameters |
|---|---|---|---|---|---|
| `fibonacci.confluence` | not_implemented |  |  | Rules not yet formalized. |  |
| `fibonacci.extensions` | not_implemented |  |  | Rules not yet formalized. |  |
| `fibonacci.retracement` | implemented | fib | 2.0 | Retrace into the 50-61.8% zone of a confirmed impulse leg. | fib_lo=0.5, fib_hi=0.618 |

## gann

| Setup | Status | Group | Default R:R | Definition | Parameters |
|---|---|---|---|---|---|
| `gann.angles` | not_implemented |  |  | Not built yet. |  |
| `gann.square_of_nine` | not_implemented |  |  | Not built yet. |  |
| `gann.time_cycles` | not_implemented |  |  | Not built yet. |  |

## harmonic

| Setup | Status | Group | Default R:R | Definition | Parameters |
|---|---|---|---|---|---|
| `harmonic.abcd` | not_implemented |  |  | Not built yet. |  |
| `harmonic.bat` | not_implemented |  |  | Not built yet. |  |
| `harmonic.butterfly` | not_implemented |  |  | Not built yet. |  |
| `harmonic.crab` | not_implemented |  |  | Not built yet. |  |
| `harmonic.cypher` | not_implemented |  |  | Not built yet. |  |
| `harmonic.gartley` | not_implemented |  |  | Not built yet. |  |
| `harmonic.shark` | not_implemented |  |  | Not built yet. |  |
| `harmonic.three_drives` | not_implemented |  |  | Not built yet. |  |

## ict

| Setup | Status | Group | Default R:R | Definition | Parameters |
|---|---|---|---|---|---|
| `ict.asian_range_sweep` | implemented | session_sweep | 2.0 | Sweep of the Asian range low/high after the range completes, close back inside. | tz=UTC, asia=(0.0, 6.0) |
| `ict.balanced_price_range` | not_implemented |  |  | Rules not yet formalized. |  |
| `ict.bos` | implemented | structure | 2.0 | Break of Structure: close through the last swing in the direction of HH/HL (LH/LL) structure. |  |
| `ict.breaker` | implemented | breaker | 2.0 | Breaker block: failed supply/demand candle after a liquidity sweep, retested. |  |
| `ict.choch` | implemented | structure | 2.0 | Change of Character: first close through the last swing against LH/LL (HH/HL) structure. |  |
| `ict.fvg` | implemented | fvg | 2.0 | Retest of a bullish/bearish Fair Value Gap; stop beyond the displacement candle. |  |
| `ict.fvg_ce` | implemented | fvg | 2.0 | FVG entry at Consequent Encroachment (50% of the gap). | ce=True |
| `ict.htf_bias` | filter |  |  | Available as a filter on every setup (params pd_filter / sessions; HTF bias in data.htf_bias), not a standalone entry. |  |
| `ict.ifvg` | implemented | fvg | 2.0 | Inverse FVG: an opposing FVG closed through, then retested from the other side. |  |
| `ict.judas_swing` | implemented | session_sweep | 2.0 | Judas Swing: false move through the Asian range during the London kill zone. | tz=UTC, asia=(0.0, 6.0), kill_zone=(7.0, 10.0) |
| `ict.kill_zones` | filter |  |  | Available as a filter on every setup (params pd_filter / sessions; HTF bias in data.htf_bias), not a standalone entry. |  |
| `ict.liquidity_sweep` | implemented | sweep | 2.0 | Sweep of buy-/sell-side liquidity (confirmed swing) with a close back inside. |  |
| `ict.mitigation` | implemented | breaker | 2.0 | Mitigation block: failed supply/demand candle without a prior sweep, retested. |  |
| `ict.mmxm` | not_implemented |  |  | Rules not yet formalized. |  |
| `ict.model_2022` | implemented | fvg | 2.0 | ICT 2022 model: liquidity sweep, MSS by displacement, entry on the displacement FVG; stop beyond the sweep. |  |
| `ict.mss` | implemented | structure | 2.0 | Market Structure Shift: displacement close through the last swing after a liquidity sweep. |  |
| `ict.order_block` | implemented | order_block | 2.0 | Retest of the last opposing candle before a displacement break of structure. |  |
| `ict.ote` | implemented | fib | 2.0 | Optimal Trade Entry: retrace into the 62-79% zone of a confirmed impulse leg that broke structure. | fib_lo=0.62, fib_hi=0.79 |
| `ict.power_of_three` | experimental | session_sweep | 2.0 | Power of Three: Asian accumulation, manipulation below the range, distribution confirmed by a close above the day open and range midpoint. | tz=UTC, asia=(0.0, 6.0) |
| `ict.premium_discount` | filter |  |  | Available as a filter on every setup (params pd_filter / sessions; HTF bias in data.htf_bias), not a standalone entry. |  |
| `ict.rejection_block` | not_implemented |  |  | Rules not yet formalized. |  |
| `ict.silver_bullet` | implemented | fvg | 2.0 | Silver Bullet: FVG formed and retested inside a 1-hour New York-time window. | tz=America/New_York, windows=((3, 4), (10, 11), (14, 15)) |
| `ict.smt_divergence` | unsupported_data |  |  | Needs a synchronized feed for a second correlated instrument. |  |
| `ict.turtle_soup` | implemented | sweep | 2.0 | Turtle Soup: new N-bar extreme at least 4 bars after the prior one, closing back inside. | n=20 |
| `ict.unicorn` | experimental | breaker | 2.0 | Unicorn: breaker block overlapping an FVG formed by the breaking displacement. |  |

## mean_reversion

| Setup | Status | Group | Default R:R | Definition | Parameters |
|---|---|---|---|---|---|
| `mean_reversion.bollinger` | implemented | band | 1.0 | Close back inside the Bollinger band (20, 2) after closing outside. | k=2.0 |
| `mean_reversion.keltner` | implemented | band | 1.0 | Close back inside the Keltner channel (EMA20 +/- 2 ATR) after closing outside. | k=2.0 |
| `mean_reversion.ma_reversion` | implemented | band | 1.0 | Close >= k ATR below SMA50 followed by a close above the prior bar's high. | k=2.5 |
| `mean_reversion.pairs_trading` | unsupported_data |  |  | Needs a synchronized feed for a second instrument. |  |
| `mean_reversion.rsi` | implemented | oscillator | 1.0 | RSI(14) crosses back up through the oversold level (short: down through overbought). | level=30.0 |
| `mean_reversion.vwap` | implemented | vwap | 1.0 | Deviation from session VWAP crosses back inside -z standard deviations. Needs real volume. | z=2.0 |
| `mean_reversion.zscore` | implemented | band | 1.0 | Z-score of close vs SMA(n) crosses back above -z. | n=50, z=2.0 |

## orderflow

| Setup | Status | Group | Default R:R | Definition | Parameters |
|---|---|---|---|---|---|
| `orderflow.absorption` | unsupported_data |  |  | Needs tick-level bid/ask or depth data; candle volume cannot provide it. |  |
| `orderflow.cvd` | unsupported_data |  |  | Needs tick-level bid/ask or depth data; candle volume cannot provide it. |  |
| `orderflow.delta_divergence` | unsupported_data |  |  | Needs tick-level bid/ask or depth data; candle volume cannot provide it. |  |
| `orderflow.dom_imbalance` | unsupported_data |  |  | Needs tick-level bid/ask or depth data; candle volume cannot provide it. |  |
| `orderflow.footprint` | unsupported_data |  |  | Needs tick-level bid/ask or depth data; candle volume cannot provide it. |  |
| `orderflow.iceberg` | unsupported_data |  |  | Needs tick-level bid/ask or depth data; candle volume cannot provide it. |  |
| `orderflow.stacked_imbalance` | unsupported_data |  |  | Needs tick-level bid/ask or depth data; candle volume cannot provide it. |  |
| `orderflow.trapped_traders` | unsupported_data |  |  | Needs tick-level bid/ask or depth data; candle volume cannot provide it. |  |

## price_action

| Setup | Status | Group | Default R:R | Definition | Parameters |
|---|---|---|---|---|---|
| `price_action.breakout_retest` | implemented | breakout | 2.0 | Close through a confirmed swing level, then a retest that holds it. |  |
| `price_action.bull_bear_flag` | not_implemented |  |  | Rules not yet formalized. |  |
| `price_action.double_bottom` | implemented | reversal_pattern | 2.0 | Double bottom/top: two swings within tol*ATR, confirmed by a close through the neckline. | tol=0.5 |
| `price_action.engulfing` | implemented | candle | 2.0 | Engulfing candle at an N-bar extreme. | n=10 |
| `price_action.false_breakout` | implemented | sweep | 2.0 | False breakout of a confirmed swing level (close back inside). |  |
| `price_action.head_and_shoulders` | not_implemented |  |  | Rules not yet formalized. |  |
| `price_action.inside_bar` | implemented | breakout | 2.0 | Inside bar: close beyond the mother bar after a bar fully inside it. |  |
| `price_action.outside_bar` | not_implemented |  |  | Rules not yet formalized. |  |
| `price_action.pin_bar` | implemented | candle | 2.0 | Pin bar: wick >= 2x body and >= 60% of range at an N-bar extreme. | n=10 |
| `price_action.range_trading` | not_implemented |  |  | Rules not yet formalized. |  |
| `price_action.reversal_123` | not_implemented |  |  | Rules not yet formalized. |  |
| `price_action.trendline_bounce` | not_implemented |  |  | Rules not yet formalized. |  |
| `price_action.wedges` | not_implemented |  |  | Rules not yet formalized. |  |

## smc

| Setup | Status | Group | Default R:R | Definition | Parameters |
|---|---|---|---|---|---|
| `smc.bos` | implemented | structure | 2.0 | Break of Structure: close through the last swing in the direction of HH/HL (LH/LL) structure. |  |
| `smc.breaker` | implemented | breaker | 2.0 | Breaker block: failed supply/demand candle after a liquidity sweep, retested. |  |
| `smc.choch` | implemented | structure | 2.0 | Change of Character: first close through the last swing against LH/LL (HH/HL) structure. |  |
| `smc.equal_lows` | implemented | sweep | 2.0 | Equal lows/highs (two swings within eq_tol*ATR) swept with a close back inside. | eq_tol=0.2 |
| `smc.fvg` | implemented | fvg | 2.0 | Retest of a bullish/bearish Fair Value Gap; stop beyond the displacement candle. |  |
| `smc.ifvg` | implemented | fvg | 2.0 | Inverse FVG: an opposing FVG closed through, then retested from the other side. |  |
| `smc.inducement` | implemented | sweep | 2.0 | Inducement: in HH/HL structure a minor pullback low above the major swing low is swept and reclaimed. | minor=2 |
| `smc.liquidity_grab` | implemented | sweep | 2.0 | Sweep of buy-/sell-side liquidity (confirmed swing) with a close back inside. |  |
| `smc.mss` | implemented | structure | 2.0 | Market Structure Shift: displacement close through the last swing after a liquidity sweep. |  |
| `smc.order_block` | implemented | order_block | 2.0 | Retest of the last opposing candle before a displacement break of structure. |  |
| `smc.premium_discount` | filter |  |  | Use param pd_filter=True on any setup. |  |
| `smc.supply_demand` | implemented | order_block | 2.0 | Demand zone: small-bodied base candle followed by a rally candle (body >= rally_atr*ATR); retest. | base_atr=0.5, rally_atr=1.5 |

## statarb

| Setup | Status | Group | Default R:R | Definition | Parameters |
|---|---|---|---|---|---|
| `statarb.pairs` | unsupported_data |  |  | Needs synchronized multi-instrument data. |  |

## trend

| Setup | Status | Group | Default R:R | Definition | Parameters |
|---|---|---|---|---|---|
| `trend.adx_trend` | implemented | ma_trend | 2.0 | +DI crosses above -DI while ADX >= threshold. ATR stop. | adx_min=25.0, atr_stop=2.0 |
| `trend.donchian` | implemented | channel_breakout | 2.0 | Close above the prior N-bar high (Donchian / Turtle system 1). ATR stop. | n=20, atr_stop=2.0 |
| `trend.ema_cross` | implemented | ma_trend | 2.0 | Fast EMA crosses the slow EMA. ATR stop. | fast=20, slow=50, atr_stop=2.0 |
| `trend.momentum_breakout` | implemented | channel_breakout | 2.0 | Close above the prior N-bar high on a body >= 1.5 ATR. ATR stop. | n=20, atr_stop=2.0 |
| `trend.pullback` | implemented | pullback | 2.0 | EMA50 above EMA200; bar dips to EMA20 and closes back above it in trend direction. | warmup=200 |
| `trend.sma_cross` | implemented | ma_trend | 2.0 | SMA 50/200 golden cross (long) / death cross (short). ATR stop. | fast=50, slow=200, warmup=200, atr_stop=2.0 |
| `trend.supertrend` | implemented | ma_trend | 2.0 | Supertrend(10, 3) flips direction. ATR stop. | st_n=10, st_mult=3.0, atr_stop=2.0 |
| `trend.turtle_55` | implemented | channel_breakout | 2.0 | Turtle system 2: close above the prior 55-bar high. ATR stop. | n=55, atr_stop=2.0 |

## vsa

| Setup | Status | Group | Default R:R | Definition | Parameters |
|---|---|---|---|---|---|
| `vsa.effort_vs_result` | not_implemented |  |  | Rules not yet formalized. |  |
| `vsa.hidden_buying_selling` | not_implemented |  |  | Rules not yet formalized. |  |
| `vsa.no_supply_no_demand` | experimental | vsa | 2.0 | No Supply: narrow-spread down bar on volume below the two prior bars, above EMA50. Short side = No Demand. |  |
| `vsa.stopping_volume` | experimental | vsa | 2.0 | Stopping volume: N-bar low on >= 2x average volume closing in the upper half. Short side = climactic top. |  |
| `vsa.upthrust_bar` | not_implemented |  |  | Rules not yet formalized. |  |

## wyckoff

| Setup | Status | Group | Default R:R | Definition | Parameters |
|---|---|---|---|---|---|
| `wyckoff.buying_climax` | not_implemented |  |  | Rules not yet formalized. |  |
| `wyckoff.lps_lpsy` | experimental | range_break | 2.0 | Last Point of Support: lower-volume pullback that holds the broken range high after an SOS. Short side = LPSY. | range_bars=40, range_atr=8.0, trend_atr=3.0, vol_mult=1.5 |
| `wyckoff.reaccum_redistrib` | experimental | range_break | 2.0 | Re-accumulation: high-volume breakout above a range that followed an advance. Short side = re-distribution. | range_bars=40, range_atr=8.0, trend_atr=3.0, vol_mult=1.5 |
| `wyckoff.secondary_test` | not_implemented |  |  | Rules not yet formalized. |  |
| `wyckoff.selling_climax` | not_implemented |  |  | Rules not yet formalized. |  |
| `wyckoff.sos_sow` | experimental | range_break | 2.0 | Sign of Strength: wide-spread, high-volume close above an accumulation range. Short side = Sign of Weakness. | range_bars=40, range_atr=8.0, trend_atr=3.0, vol_mult=1.5 |
| `wyckoff.spring_utad` | experimental | range_sweep | 2.0 | Spring: in a range after a decline, low breaks range support and closes back inside. Short side = UTAD. | range_bars=40, range_atr=8.0, trend_atr=3.0, vol_mult=1.5 |
| `wyckoff.upthrust` | not_implemented |  |  | Rules not yet formalized. |  |

Regenerate: see the snippet used in the commit that created this file (`python` loop over `vestbot.strategies.REGISTRY`).
