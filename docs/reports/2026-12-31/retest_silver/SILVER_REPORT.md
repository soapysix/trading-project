# RETEST_SILVER: first report (1 January 2027)

**Result: no evidence of an edge.** Both versions lost slightly on the retired history; December had too few trades to say anything. Paper only.

Frozen and pushed (commit `31506df`) before any silver result was computed: [test plan](../../../RETEST_SILVER_TEST_PLAN.md). Rules are those of gold. Prices are Binance XAGUSDT, **not Vest**.
Costs use a 2.2 bps spread (the measured November median was 2.17), not the general 1 bp assumption. The comparison of markets made before choosing silver used 1 bp, so it flattered silver somewhat.

| Version | Period | Trades | Win rate | Net R per trade | t | Random entries, net R |
|---|---|---|---|---|---|---|
| As drawn | to 30 Nov 2026 (retired) | 44 | 34% | -0.035 | -0.2 | -0.206 |
| Relaxed | same | 127 | 33% | -0.068 | -0.6 | -0.196 |
| As drawn | December 2026 (first look) | 1 | 0% | -1.001 | | -0.523 |
| Relaxed | same | 10 | 30% | -0.168 | -0.4 | -0.324 |

Uncertainty of the averages on the retired data: about 0.20R (44 trades) and 0.12R (127 trades) either way. Before costs they were +0.08R and +0.04R; costs took 0.11-0.12R.
The signals did better than random entries on the retired data (by 0.17R and 0.13R), which is within chance, and a smaller loss is still a loss.

By timeframe, relaxed, retired data: 5m -0.16R (73 trades), 15m -0.06R (33), 1h +0.25R (21). Too few trades to pick a timeframe from.

$500 account: as drawn +$1.76 (38 trades) on the retired history and -$1.25 in December; relaxed -$6.78 after 14 trades, then no room above the $492.50 floor for a normal trade (113 refused), and +$1.68 in December.

Decision once, on 1 December 2027, with at least 50 trades counted from 2 January 2027. The relaxed version should reach that; as drawn may not.
Gold and silver move together, so the two systems are not independent evidence. Each has its own separate paper account.
