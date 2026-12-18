# Two-legged pullback (High 2 / Low 2) to the EMA with the daily trend, SPY, QQQ, IWM (pre-registered Dec 18 2026)

Written and committed BEFORE any test. Nothing below changes after a result; a fail is final.

## Why

Candidate 4 on the senior expert's first ranked list (knowledge-base/sme/ranked.md, Dec 18): the with-trend
pullback is the setup the most sources agree on (Brooks High 2, Raschke's Holy Grail, ArcisFX trend-pullback
candle, Nison's moving-average support). Our earlier pullback rules (EMA20 scalp S2, first EMA touch Q50,
trend-day pullback, fib_pullback with a late trail, VWAP pullback C08p) all failed, and none of them needed
the daily trend to agree or used the two-legged structure with a 2R target. The senior asked to run only one
of this and fib_pullback_trend; this one runs, fib_pullback_trend stays untested.

## The rule (5-minute regular-hours bars numbered from 1; short is the mirror)

- Daily trend up: the last completed daily close is above its 10-day average AND above the close 5 sessions
  back (same definition as strategies/fib_pullback_trend).
- Intraday trend up: at least 15 of the last 20 five-minute closes above the 20-bar EMA (EMA of 5-minute
  closes, carried across days). R20 = mean range of the last 20 bars (carried across days).
- Leg high = the highest high since the last reset (a reset happens at the day's start and after each entry).
  A bar that makes a new leg high starts the count again.
- H1: the first bar after the leg high whose high exceeds the prior bar's high.
  Second leg: after H1, a bar whose high is below the prior bar's high.
  Signal bar: after the second leg starts, a good bull bar (body >= 40% of its range, close in the upper
  third) closing between 10:00 and 14:30 (bars 7-60).
- Pullback low = the lowest low since the leg high. It must be within 0.25 x R20 of the EMA, and no bar since
  the leg high may close below EMA - 0.25 x R20 (that ends the setup until a new leg high).
- Trigger (the live engine has no resting stop entry, as in the other candidates): the next bar closes above
  the signal bar's high (that bar is the H2) -> market at the following open. If it does not, the count
  stays in the second leg and a later good bull bar can be the signal bar.
- Stop: 1 cent below the pullback low; fixed. Skip if risk > 1.5 x R20 or the stop is not below the trigger
  close. Target: 2R from the trigger close, checked at bar closes (out at the next open), else 15:55.
- At most 2 trades per ETF per day; index trades the same way count as one bet (engine lesson).
- Size: risk 0.05% of the account (Nil, Dec 18), whole shares.
- Ordinary sessions only: skip scheduled FOMC days, days that opened 1.5%+ from the prior close, and days
  after an outsized day (prior range > 2.5 x the 20 days before it).

## Versions

- **daily**: the rule above (needs the daily trend to agree).
- **nodaily**: the same rule without the daily-trend condition. This is the control the senior asked for.

## Everything else

The live engine with settings v5 (risk gate, 1% day stop, 10% halt, sit-out rule, the five Dec 16 lessons,
$50,000 notional cap, fill buffer, spread, fees, stop slippage). One fresh $100,000 account a year; design
years 2016-2024 only.

## Pass rules (the daily version must meet all; nodaily is only the control)

1. Net profit after all costs over 2016-2024.
2. Made money in at least 70% of the 9 years.
3. Beat random entries in at least 95% of 200 draws (same number of trades, a random design day, a random
   entry bar 10:10-14:35, a random way, same holding time, same notional, same costs).
4. PBO across the 2 versions (daily P&L) under 0.2.
5. Deflated Sharpe at least 0.95, counting every trial in research/patterns/trials.jsonl.
6. Random-walk gate: on a random walk with jumping daily volatility it must NOT beat random 95%.
7. The daily version nets more than the nodaily control (the filter must earn its place).

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper only on Nil's
signature. A fail is final: no re-tuning; a new idea needs a new page.

## Result (Dec 18 2026, run 50230655703): FAILED, final

daily +$57 on 67 trades (36% wins, 6/9 years up, beat random 60%); the nodaily control -$379 on 181 trades
(4/9 years, 41%). The daily trend filter did beat the control (pass rule 7), but the rule itself has no edge:
deflated Sharpe 0, PBO 0.48, and SPY lost in both versions. Only about 7 trades a year with the filter.
Full report: knowledge-base/research/patterns/h2-trend-v1-2026-12-18.md. The rule stays off; no re-tuning.
fib_pullback_trend stays untested, as the senior asked (one trial of this idea, not two).
