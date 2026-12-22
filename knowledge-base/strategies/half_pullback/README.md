# 50% pullback of a trend leg with a symmetric 1:1 bracket (SPY, QQQ, IWM) (pre-registered Dec 21 2026)

Written and committed BEFORE any test. Nothing below changes after a result; a fail is final.

## Why

Rank 4 on the senior expert's second ranked list (knowledge-base/sme/ranked.md, Dec 21 2026).

Lessons 44-46 repeat one exact, falsifiable claim: in a bull (bear) trend a limit order at the 50% pullback of the last leg, with the stop at the leg's start and the target at the leg's extreme, is a 1:1 bet that wins about 60% of the time versus 40%. Nison's 50% retracement support and the ArcisFX 38.2-50% strong-trend pullback are independent sources pointing at the same zone. A random walk gives exactly 50% for this geometry, so the claim can be checked cleanly before any trading test; with index spreads under 1 bp the cost hurdle is a few points of win rate.

Context: Intraday trend legs: a leg that makes a new day high (low) of at least 3x the average bar range while the 5-minute trend is clearly one-sided (70% of the last 20 closes beyond the EMA). News: Ordinary sessions (rank 1 exclusions); no orders resting across 14:00 on FOMC days.

Closest earlier tests and what is different (the senior's words): Closest earlier tests: fib_pullback (first 38.2-61.8% pullback after a 4-ATR impulse, confirmation-bar entry, stop beyond 78.6%, breakeven/trailing exits) lost in every group and its late-wide-trail form on index ETFs was about break-even and failed random-entry and deflated-Sharpe checks; fib_pullback_trend is untested and its vault is not clean; the H2 pullback with daily trend failed; the trend-day pullback failed. What is different: no confirmation bar and no trailing exit; a resting limit at exactly 50% with a symmetric bracket fixed by the leg (stop at its start, target at its extreme), so the result is a direct test of the stated probability rather than of an exit scheme; it is measured against the random-walk 50% first. If step 1 fails, do not run step 2 and close the 50%-pullback idea.

## Step 1 (measurement, before any trading verdict)

Every order the rule places on SPY, QQQ and IWM in 2016-2024 is filled as a true resting limit at M. On later
5-minute bars, is the target (H + 1 cent, traded through) or the stop (L - 1 cent) hit first? A bar that
touches both counts as the STOP (no 1-minute look). Orders unresolved by 15:55 are counted apart. Target-first
rate = target / (target + stop). The same measurement runs on the random-walk bars. Step 1 passes only if the
real rate is above 55% (cost break-even plus a margin) AND above the random-walk rate with a two-proportion
z of at least 2.0. Brooks's claim is about 60/40; a random walk gives about 50/50. The measurement and the
trading test use the same order scanner, so they see exactly the same orders.

## The rule (5-minute regular-hours bars numbered from 1; bar 1 = 09:30-09:35; strategy module src/trading_agent/strategies/half_pullback.py)

Bull leg (bear is the mirror), 5-minute regular-hours bars numbered from 1 (bar 1 = 09:30-09:35):
- H = a k=2 swing high at bar h (high strictly above the 2 bars on each side) that is the day's high,
  confirmed at the close of bar h+2, with h+2 in bars 7-66.
- L = the most recent k=2 swing low of the day before bar h. Needs H - L >= 3.0 x R20 (R20 = mean range of
  the last 20 bars, carried across days, at the confirmation bar) and, at bar h, at least 14 of the last
  20 closes above the 20-bar EMA (EMA of 5-minute closes, carried across days).
- M = L + 0.5 x (H - L), on a whole cent (a half cent goes deeper into the pullback). If no bar after h up
  to the confirmation bar traded at or below M, a buy limit at M is live for the next 12 bars (never past
  the bar ending 15:55); it is cancelled once a bar trades above H (a bar that does both counts as above H
  first) and fills only on a bar whose low is at least 1 cent through M.
- Stop 1 cent below L, target H + 1 cent counted only when traded through.

``LegScanner`` finds those orders and their fill bars; the history test's step 1 (research/half_pullback_test.py)
uses the same scanner, so the measurement and the trading test see exactly the same orders.

Live engine adaptation (the engine has no resting limit orders): on the bar that would fill the limit, emit
a market Signal at that bar's close (filled at the next open), stop 1 cent beyond L; skip if that close is not
beyond L or the risk from that close is more than 1.5 x R20. ``half_pullback`` exits once a bar closes beyond
the target (out at the next open), else 15:55; ``half_pullback_close`` (the control) holds to 15:55. At most
2 trades per ETF per day; skip scheduled FOMC days, days that opened 1.5%+ from the prior close and days after
an outsized day (prior range > 2.5 x the 20 days before it).

The senior's full rule text, for reference: Step 1 (measurement, no strategy decision): on 2016-2024 count, for every qualifying order that fills, whether the target or the stop is hit first (1-minute bars to resolve ambiguous 5-minute bars, touching both = stop), and compare with a random walk with the same volatility. Step 2 (trading test, same rules): BULL leg (mirror bear): H = a k=2 swing high (high above the 2 bars on each side) that is the day's high, confirmed at the close of bar h+2 within bars 7-66; L = the most recent k=2 swing low before H; H - L >= 3.0*R20; at bar h at least 14 of the last 20 closes above EMA20. At the close of bar h+2, if no bar since H has traded at or below M = L + 0.5*(H - L), place a buy limit at M, live for 12 bars; cancel if price trades above H first. Fill only if price trades 1 cent through M. Stop: 1 cent below L. Target: H + 1 cent, counted only if traded through. Otherwise exit 15:55. One order per leg, max 2 trades per ETF per day, one open position per ETF; same-direction index positions one bet; fixed % equity risk; lab costs.

What would show it doesn't work (senior): Step 1: target-first rate <= 55% (cost break-even plus margin) or not above the random-walk rate by a margin that survives the luck check. Step 2: net bps per trade <= 0 after costs; fewer than 7 of 9 years positive; deflated Sharpe < 0.95 or PBO >= 0.2; fails random entries with the same geometry in 95% of runs; fewer than about 300 trades.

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
   entry bar 10:10-15:05 (slots 8-67), a random way, same holding time, same notional, same costs).
4. PBO across the 2 versions (daily P&L) under 0.2.
5. Deflated Sharpe at least 0.95, counting every trial in research/patterns/trials.jsonl plus these 2.
6. Random-walk gate: on a random walk with jumping daily volatility it must NOT beat random 95%.
7. At least 300 trades across SPY, QQQ and IWM.
8. Step 1 must pass (below). If step 1 fails, the candidate FAILS at step 1 and the 50%-pullback idea is
   closed; step 2's numbers are still shown but cannot pass.

Also reported, not a pass rule: **desk_bar** = rule version net > 0 AND beat random entries >= 95% (the
combined desk's joining test).

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper only on Nil's
signature. A fail is final: no re-tuning; a new idea needs a new page.

## Result (Dec 22 2026, run 50948860478): FAILED, final

FAILED at step 1, so the 50%-pullback idea is closed. On 2,005 fills the target came before the stop 46.6% of the time (752 vs 863; 390 open at 15:55), against 48.5% on the random walk (z = -0.95). Brooks's 60/40 claim did not hold on SPY, QQQ or IWM in any year or either way. Full report: knowledge-base/research/patterns/half-pullback-v1-2026-12-22.md. The rule stays off; no re-tuning.
