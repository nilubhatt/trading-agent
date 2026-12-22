# Late-trend final flag: failed with-trend breakout of a small pattern, traded back through it (SPY, QQQ, IWM) (pre-registered Dec 21 2026)

Written and committed BEFORE any test. Nothing below changes after a result; a fail is final.

## Why

Rank 5 on the senior expert's second ranked list (knowledge-base/sme/ranked.md, Dec 21 2026).

The bonus lessons on ii/ioi/OO (B15, B16) and the final-flag lessons (23a, 23b, 42a, 45c, 48h, A11) all describe the same event: a small pattern 20-30 bars into a trend breaks out with the trend, the breakout fails within 1-4 bars, trapped breakout traders exit and price returns to the pattern (its apex) or beyond. This is a trapped-trader setup with an exact trigger and a near target, unlike the climax-bar fades that lost in our tests.

Context: Late in an intraday trend leg (20+ bars into a one-sided leg) after the trend has already made its extreme; the small pause forms at the day's extreme. News: Ordinary sessions (rank 1 exclusions); skip FOMC days from 13:30.

Closest earlier tests and what is different (the senior's words): Closest earlier tests: the late-climax fade (Q61, fade the biggest bar of a 30-bar run) lost on XLF, UNG, GLD and XLE and the UNG hold form failed deflated Sharpe; the reversal after a tight channel (Q65) failed walk-forward on IWM; the two-bar reversal at a 12-bar extreme (Q53) lost on sectors; the climax-range fade is dead after the engine fix; the early-extreme reversal failed because probes kept going. What is different: the trigger is a with-trend breakout of a small pause that fails within 4 bars (trapped traders), not the size of a climax bar or a reversal bar alone; the stop sits above the failed breakout's extreme; the target is the pattern itself (near), with a 12-bar time exit; index ETFs only. A11 (final flag) and the ii/ioi final-flag rules have never been tested.



## The rule (5-minute regular-hours bars numbered from 1; bar 1 = 09:30-09:35; strategy module src/trading_agent/strategies/final_flag_fail.py)

Prices are mirrored for bear legs (high <-> -low) so one bull-leg state machine serves both ways. Bull leg
(short trade), 5-minute bars numbered from 1, R20 and EMA20 carried across days:
- Small pattern P completing at bar p (25-70): ii (mother bar + two inside bars), ioi (inside, outside,
  inside) or 3-6 bars whose high-low span is <= 1.5 x R20. Checked in that order (ii, ioi, then 6..3 bars);
  the first pattern that meets every condition is locked and watched until it resolves.
- Late leg: S = the day's lowest low before P's first bar (the latest bar if tied); P's first bar is at
  least 20 bars after S and at least 75% of the closes after S through p are above the EMA.
- P's high is within 0.25 x R20 of the day's high at bar p.
- Breakout: a bar in p+1..p+6 with a high at least 1 cent above P's high (bar B); else the pattern expires.
- Failure: a good bear bar in B+1..B+4 closing below P's high; the next bar closes below its low -> market
  at the following open (the live engine has no resting stop entry).
- Stop 1 cent above the highest high from B through the trigger bar; fixed. Skip if the stop is not above
  the trigger close, risk > 1.5 x R20, or P's low is less than 1R below the trigger close.
- ``final_flag_fail`` exits when a bar closes beyond P's low, or after the close of the 12th bar held
  (the entry bar is bar 1), or 15:55. ``final_flag_fail_close`` (control) holds the same entries to 15:55.
- One trade per ETF per day; skip scheduled FOMC days, days that opened 1.5%+ from the prior close and
  days after an outsized day (prior range > 2.5 x the 20 days before it).

The senior's full rule text, for reference: Bars and R20 as above; EMA20 on 5-minute closes. BULL leg (mirror for bear legs): leg start S = the day's lowest low before the pattern; the leg is late if the pattern's first bar is at least 20 bars after S and at least 75% of closes since S are above EMA20. Small pattern P ending at bar p: either ii (two consecutive inside bars), ioi (inside, outside, inside), or 3-6 consecutive bars whose total range <= 1.5*R20; P's high within 0.25*R20 of the day's high at bar p. With-trend breakout: a bar within 6 bars after p trades at least 1 cent above P's high. Failure: within 4 bars after that breakout bar, a good bear signal bar (body >= 40% of range, close in lower third) closes below P's high; place a sell stop 1 cent below its low, valid next bar only. Stop: 1 cent above the highest high since the breakout. Target: P's low (counted only if traded through); skip if less than 1R away or if risk > 1.5*R20 or the stop is not above entry. Time exit: at the close of the 12th bar after entry, or 15:55. One trade per ETF per day; same-direction index signals one bet; fixed % equity risk; lab costs.

What would show it doesn't work (senior): On 2016-2024: net bps per trade <= 0 after costs; fewer than 7 of 9 years positive; deflated Sharpe < 0.95 or PBO >= 0.2; fails random-direction entries at the same bars and geometry in 95% of runs; fewer than about 300 trades; or the stop-hit share is not below the random-walk rate for the same geometry.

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
   entry bar 11:40-15:35 (slots 26-73), a random way, same holding time, same notional, same costs).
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

## Result (Dec 22 2026, run 50950955116): FAILED, final

Only 10 trades in nine years (needs 300): rule -$120 (30% wins, 1/9 years up, beat random 28%), control -$231. Full report: knowledge-base/research/patterns/final-flag-fail-v1-2026-12-22.md. The rule stays off; no re-tuning.
