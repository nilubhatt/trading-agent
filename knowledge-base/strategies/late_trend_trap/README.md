# Late trap on a trend day: buy the late, unusually deep pullback (sell the late rally on bear trend days), target the day's extreme, SPY, QQQ, IWM (pre-registered Dec 21 2026)

Written and committed BEFORE any test. Nothing below changes after a result; a fail is final.

## Why

Candidate 3 on the senior expert's Dec 21 ranked list. Brooks's end-of-day trap lessons (course lessons
B01 and 48k), the late-larger-pullback rule (lesson 14e) and the trend-resumption-day description
(Trading Price Action: Trends, ch. 1) all say that late in a small-pullback trend day the first unusually
large pullback, or a late counter-trend run, usually traps counter-trend traders and the day closes near its
extreme.

Closest earlier tests, and what is different here:

- Trend-day pullback (strategies/trend_day_pullback, research/patterns/trend-day-v1-2026-12-17.md): Always In
  from 10:05, tight channel, entries until 14:30, trailing exit. Failed, PBO 0.56. It made money on strong
  trend days and lost about the same on days that looked like trend days in the morning.
- Trend-day repeat and its free version (strategies/trend_repeat, strategies/trend_repeat_free,
  research/patterns/trend-day-repeat-v1-2026-12-18.md, trend-day-repeat-free-v1-2026-12-18.md): same split,
  +$19.5k / +$31.1k on strong trend ETF-days and -$21.2k / -$33.1k on the others.
- The choppy-day filter (research/patterns/chop-filter-live-v5-2026-12-17.md): the 10:30 shape of the day did
  not tell what the rest of the day would do.
- H2 pullback with the daily trend (strategies/h2_trend_pullback, research/patterns/h2-trend-v1-2026-12-18.md)
  and the first-EMA-test rule Q50 (research/patterns/scan-Q-2026-12-14.md): lost.
- 13:00-14:30 range breakout held to the close (strategies/late_range_breakout,
  research/patterns/late-range-v1-2026-12-18.md): late breaks of a quiet afternoon did not run.
- Afternoon resumption B55 (research/patterns/scan-round4-news-insider-2026-12-14.md): only 5-8 trades.

What is different: the day is judged at 14:00, not 10:30, with information known at that time; entries only
after 14:00 and only after a pullback that is unusually deep for that day (the opposite of the tight-channel
condition that failed); one trade a day with a target at the day's extreme, not repeated scalps or a trail.
The senior's note: if this also shows the strong-day / look-alike split, the trend-day family should be closed
until the pre-open selector (rank 10 on the same list) is decided.

## The rule (SPY, QQQ, IWM; 5-minute regular-hours bars numbered from 1; bear is the mirror)

Bar 1 = 09:30-09:35; bar n starts at 09:30 + 5(n-1) minutes; bar 54 closes at 14:00, bar 72 at 15:30.
R20 = mean high-low range of the last 20 five-minute bars, carried across days. EMA20 = 20-bar EMA of
5-minute closes, carried across days. Daily ATR(14) = mean true range of the last 14 completed days (the
strategy's own list of completed days).

1. **Bull trend day, judged at the close of bar 54 (14:00):** close54 - today's open >= 0.5 x ATR(14);
   close54 >= day low + 0.7 x (day high - day low); at least 70% of the closes of bars 13-54 (42 bars, so at
   least 30) above EMA20 (each close compared with the EMA after that close is folded in).
2. **Pmax**, the day's largest earlier pullback: for each bar k in 7-54, the day's high through bar k-1 minus
   bar k's low; Pmax = the largest of these (0 if none is positive). This includes a pullback still in progress
   at 14:00.
3. **Late pullback, bars 55-72:** H = the day's high (it moves up whenever a bar makes a new high, which starts a
   new pullback); L = the lowest low of the bars after the bar that made H (a pullback that began before 14:00
   counts from its start). The pullback qualifies while D = H - L >= 1.5 x Pmax, D >= 1.0 x R20, and
   L >= day low + 0.5 x (H - day low).
4. **Signal bar:** the first good bull bar (body >= 40% of its range, close in the top third of its range) whose
   low <= L + 0.5 x R20, while the pullback qualifies (L and D include the signal bar itself), closing no later
   than bar 72 (15:30).
5. **Trigger (adaptation, as in the other candidates):** the live engine has only market entries at the next
   bar's open, so "buy stop 1 cent above the signal bar's high, valid next bar only" becomes: the very next bar
   closes above the signal bar's high -> the Signal is emitted at that bar's close -> market at the following
   open. Risk and skip conditions are checked at that trigger bar's close.
6. **Stop:** 1 cent below the lowest low since H, through the trigger bar. It never moves (no breakeven, trail,
   giveback or profit lock). Skip if risk (trigger close - stop) > 1.5 x R20 or the stop is not below the
   trigger close.
7. **Target:** H + 1 cent, "counted only if traded through": checked at bar closes; a close at or above the
   target -> out at the next open. Skip if the target is less than 1R above the trigger close. Otherwise out at
   15:55 (the engine flattens).
