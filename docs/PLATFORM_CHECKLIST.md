# Platform checklist (2026-12-31)

Starting point: about half of the requested rules existed as detectors sharing one exit (fixed reward:risk), SMC was an alias of ICT, and there were no
pairs, SMT or order-flow rules and one paper account for everything.

"Done" means: exact rule in code, own exit, causality test passed, run on real external data.

## Systems

| System | Status | Entry rules | Own exit | Timeframes |
|---|---|---|---|---|
| ICT | done | liquidity sweep, FVG, IFVG, market structure shift, order block, breaker, Silver Bullet, OTE, Power of Three, Judas swing, Unicorn, 2022 model, kill-zone reversal, SMT divergence (16 markets with a partner) | 2R or 96 bars | 15m |
| SMC | done | BOS, CHoCH, inducement, order block, FVG, liquidity grab, supply/demand, premium/discount | weak high, trail under swing lows | 15m, 1h |
| Wyckoff | done | accumulation, distribution, reaccumulation, redistribution, spring, upthrust, UTAD, SOS, SOW, LPS, LPSY, three VSA rules | measured move or 120 bars | 1h, 4h |
| Trend following | done | Turtle, Donchian, EMA trend, SMA trend, pullback, Keltner channel, ADX, Supertrend | opposite signal or trailing level, no target | 1h, 4h |
| Mean reversion | done | VWAP, Bollinger, RSI, z-score, moving average, statistical (regression and variance ratio) | at the mean or 48 bars | 15m, 1h |
| Session | done | London breakout, Asian range, New York reversal, opening range, previous day and week sweeps | 2R, flat at 16:00 New York | 15m |
| Momentum | done | continuation, rate of change, MACD, ADX confirmation, volatility momentum, breakout momentum | 3 ATR trail or 12-bar move turns | 1h, 4h |
| Order flow | **partial** | bid and ask absorption, CVD divergence, stacked imbalance, trapped buyers and sellers, footprint reversal | 1.5R, opposite delta or 24 bars | 5m |
| Volatility | done | squeeze, ATR expansion, volatility breakout, range expansion, contraction, regime shift | 3 ATR or 24 bars | 1h |
| Statistical arbitrage | done | pairs, cointegration, correlation divergence, z-score spread, relative value, spread reversion | at the mean, 1.5 sd stop, time limit | 1h |

Order flow is partial because it covers six markets and executed trades only; order-book depth is not available. Each directory `vestbot/systems/<name>/` holds
the system's code and configuration.

## Platform

| Component | Status |
|---|---|
| Separate trade history, paper account, statistics and dashboard per system | done |
| Shared $500 account with one set of limits | done |
| Correlation, duplicate and conflict detection | done |
| Portfolio manager: status, pauses, regimes, correlated exposure | done; never edits a rule |
| Frozen hypotheses and a gate on unseen data | done; first decision date 2027-06-30 |
| Daily paper run (`bot platform update`) | done, **one day behind**: the archive is published daily |
| launchd schedule for the daily run | written, **not run** (built on Linux) |
| Real-time paper trading | **not done**: no real-time data source is chosen |
| Vest prices, spreads and minimum sizes | **not available** |
| Vest drawdown rule | **UNVERIFIED** |
| Live execution | **disabled** |
