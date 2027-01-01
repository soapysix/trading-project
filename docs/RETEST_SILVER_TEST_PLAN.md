# RETEST_SILVER: test plan, version 1

Written and frozen before any silver result of this system was computed. The rules are exactly those of [RETEST_GOLD](RETEST_TEST_PLAN.md), both versions, same timeframes, entries, stops, targets and random entries. Only the following differs.

* **Market:** Binance XAGUSDT perpetual, `COMPARABLE_EXTERNAL`, not Vest data.
* **Why silver:** compared with the other markets on signal counts and costs only; no market's profit was looked at. Gold's results were known. They were not used to change a rule.
* **Costs:** Vest's published silver taker fee (0.25 bps), a spread of **2.2 bps** instead of the general 1 bp assumption, because the median spread seen on Binance in November 2026 was 2.17 bps, and 1 bp slippage per side. Vest's own spread is unknown.
* **Decision:** once, on **1 December 2027**, counting trades from 2 January 2027, at least 50 trades per version. Holm over the two versions at **2.5%** in total (half of gold's 5%, because silver is a second try at the same idea). It must also beat its random entries.
* **Data use:** up to 30 November 2026 is development only; December 2026 is a first look, not confirmation.
* Gold and silver often move together. Their results are not independent evidence, and their paper accounts are separate: taking both at once in one $500 account is not allowed by the one-position limit.