8. **Bear day:** the mirror: open-to-close54 move <= -0.5 x ATR, close54 in the bottom 30% of the range, 70% of
   the closes below EMA20, Pmax from the day's low, a late rally of depth >= 1.5 x Pmax that holds the lower
   half of the day, a good bear signal bar (close in the bottom third) near the rally's high, the next bar closes
   below its low, stop 1 cent above the highest high since the day's low, target the day's low - 1 cent.
9. One trade per ETF per day. Same-direction index signals count as one bet (engine lesson, automatic).
10. Size: risk 0.05% of the account ($50 on $100,000; Nil, Dec 18), whole shares.
11. Ordinary sessions only, decided at the open from data known then: skip scheduled FOMC days (the 14:00
    statement falls inside the window), days the ETF opened 1.5% or more from its prior close, and days after an
    outsized day (prior range > 2.5 x the average range of the 20 days before it). The strategy also needs 21
    prior sessions of its own history. CPI, jobs-report and megacap-earnings days are NOT tagged in our history
    and are not filtered; the engine's release blackout (no entries 30 minutes before to 10 after a release)
    still applies.

### Points the senior's text left open, settled here before any test

- "The first good bull signal bar": one signal bar per pullback. If its trigger fails (or the trade is skipped
  by the risk, target or engine checks), no later bar of the same pullback can signal; a new pullback starts only
  after a new day high (new day low on bear days).
- "Lowest low since H" excludes the bar that made H (its low may have come before its high) and includes the
  pullback bars before 14:00 when H was made before 14:00.
- Pmax uses the high through the previous bar, so a bar that makes a new high does not count its own range as a
  pullback. It includes a pullback still in progress at 14:00; that pullback then has to deepen by half again
  after 14:00 to qualify.
- "Closes above EMA20" uses the EMA including that bar's close; a close exactly on the EMA counts as neither.
- The engine's settings v5 take no new entries from 15:30 (a Signal at a bar that ends at 15:30 or later is not
  taken). So in practice the last trigger bar that can trade is bar 71 (closing 15:25) and the last signal bar is
  bar 70; signal bars 71-72 are written into the rule but cannot trade. The engine setting is not changed for
  this test.
- The strong-trend-day label for the extra pass check is the exact function the earlier trend-day tests used
  (research/trend_test.py, strong_days): open to close 1% or more, closing in the outer fifth of the day's range,
  either way, per ETF-day.

## Versions (2, same entries, differing only in the exit)

| Version | Strategy | Exit |
|---|---|---|
| rule | late_trend_trap | target H + 1 cent at bar closes (out at the next open), else 15:55 |
| close | late_trend_trap_close | the CONTROL: the same entries held to 15:55, no target |

Only the rule version can pass. The control is reported and feeds PBO.

## Everything else

The live engine with settings v5 (risk gate, 1% day stop, 10% halt, sit-out rule, the five Dec 16 lessons,
$50,000 notional cap, fill buffer, spread, fees, stop slippage). One fresh $100,000 account a year; design
years 2016-2024 only; 2025-2026 stays locked. Trial keys: LTT_rule|SPY+QQQ+IWM and LTT_close|SPY+QQQ+IWM.

## Pass rules (the rule version must meet all)

1. Net profit after all costs over 2016-2024.
2. Made money in at least 70% of the 9 years (7/9).
3. Beat random entries in at least 95% of 200 draws (same number of trades, a random index ETF design day, a
   random entry bar 14:05-15:35 (slots 55-73), a random way, same holding time, same notional, same costs).
4. PBO across the 2 versions (daily P&L) under 0.2.
5. Deflated Sharpe at least 0.95, counting every trial in research/patterns/trials.jsonl plus these 2.
6. Random-walk gate: on a random walk with jumping daily volatility it must NOT beat random 95%.
7. At least 300 trades across the three ETFs.
8. Extra, from the senior's falsified_if ("the profit again comes only from days that end as strong trend days
   while the other qualifying days lose it back"): the rule version must be net positive on its trades on
   ETF-days NOT labelled strong trend days. The report splits trades and net by the label.
9. Extra, from the senior's falsified_if ("fails random-direction entries at the same bars and geometry in 95%
   of runs"): beat random-direction entries at the same bars in at least 95% of 200 draws: each trade keeps its
   own entry and exit prices and costs and a coin decides the way (the other way earns minus the same gross).
   The stop and target are not re-simulated for the flipped way; the holding time is the same.

Also reported, not a pass rule: **desk_bar** = rule version net > 0 AND beat random entries >= 95% (the
combined desk's joining test).

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper only on Nil's signature.
A fail is final: no re-tuning; a new idea needs a new page.

## Also reported (facts)

Trades, win rate, average win and loss, exits by reason (share of stops hit), cost per trade as a share of risk,
results by year, by ETF and by side, and the strong-trend-day split for both versions.

## Result (Dec 22 2026, run 50945767682): FAILED, final

No trades at all in nine years, on real data or on the random walk. The conditions nearly rule each other out: a late pullback 1.5 times deeper than the day's earlier largest one, on a day closing in its top 30% at 14:00, that still holds the upper half of the day. Full report: knowledge-base/research/patterns/late-trend-trap-v1-2026-12-22.md. The rule stays off; no re-tuning.
