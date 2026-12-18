# Gap day: failed counter-move into the 20-bar EMA, trade with the gap (SPY, QQQ, IWM; pre-registered Dec 18 2026)

Written and committed BEFORE any test. Nothing below changes after a result; a fail is final.

## Why

Candidate 3 on the senior expert's first ranked list (knowledge-base/sme/ranked.md, Dec 18): on a gap day
the first counter-move into the moving average tends to fail and the day goes on the gap's way (Brooks's
daily reports and opening lessons, Nison's window rule). Context: index ETFs, the first hour, gap days only.

The senior asked to check Q30 (opening flag at the EMA on gap days) first and drop this candidate if its
index results were clearly negative. They were mixed, not clearly negative: QQQ was positive (about +17 bps
a trade before costs, about 40 trades, not significant), SPY and IWM negative. So it runs as written.

Closest earlier tests and why this is different: Q30 entered in bars 6-30 on gaps beyond yesterday's high
or low; the XLE big-gap fade and continuation failed the luck checks; gap-and-go on QQQ could be luck; fading
a strong first 30 minutes lost. Here: a with-gap entry only after a counter-move that stalls at the EMA in
the first hour, gap measured in daily ATR units, index ETFs only.

## The rule (5-minute regular-hours bars, numbered from 1 = 09:30-09:35; gap up is the mirror)

- EMA = 20-bar exponential average of 5-minute closes, carried across days (alpha 2/21).
  ATR = 14-day average daily true range. R20 = mean range of the last 20 bars.
- Gap down: the day's open <= prior close - 0.3 x ATR, and the open is below the EMA as of the prior close.
- The setup dies for the day once any bar closes above the EMA.
- Signal bar: the first bar in 2-12 that is a good bear bar (body >= 40% of its range, close in the lower
  third) with its high within 0.25 x R20 of the EMA (EMA - 0.25 x R20 <= high <= EMA + 0.25 x R20).
- Trigger (the live engine has no resting stop entry, as in strategies/early_extreme_reversal): the next bar
  closes below the signal bar's low -> market at the following open. Otherwise no trade that day.
- Stop: 1 cent above the highest high from the day's low before the signal bar through the trigger bar;
  fixed. Target: the day's low at the signal bar's close. Skip if risk > 1.5 x R20, if the target is less
  than 1R from the trigger close, or if the stop is not beyond the trigger close.
- One trade per ETF per day; index trades the same way count as one bet (engine lesson).
- Size: risk 0.05% of the account (Nil, Dec 18), whole shares.
- Skip days: open 1.5% or more from the prior close (big-news sessions), scheduled FOMC days, days after an
  outsized day (prior range > 2.5 x the 20 days before it). CPI and jobs days are not tagged in our history
  (that download never landed), so they are not filtered; the engine's release blackout is 08:30, before the
  open.

## Versions

- **target**: exit at the target (checked at bar closes, out at the next open) or at 15:55.
- **close**: hold to 15:55.

## Everything else

The live engine with settings v5 (risk gate, 1% day stop, 10% halt, sit-out rule, the five Dec 16 lessons,
$50,000 notional cap, fill buffer, spread, fees, stop slippage). One fresh $100,000 account a year; design
years 2016-2024 only.

## Pass rules (each version on its own; all must hold)

1. Net profit after all costs over 2016-2024.
2. Made money in at least 70% of the 9 years.
3. Beat random entries in at least 95% of 200 draws (same number of trades, a random design day, a random
   entry bar 09:40-10:35, a random way, same holding time, same notional, same costs).
4. PBO across the 2 versions (daily P&L) under 0.2.
5. Deflated Sharpe at least 0.95, counting every trial in research/patterns/trials.jsonl.
6. Random-walk gate: on a random walk with jumping daily volatility it must NOT beat random 95%.
7. At least 300 trades across the three ETFs (the senior's minimum to judge it at all).

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper only on Nil's
signature. A fail is final: no re-tuning; a new idea needs a new page.

## Result (Dec 18 2026, run 50229277700): FAILED, final

Only 21 trades in nine years across SPY, QQQ and IWM, far below the 300 the senior set as the minimum to
judge it: a gap of 0.3 ATR that stalls at the EMA with a good signal bar inside the first hour, without any
close beyond the EMA, almost never happens on ordinary days. target -$50, close +$211; 3-4/9 years up;
PBO 0.61. Full report: knowledge-base/research/patterns/gap-ema-v1-2026-12-18.md. The rule stays off; no
re-tuning.
