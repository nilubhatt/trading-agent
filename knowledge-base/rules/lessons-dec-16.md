# Five lessons made live for Thursday Dec 17 (Nil's manual override)

## The override

The learning expert wrote these five lessons from the first three paper sessions (Dec 14-16:
17 trades, strategy net -$84.26). The discipline rule holds back any change until there are 20
live trades over 5 sessions. Nil overrode that hold on Dec 16 at 22:24 UTC, in his words:

> "I think those changes are good enough to go now.. why waste tomorrows session.. all 5 are signed off by me"

- Logged as a manual override by Nil. Paper trading only.
- Untouched: the 1% daily loss stop, the 10% drawdown halt, $100 risk per trade, the risk gate,
  flat by the close. Every rule below can only make the system pickier or protect profit; none
  adds risk.
- None needs a new settings signature. The four filters are fixed in code; the profit lock is a
  new exit setting whose default applies to the signed settings as they are. The nightly review
  can't loosen any of them (the lock settings are human-only, like the profit target).

## The five rules

1. **One index bet per direction: REMOVED Dec 22 2026.** This limit was not Nil's rule. The
   learning expert noted on Dec 16 that SPY, QQQ and IWM firing together are close to one bet; I
   (Claude) turned that note into a hard block after Nil's sign-off, which went further than what
   he signed. Nil, Dec 22: "Who made the 1 index limit.. not me", then "yeah" to removing it from
   live paper trading. Live from Tue Dec 22: SPY, QQQ and IWM may each hold a trade the same way
   at once, so one bad index move can cost about $300 instead of $100; the 1% daily stop still
   caps the day. Research can switch the old check back on in memory with
   `research.trend_test.index_bet_limit_on()` so tests registered Dec 17-21 still reproduce.
   (Code: `INDEX_CLUSTER = ()`; `Engine._cluster_block` is now a no-op.)
2. **Lock in profit (give-back).** Once the best open profit reaches 1x the risk budget ($100), the
   stop keeps 50% of that best profit, and keeps rising with it. Exit settings `lock_from_r = 1.0`,
   `lock_keep_pct = 0.5` (human-only). The "half off at +$100, trail the rest" variant needs
   partial exits, which the live order code doesn't do yet, so the tighter-lock version went in.
   The nightly past-data run compares lock on vs off over every year since 2016 (results version 4,
   section "Profit lock").
3. **Fill drift.** If an entry fills so far from the planned price that it has used more than 40% of
   the stop room, the trade closes at the next bar. Moving the stop to make room would loosen it,
   which the risk gate refuses. (Code: `MAX_FILL_DRIFT`.)
4. **Costs.** A trade whose round-trip costs (both half spreads plus stop slippage) would be more than
   10% of its risk budget is skipped. This mostly hits quick UNG and XLE trades with tight stops.
   (Code: `MAX_COST_SHARE`.)
5. **Scheduled releases.** No new entries from 30 minutes before to 10 minutes after a release that
   moves the ETF: XLE on Wednesday's EIA oil inventories (10:30 ET), UNG on Thursday's EIA gas
   storage (10:30 ET), UNG and XLE on Friday's rig count (13:00 ET), and every ETF in the groups a
   calendar event moves (FOMC, CPI, jobs, from knowledge-base/calendar/). Open trades are managed
   as usual. (Code: `NEWS_BEFORE_MIN`, `NEWS_AFTER_MIN`, `Engine.set_events`.)

Tests: tests/test_lessons_dec16.py. The behavior-lock test turns these five off and checks every
other decision still matches the locked fingerprints.
