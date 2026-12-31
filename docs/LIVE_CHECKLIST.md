# Live execution checklist

Live trading is locked in code. `bot live-check` lists what is still unmet. Do these in order; do not skip ahead.

1. **Written permission from Vest.** Ask Vest support, in writing, whether browser UI automation of order entry is permitted on
   your specific funded account, and whether a VPS/VPN is permitted. Keep the reply. If the answer is no or unclear, stop here.
2. **Vest's official rules.** Record the funded account's daily loss, total drawdown and leverage limits in `broker_limits` in the
   config. The bot uses whichever is stricter.
3. **Instrument specifications.** For each symbol you may trade, copy tick size, contract multiplier, minimum size, size step,
   leverage, hours and funding from Vest's own specification into `config/instruments.json` and set `verified: true` with the source.
4. **Costs.** Put Vest's real commission, typical spread and funding into `costs` and set `costs_verified: true`.
5. **Evidence.** Backtest and optimise on real historical data, then paper trade forward on real prices long enough to reach the
   minimum sample. Only setups that pass out-of-sample and forward testing are candidates.
6. **Selectors.** Inspect the normal visible trading page and fill in `config/vest_selectors.json`. Read-only functions first
   (equity, positions).
7. **Execution verification.** With the smallest permitted size and you watching: entry verified, stop verified, target verified,
   close verified, disconnect handling, emergency close. Record this in `config/authorization.json`
   (copy from `authorization.json.example`; this file is git-ignored).
8. **Unlock.** Use a `live` profile config, set the environment variable `VESTBOT_LIVE_AUTHORIZED` to the phrase in
   `vestbot/vest_ui.py`, and change `LIVE_EXECUTION_BUILD_ENABLED` to `True` in that file. That last step is a deliberate code change.

If Vest shows a CAPTCHA or blocks automation at any point, the adapter stops. Do not work around it.
