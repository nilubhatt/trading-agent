# Late sell-vacuum test of the open on range days: buy the bounce off the open (SPY, QQQ, IWM) (pre-registered Dec 21 2026)

Written and committed BEFORE any test. Nothing below changes after a result; a fail is final.

## Why

Rank 6 on the senior expert's second ranked list (knowledge-base/sme/ranked.md, Dec 21 2026).

Lessons 48h, 48k and B03 describe the late test of the open on range days from the other side: a late sell vacuum of big bear bars into the open usually finds buyers there (often a higher-low double bottom), and the bounce is held into the close. It is a different use of the open than the fade-to-the-open rules we tested: it trades the bounce at the open after price reaches it, not the move toward it.

Context: Range-type days: by 14:00 price is above (below) the open but the day's range is no larger than a normal day's, and a fast late move (sell vacuum) carries price back to the open. News: Ordinary sessions; skip FOMC days and the rank 1 exclusions.

Closest earlier tests and what is different (the senior's words): Nothing with this trigger was tested. Related results all concern moving toward the open, not bouncing off it: fading a strong first 30 minutes back to the open (O3f) lost on every ETF; the middle-third fade to the open (Q31) had nothing pass; our measurement shows strong opens return to the open less often than a random walk (54% vs 66%). The difference here is the open used as late support after price reaches it with a fast sell-off, on a day that is not a big trend day, with a stop below the test low and a 2R target.



## The rule (5-minute regular-hours bars numbered from 1; bar 1 = 09:30-09:35; strategy module src/trading_agent/strategies/open_bounce_late.py)

Long side (short is the mirror: prices are negated, high <-> low), 5-minute bars numbered from 1:
- At the close of bar 54 (14:00 ET): close >= today's open + 1.0 x R20 and the day's range so far
  <= 1.0 x daily ATR(14). (Mirror: close <= open - 1.0 x R20 arms the short side.) One side a day.
- Sell-off: from the highest high since bar 54 (a new high starts it again). The test bar is the first
  bar in 55-72 whose low comes within 0.25 x R20 of the open. It counts only if the sell-off up to and
  including it holds at least 2 bear trend bars (close < open, range >= 1.0 x R20, close in the lower
  third) and its low is no more than 0.5 x R20 below the open; otherwise the day is done.
- Signal: in the 6 bars after the test bar (and no later than bar 72), the first good bull bar (body
  >= 40% of its range, close in the upper third) whose low is within 0.5 x R20 of the open.
- Trigger: the next bar closes above the signal bar's high -> market at the following open. One shot.
- Stop: 1 cent below the lowest low since the sell-off began (through the trigger bar); fixed. Skip if
  risk > 1.5 x R20 or the stop is not below the trigger close.
- ``open_bounce_late`` exits at 2R from the trigger close (checked at bar closes) or 15:55;
  ``open_bounce_late_close`` (the control) holds the same entries to 15:55.
- One trade per ETF per day; skip scheduled FOMC days, days that opened 1.5%+ from the prior close and
  days after an outsized day (prior range > 2.5 x the 20 days before it).

The senior's full rule text, for reference: Bars and R20 as above; daily ATR(14) from prior days. LONG (mirror short below the open): at the close of bar 54, close54 >= today's open + 1.0*R20 and the day's range so far <= 1.0*ATR(14). In bars 55-72: a sell-off containing at least 2 bear trend bars with range >= 1.0*R20 and close in their lower third brings a bar low to within 0.25*R20 of the open (a pierce of up to 0.5*R20 below the open is allowed). Signal: within 6 bars after that bar, the first good bull signal bar (body >= 40% of range, close in top third) whose low is within 0.5*R20 of the open; buy stop 1 cent above its high, valid next bar only. Stop: 1 cent below the lowest low since the sell-off began; skip if risk > 1.5*R20 or the stop is not below entry. Target: 2R (counted only if traded through); otherwise exit at 15:55. One trade per ETF per day; same-direction index signals one bet; fixed % equity risk; lab costs.

What would show it doesn't work (senior): On 2016-2024: net bps per trade <= 0 after costs; fewer than 7 of 9 years positive; deflated Sharpe < 0.95 or PBO >= 0.2; fails random-direction entries at the same bars and geometry in 95% of runs; fewer than about 300 trades; or stop-hit share not below the random-walk rate.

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
   entry bar 14:05-15:35 (slots 55-73), a random way, same holding time, same notional, same costs).
4. PBO across the 2 versions (daily P&L) under 0.2.
5. Deflated Sharpe at least 0.95, counting every trial in research/patterns/trials.jsonl plus these 2.
6. Random-walk gate: on a random walk with jumping daily volatility it must NOT beat random 95%.
7. At least 300 trades across SPY, QQQ and IWM.
8. Stop-hit share (from the senior's falsified_if): the share of the rule version's trades that exit at the
   stop on real data must be LOWER than on the random-walk run (same geometry).

Also reported, not a pass rule: **desk_bar** = rule version net > 0 AND beat random entries >= 95% (the
combined desk's joining test).

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper only on Nil's
signature. A fail is final: no re-tuning; a new idea needs a new page.

## Result (Dec 22 2026, run 50953316507): FAILED, final

Only 4 trades in nine years (needs 300): rule -$65, 0/9 years up, beat random 22%. Full report: knowledge-base/research/patterns/open-bounce-late-v1-2026-12-22.md. The rule stays off; no re-tuning.
