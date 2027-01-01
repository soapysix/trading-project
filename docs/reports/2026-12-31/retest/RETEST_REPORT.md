# RETEST_GOLD: first report (1 January 2027)

**Result: no evidence of an edge, and too few trades to rule one out.** Roughly break-even on the retired history, a loss in December. Nothing is approved; paper only.

Rules and test plan were frozen and pushed (commit `fc98ed4`) before any result was computed: [test plan](../../../RETEST_TEST_PLAN.md). Nothing was changed afterwards.
Prices are Binance XAUUSDT, **not Vest**. The fee is Vest's published gold taker fee; spread and slippage (3 of the 3.5 bps per round trip) are assumptions.

## Results after costs

| Version | Period | Trades | Win rate | Net R per trade | t | Random entries, net R |
|---|---|---|---|---|---|---|
| As drawn | 11 Dec 2025 - 30 Nov 2026 (retired) | 17 | 41% | +0.125 | 0.4 | -0.051 |
| Relaxed | same | 63 | 37% | +0.010 | 0.1 | -0.135 |
| As drawn | December 2026 (first look) | 5 | 20% | -0.468 | -1.1 | +0.444 |
| Relaxed | same | 10 | 20% | -0.463 | -1.1 | -0.532 |

Typical results swing by about 1.4R per trade, so 17 trades have an uncertainty of about 0.34R either way and 63 trades about 0.17R. None of these averages differs reliably from zero or from random entries.
The two versions share trades (7 of the 17 as-drawn trades are also relaxed trades), so they do not support each other independently.

By timeframe (retired data), relaxed: 5m -0.18R (27 trades), 15m +0.21R (25), 1h +0.02R (11). As drawn: 5m +0.56R (7), 15m -0.08R (9), 1h -1.01R (1). These samples are too small to choose a timeframe from.

## Rarity and costs

| | 5m | 15m | 1h |
|---|---|---|---|
| As-drawn signals, then trades taken | 38, 7 | 10, 9 | 1, 1 |
| Relaxed signals, then trades taken | 109, 27 | 33, 25 | 11, 11 |

On the 5-minute chart of the example most signals are refused because the stop is so close that costs exceed 0.2R (median about 0.32R for as-drawn signals).

## $500 account, all limits applied

| Version | Retired history | December |
|---|---|---|
| As drawn | +$2.36, 17 trades, largest fall $5.35 | -$2.93, 5 trades |
| Relaxed | -$6.78 after 6 trades, then no room above the $492.50 floor for a normal trade: 57 refused | -$5.18, 9 trades |

The relaxed account shows how much the order of trades matters: a near break-even system still used up the account at the start.

## Not complete

* Decision once, on 1 December 2028, with at least 50 trades counted from 2 January 2027. Relaxed should reach that; as drawn probably will not. Only an edge of roughly 0.35R or more per trade can be confirmed.
* Paper trading runs one day behind (`bot retest update`).
* Vest gold prices, spread and minimum size are not available. EUR/USD, the market of the example, has no data here.
* Live trading is disabled.
