# 25 indicators tested, and the system built from them

10 crypto coins on Coinbase, 2016-01 to 2027-01, long only, 0.15% cost per side.
Rules were chosen on data before 2023 and judged on 2023-2026 ("unseen").
Textbook default settings throughout. Backtests are not a promise of future returns.

## Ranking, daily bars, unseen period
Buy and hold over the same period: 17% a year, -76% drawdown, Sharpe 0.57.
Neighbouring ranks are not meaningfully different; the broad pattern is what matters.

| # | Indicator (used to follow strength) | Type | Return/yr | Max drawdown | Sharpe | Profit factor | Win rate | Sharpe before 2023 | Sharpe unseen, 6h bars |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Keltner 20/2 mom | volatility | 26% | -26% | 1.06 | 2.82 | 42% | 1.65 | 0.82 |
| 2 | Bollinger 20/2 mom | volatility | 28% | -35% | 1.01 | 2.22 | 36% | 1.62 | 0.70 |
| 3 | Ichimoku cloud | trend | 25% | -43% | 0.82 | 2.20 | 22% | 1.58 | 0.85 |
| 4 | Awesome Osc 5/34 | momentum | 27% | -48% | 0.81 | 2.11 | 33% | 1.56 | 0.47 |
| 5 | Aroon 25 | trend | 25% | -41% | 0.78 | 2.03 | 39% | 1.37 | 0.54 |
| 6 | ADX/DMI 14 (>25) | trend | 18% | -43% | 0.77 | 2.15 | 32% | 1.35 | 0.71 |
| 7 | Stochastic 14/3 mom | momentum | 24% | -55% | 0.77 | 1.62 | 34% | 1.72 | 0.29 |
| 8 | RSI 14 mom | momentum | 23% | -51% | 0.75 | 1.72 | 21% | 1.76 | -0.06 |
| 9 | CCI 20 mom | momentum | 23% | -57% | 0.74 | 1.63 | 26% | 1.91 | 0.10 |
| 10 | Williams %R 14 mom | momentum | 22% | -57% | 0.72 | 1.47 | 27% | 1.62 | -0.03 |
| 11 | EMA 20/50 cross | trend | 22% | -38% | 0.70 | 2.63 | 33% | 1.42 | 0.73 |
| 12 | ROC 20 | momentum | 21% | -50% | 0.70 | 1.67 | 29% | 1.68 | 0.25 |
| 13 | ATR Chandelier 22/3 | volatility | 21% | -54% | 0.70 | 1.81 | 32% | 1.54 | 0.32 |
| 14 | Vortex 14 | trend | 21% | -54% | 0.70 | 1.57 | 34% | 1.63 | 0.04 |
| 15 | StochRSI 14 mom | momentum | 19% | -53% | 0.65 | 1.39 | 35% | 1.60 | 0.10 |
| 16 | VWAP rolling 20 | volume | 19% | -63% | 0.64 | 1.51 | 23% | 1.77 | -0.01 |
| 17 | Supertrend 10/3 | trend | 19% | -52% | 0.64 | 1.97 | 38% | 1.57 | 0.92 |
| 18 | Hull MA 20 slope | trend | 18% | -54% | 0.62 | 1.43 | 35% | 1.66 | 0.19 |
| 19 | Donchian 20/10 | trend | 16% | -48% | 0.61 | 1.85 | 37% | 1.64 | 0.70 |
| 20 | MFI 14 mom | volume | 17% | -62% | 0.60 | 1.52 | 34% | 1.61 | 0.01 |
| 21 | OBV vs its SMA 20 | volume | 15% | -69% | 0.56 | 1.41 | 23% | 1.44 | 0.13 |
| 22 | MACD 12/26/9 | trend | 14% | -71% | 0.53 | 1.43 | 34% | 1.57 | 0.36 |
| 23 | Chaikin Money Flow 20 | volume | 14% | -70% | 0.52 | 1.37 | 32% | 1.24 | 0.07 |
| 24 | Parabolic SAR | trend | 10% | -57% | 0.44 | 1.34 | 37% | 1.46 | 0.35 |
| 25 | SMA 50/200 cross | trend | -6% | -70% | 0.06 | 1.10 | 27% | 1.38 | 0.84 |

### The same oscillators used to buy oversold dips
High win rate, little or no profit.

| Indicator | Return/yr | Sharpe | Profit factor | Win rate |
|---|---|---|---|---|
| Bollinger 20/2 dip | 2% | 0.21 | 1.07 | 63% |
| Keltner 20/2 dip | 0% | 0.15 | 1.00 | 58% |
| RSI 14 dip | -2% | 0.04 | 1.10 | 56% |
| Stochastic 14/3 dip | -1% | 0.14 | 1.05 | 66% |
| StochRSI 14 dip | -5% | 0.06 | 0.97 | 59% |
| CCI 20 dip | -5% | 0.05 | 0.95 | 64% |
| Williams %R 14 dip | 2% | 0.23 | 1.12 | 64% |
| MFI 14 dip | -5% | -0.21 | 0.67 | 56% |

## The system: Trend Breakout
Daily or 6-hour bars, long only. TradingView version: `system.pine`.

1. Trend: EMA 20 above EMA 50.
2. Entry: bar closes above the upper Bollinger Band (20, 2). Buy the next open.
3. Stop: entry minus 2.5 x ATR(14).
4. Exit: a close below the 20 SMA, or EMA 20 below EMA 50. Sell the next open. No profit target.
5. Size: lose 1% of the account at the stop, at most 25% of the account per coin, no leverage.

| | Return/yr | Max drawdown | Sharpe | Trades | Win rate | Profit factor |
|---|---|---|---|---|---|---|
| Daily, before 2023 | 21% | -29% | 1.03 | 138 | 45% | 3.54 |
| Daily, unseen | 26% | -23% | 1.12 | 175 | 38% | 2.72 |
| 6h, before 2023 | 50% | -28% | 1.66 | 606 | 41% | 2.51 |
| 6h, unseen | 35% | -35% | 1.23 | 581 | 32% | 1.78 |

Daily by year: 2023 +49%, 2024 +91%, 2025 -8%, 2026 -2%.

## Limits
- Most of the unseen profit came in 2023-2024. The last two years were about flat to slightly negative.
- The top 10% of trades made more than all the net profit. Skipping signals can remove the edge.
- Longest losing streak, unseen: 16 trades daily, 26 on 6h.
- 90% bootstrap range for unseen Sharpe: 0.0 to 2.0 daily, 0.2 to 2.2 on 6h.
- Coins were picked from those still trading today, which flatters every result here.
- I had seen the single-indicator results for the unseen period before settling this design, so it is not a perfectly blind test.
- RSI adds no trades or filtering to these rules, so it was left out.
- The best of 2,640 combinations before 2023 (Sharpe 2.10) scored 0.06 afterwards. Don't pick the top of a list.

### Other markets (TradingView, daily, full history, same rules)
Profit factor: EURUSD 1.73, GLD 2.49, USO 1.41, SPY 1.04, QQQ 1.04, IWM 0.70. Do not use it on US stock indexes.

## Re-run
`python fetch_data.py`, `python run.py 86400`, `python system.py 86400 cases` (or `grid`, `risk`; `21600` for 6h). Needs pandas and numpy.
