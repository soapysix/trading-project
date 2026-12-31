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
7. Which account type and Max. Drawdown do I have, and does it carry a hard-breach Daily Loss Limit?
8. Are historical candles available as an export, and can I use them for backtesting?
9. What are the tick size, minimum size, size step, initial margin ratio and liquidation cost for each market I trade?

Until 1 and 2 are answered "yes" in writing, an API ban must not be read as permission for desktop automation.

## What this changes in the bot

* `risk.max_total_drawdown` / `broker_limits.max_total_drawdown` with `risk.account_start`: new entries are refused when the floor is within two
  full losses. **Set this to your account's real figure.** At 0.5% risk, a 4% instant account closes after about eight net losing trades.
* The bot's 1% daily loss day runs on UTC, Vest's on 6 PM or 8 PM ET; keep the bot's limit well inside Vest's.
* Not handled yet: Temporary Leverage Limits, holiday schedules, stock-split wind-downs, flattening before weekend locks.
