# Trading-range open: edge reversal inside the opening range, target the middle (SPY, QQQ, IWM) (pre-registered Dec 21 2026)

Written and committed BEFORE any test. Nothing below changes after a result; a fail is final.

## Why

Rank 2 on the senior expert's second ranked list (knowledge-base/sme/ranked.md, Dec 21 2026).

Brooks's TR-open lessons (B05, the opening-scalping video and lesson 48d) say that when bars 1-10 look like a range the right trades are reversals near the edges toward the middle, with stop entries off small or good bars near the bottom (mirror at the top), never stop buys in the top third, and scalp-size targets. Our own measurements back the range-holds part and reject far targets: after an 18-bar range breaks, the other end holds 87% of the time versus 63% on a random walk, while the measured-move target is reached only 18% versus 40%. Brooks's 18-bar-edge front-run (B13) and the TTR edge scalp point the same way. The TR-open classification at 10:00 is a context none of our failed fades used.

Context: Trading-range (limit-order) opens only: the first 30 minutes show tails, small bodies and overlap. Trend opens, breakout opens and days whose range breaks out produce no trade. News: Ordinary sessions only (same exclusions as rank 1). On days with a 10:00 ET scheduled release, start signals at bar 8.

Closest earlier tests and what is different (the senior's words): Closest earlier tests: the early-extreme reversal after 11:00 (fade the day's extreme, target the day's midpoint) failed because probes of the extreme kept going; the course false_break_fade at opening-range and prior-day levels had no edge; B11 breakout-mode open and the O1/O3/O4 open rules were losing or not significant; the IWM 15-minute failed-breakout fade was a near miss that could be luck. What is different: trades only on days classified as trading-range opens at 10:00 (none of those tests had this filter); entries are taken inside the range before any breakout, not after a probe beyond the extreme; the window is 10:00-11:30, not after 11:00; there is a 12:30 time exit. B13 itself (reversal at the 18-bar range edge) is not in this catalog's test facts; check the full log and, if B13 was run on SPY/QQQ/IWM and lost, note it beside this trial.

The 10:00-release clause (start signals at bar 8) cannot be applied, because release days are not tagged in our history. B13 (reversal at the 18-bar range edge) has no index-ETF result in our trial log, so there is nothing to record beside this trial.

## The rule (5-minute regular-hours bars numbered from 1; bar 1 = 09:30-09:35; strategy module src/trading_agent/strategies/tr_open_edge.py)

5-minute regular-hours bars numbered from 1 (bar 1 = 09:30-09:35). Long side (short is the mirror):
- R20 = mean high-low range of the last 20 bars, carried across days.
- TR-open test at the close of bar 6 (10:00): (a) at least 4 of bars 1-6 have a body under 50% of their
  range; (b) at least 3 of bars 2-6 overlap the prior bar by at least 50% of the smaller bar's range;
  (c) bar 6 closes in the middle 50% of the bars 1-6 range; (d) at most one of bars 1-6 is a good trend bar
  (body >= 60% of range and range >= R20). Not all true: no trade today.
- OR_t = high and low of today's bars 1..t-1. The TR-open state ends (no new trades) once a bar from bar
  7 on closes 0.5 x R20 or more beyond its OR_t.
- Signal bar t in 7-24: OR_t height >= 2 x R20; a bull bar (close > open, close in the top half of its
  range, range <= R20) with its low inside the bottom 25% of OR_t and its high NOT in the top third of OR_t.
- Trigger (no resting stop entries in the live engine): the next bar closes above the signal bar's high
  -> market at the following open.
- Stop: 1 cent below the OR low at entry (today's low through the trigger bar); fixed. Target: the OR
  midpoint at entry, counted only when a bar closes 1 cent through it (out at the next open). Skip if
  risk > 1.5 x R20, if the stop is not below the trigger close, or if the target is under 1R away.
- ``tr_open_edge`` exits at the target or at the close of bar 36 (12:30); ``tr_open_edge_close`` (the
  control) takes the same entries and holds to 15:55.
- At most 2 trades per ETF per day, one open at a time. Skip scheduled FOMC days, days that opened 1.5%+
  from the prior close and days after an outsized day (prior range > 2.5 x the 20 days before it).

The senior's full rule text, for reference: Bars: 5-minute regular-hours bars; R20 as in rank 1 (carried across days). TR-open test at the close of bar 6: (a) at least 4 of bars 1-6 have body < 50% of their range; (b) at least 3 of bars 2-6 overlap the prior bar by >= 50% of the smaller bar's range; (c) bar 6 closes inside the middle 50% of the bars 1-6 range; (d) at most one of bars 1-6 is a good trend bar (body >= 60% of range and range >= 1.0*R20). If not all true: no trade today. OR_t = high and low of today's bars 1..t-1. LONG (mirror short): in bars 7-24, if OR height >= 2.0*R20 and a bull signal bar (close > open, close in the top half of its range, range <= 1.0*R20) has its low inside the bottom 25% of OR_t, place a buy stop 1 cent above its high, valid next bar only. Never place a buy stop off a bar whose high is in the top third of OR_t. Stop: 1 cent below the OR low at entry. Skip if risk > 1.5*R20 or the stop is not below the entry. Target: OR midpoint at entry, as a limit counted only if traded through by 1 cent; skip if the target is less than 1R away. Exit at the close of bar 36 if neither is hit. The TR-open state ends (no new trades) once any bar closes >= 0.5*R20 beyond the OR. Max 2 trades per ETF per day, one open at a time; same-direction index signals count as one bet; fixed % of equity risk; lab costs.

What would show it doesn't work (senior): On 2016-2024: net bps per trade <= 0 after costs; fewer than 7 of 9 years positive; deflated Sharpe < 0.95 or PBO >= 0.2; fails random-direction entries at the same bars with the same geometry in 95% of runs; target-hit rate not above the random-walk rate for the same geometry; or fewer than about 300 trades.

## Everything else

The live engine with settings v5 (risk gate, 1% day stop, 10% halt, sit-out rule, the five Dec 16 lessons,
$50,000 notional cap, fill buffer, spread, fees, stop slippage). Risk 0.05% of the account (Nil, Dec 18),
fixed stop. One fresh $100,000 account a year; design years 2016-2024 only; 2025-2026 stays locked.
Entries: the live engine has no resting stop or limit orders, so "a stop 1 cent beyond the signal bar, valid
next bar" becomes "the next bar closes beyond the signal bar -> market at the following open", and a limit
target "counted only if traded through" becomes "a bar closes beyond it -> out at the next open".
Ordinary sessions only: skip scheduled FOMC days, days that opened 1.5%+ from the prior close and days after
an outsized day (prior range > 2.5 x the 20 days before it). CPI and jobs days and megacap report days are
not tagged in our history, so they are not filtered.

## Versions

- **rule**: the rule as written above. Only this version can pass.
- **close**: the control: the same entries held to 15:55 with no target or time exit. It feeds PBO and is
  reported; it cannot pass.

## Pass rules (the rule version must meet all)

1. Net profit after all costs over 2016-2024.
2. Made money in at least 70% of the 9 years (7 of 9).
3. Beat random entries in at least 95% of 200 draws (same number of trades, a random design day, a random
   entry bar 10:05-11:35 (slots 7-25), a random way, same holding time, same notional, same costs).
4. PBO across the 2 versions (daily P&L) under 0.2.
5. Deflated Sharpe at least 0.95, counting every trial in research/patterns/trials.jsonl plus these 2.
6. Random-walk gate: on a random walk with jumping daily volatility it must NOT beat random 95%.
7. At least 300 trades across SPY, QQQ and IWM.
8. Target-hit share (from the senior's falsified_if): the share of the rule version's trades that exit at the
   target on real data must be HIGHER than on the random-walk run (same geometry).

Also reported, not a pass rule: **desk_bar** = rule version net > 0 AND beat random entries >= 95% (the
combined desk's joining test).

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper only on Nil's
signature. A fail is final: no re-tuning; a new idea needs a new page.

## Result (Dec 22 2026, run 50939160996): FAILED, final

Only 17 trades in nine years (needs 300): rule -$629 (12% wins, 0/9 years up, beat random 0%, target never reached), control -$586. Quiet trading-range opens with an opening range of 2 x R20 or more almost never happen. Full report: knowledge-base/research/patterns/tr-open-edge-v1-2026-12-22.md. The rule stays off; no re-tuning.
