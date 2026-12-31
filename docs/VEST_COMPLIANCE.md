# Vest rules and automation: what is published, what is not

Read on 2026-12-31 from Vest's docs (docs.vestmarkets.com) and the Prop Trading Terms of Service
(next.vestmarkets.com/prop-terms-of-service, "Last updated: December 28, 2026"). This is a reading of public pages, not legal advice.
**The execution module stays disabled.**

## Published

| Topic | What Vest says | Where |
|---|---|---|
| API | "API trading is not currently available on any Vest Capital account, in the Evaluation Phase or the Funded Phase." | Vest Capital overview; Markets |
| Bots and scripts | Lists "software, bots, scripts, browser extensions, APIs ... trade copiers" as Third-Party Tools: not supported, used "entirely at your own risk", and use "does not excuse any violation". It neither prohibits nor permits them. | Terms, section 9 |
| Nature of the account | "All Accounts, including Instant Funded Accounts, are simulated." | Terms, program disclosure |
| Permanent closure | Equity below the Max. Drawdown floor (6/7/8% evaluation; 4% instant, 2% on the $500 size) closes the account at once. The floor is fixed from starting capital. | Loss Limits |
| Hard daily limit | Only on accounts bought with one before 2026-11-23 (and some Experimental ones). Resets 20:00 ET. | Loss Limits |
| Self-matching | Your own orders filling each other, on any of your accounts, results in a ban. | Overview; Terms 5(l) |
| Exploiting latency, pricing errors, venue differences | Prohibited. | Terms 5(m) |
| VPN | Prohibited when used to circumvent the agreement's restrictions. | Terms 5(o) |
| Leverage cuts | Reduced caps Fri 4:10 PM ET to reopen, and around NFP, CPI, PPI, FOMC and NVDA earnings. Positions over the cap are reduced, or closed in full when the account is >1% down. | Temporary Leverage Limits |
| Locked markets | Positions cannot be closed or adjusted while a market is locked. | Markets |

## Not resolved: questions for Vest support (ask in writing, keep the reply)

1. API trading is unavailable on funded accounts. Does that also cover a program operating the normal web page in my own logged-in browser?
2. If browser automation is allowed, may it run **unattended** and place orders without me confirming each one?
3. Is software I wrote for my own account a "Third-Party Tool" under section 9, and could using it affect payouts?
4. Do any "Program Rules" shown inside my account add automation, minimum-hold-time or order-frequency limits beyond the public pages?
5. May the bot read displayed prices and positions automatically, even if it places no orders?
6. May I run it from a server (VPS), or only from my own computer?
7. For my $500 Instant account: is the floor fixed at $490 for the life of the account, on equity including unrealized P&L and funding, and is there really no daily loss limit?
8. Are historical candles available as an export, and can I use them for backtesting?
9. What are the tick size, minimum size, size step, initial margin ratio and liquidation cost for each market I trade?

Until 1 and 2 are answered "yes" in writing, an API ban must not be read as permission for desktop automation.

## What this changes in the bot

* Configured for the owner's $500 Instant account: platform floor $490 (**UNVERIFIED**: fixed or trailing not confirmed), own emergency stop $492.50 (provisional assumption)
  (docs/OPERATIONS.md, Risk settings).
* The bot's daily limit is its own and runs on UTC; Vest publishes no hard daily limit for Instant accounts.
* Not handled yet: Temporary Leverage Limits, holiday schedules, stock-split wind-downs, flattening before weekend locks.
