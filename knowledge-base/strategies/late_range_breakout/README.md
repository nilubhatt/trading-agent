# Late-day breakout of the quiet 13:00-14:30 range, SPY and QQQ (pre-registered Dec 18 2026)

Written and committed BEFORE any test. Nothing below changes after a result; a fail is final.

## Why

Candidate 5 on the senior expert's first ranked list (knowledge-base/sme/ranked.md, Dec 18): a quiet early
afternoon that breaks late tends to run into the close (Brooks trend resumption and late breakouts; our own
late-day facts). Context: SPY and QQQ only, the last 90 minutes, ordinary days, no FOMC days (the 14:00
statement sits inside the range).

Closest earlier tests and why this is a new idea, not a re-tune: late-day trend C10a on QQQ (enter at 14:00
the way of the move) was 6.0 bps a trade but could be luck; last-hour drift C13 made 1.4 bps after spread;
afternoon trend resumption B55 had only 5-8 trades; the 18-bar range breakout O1f lost on sector ETFs. Here
the trigger is a break of the 13:00-14:30 range itself, not a fixed time or the morning range, index only.

## The rule (5-minute regular-hours bars; short is the mirror of long)

- AR = high and low of bars 43-60 (13:00-14:30 ET). R20 = mean range of the last 20 bars.
- Breakout bar: in bars 61-66 (closing 14:35-15:00), the first bar that closes at least 0.25 x R20 above
  AR high (long) or below AR low (short). Only the first breakout bar of the day counts.
- Entry (the live engine has no resting stop entry, so the "stop 1 cent beyond the breakout bar" becomes):
  - version **confirm**: the next bar closes beyond the breakout bar's high (low) -> market at the
    following open; otherwise no trade that day.
  - version **direct**: market at the open of the bar after the breakout bar.
- Stop: 1 cent beyond the other side of AR; fixed. Skip if the stop is not beyond the entry close.
- Exit: 15:55 only (no target). One trade per ETF per day; SPY and QQQ the same way count as one bet.
- Size: risk 0.05% of the account (Nil, Dec 18), whole shares.
- Days: skip scheduled FOMC days, days that opened 1.5% or more from the prior close, and days after an
  outsized day (prior range more than 2.5 x the average of the 20 days before it), as in
  strategies/early_extreme_reversal. The engine's release blackout also applies.

## Everything else

The live engine with settings v5 (risk gate, 1% day stop, 10% halt, sit-out rule, the five Dec 16 lessons,
$50,000 notional cap, fill buffer, spread, fees, stop slippage). One fresh $100,000 account a year; design
years 2016-2024 only.

## Pass rules (each version on its own; all must hold)

1. Net profit after all costs over 2016-2024.
2. Made money in at least 70% of the 9 years.
3. Beat random entries in at least 95% of 200 draws (same number of trades, a random SPY or QQQ design
   day, a random bar 14:35-15:05, a random way, held to 15:55, same notional, same costs).
4. PBO across the 2 versions (daily P&L) under 0.2.
5. Deflated Sharpe at least 0.95, counting every trial in research/patterns/trials.jsonl.
6. Random-walk gate: on a random walk with jumping daily volatility it must NOT beat random 95%.

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper only on Nil's
signature. A fail is final: no re-tuning; a new idea needs a new page.

## Result (Dec 18 2026, run 50228077430): FAILED, final

Both versions lost over 2016-2024: confirm -$195 on 236 trades (47% wins, 3/9 years up, beat random 35%),
direct -$587 on 653 trades (49% wins, 2/9 years, 39%). PBO 0.62; deflated Sharpe 0. Most trades ended flat at
15:55 with small wins and losses ($18-21 vs $17-22): the late break of a quiet afternoon range did not run
into the close on SPY or QQQ. Full report: knowledge-base/research/patterns/late-range-v1-2026-12-18.md.
The rule stays off; no re-tuning.
