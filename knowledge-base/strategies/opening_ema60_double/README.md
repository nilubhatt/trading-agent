# Opening reversal at the 60-minute EMA, second entry (double top / double bottom), SPY, QQQ, IWM (pre-registered Dec 21 2026)

Written and committed BEFORE any test. Nothing below changes after a result; a fail is final.

Code: src/trading_agent/strategies/ema60_double.py (strategies `ema60_double` and the control
`ema60_double_close`, both OFF, no tunable settings). History test: src/trading_agent/research/ema60_double_test.py
(report files `ema60-double-*`, trial keys `E60_rule|SPY+QQQ+IWM` and `E60_close|SPY+QQQ+IWM`).

## Why

Rank 1 on the senior expert's third ranked list (Dec 21 2026), status "test now". Several newer Brooks
lessons (48a, 48b, 48c and the opening-scalping video) name the 60-minute EMA as the level where strong
opening moves stall and reverse, often after a small overshoot, and call the double top there the
second-entry sell; his Q&A (QA8b) and the consecutive-sell-climax lesson use the same level for buys; Nison
(candlesticks, ch. 13) treats a moving average as resistance once broken. Our own open measurements
(research/patterns/brooks-open-facts-2026-12-14.md): the day's high or low is in by 10:05 on 69% of days
versus 37% on a random walk, so an early reversal at a higher-timeframe level is a plausible place for the
day's extreme. Index ETFs only, where the spread is under 1 bp.

Closest earlier tests, and why this is a new idea, not a re-tune:
- The course `candle_at_level` and `false_break_fade` strategies (reversal candles and failed breaks at
  prior-day, opening-range and VWAP levels) showed no edge in any group (strategies/course-results.md).
- Q14f (second failed break of yesterday's high/low) lost on XLE/XLK.
- The early-extreme reversal after 11:00 failed because probes of the day's extreme usually kept going
  (only about a third won; strategies/early_extreme_reversal/README.md).
- What is different here: the level is the 60-minute EMA, which no test has used; the window is the first
  two hours, where our facts show extremes are set early, not after 11:00; it needs a double-top /
  double-bottom second entry at that level, not a first reversal; index ETFs only.

Pre-check recorded before the run (the senior asked for it): the full test log's Q21 (B21 opening climax
reversal, which used the 5-minute EMA and prior-day/week/month levels) on the index ETFs was negative but
not significant. Q21s_5: IWM -9.4 bps (t -1.56), QQQ -3.5 (t -0.63), SPY +0.9 (t 0.16). Q21f_5: IWM -0.3,
QQQ -5.0 (t -1.87), SPY -2.8 (t -1.18). Not clearly negative, and the 60-minute level is a distinct,
untested condition, so this runs as written with that recorded.

## The rule (SPY, QQQ, IWM; 5-minute regular-hours bars; long is the mirror of short)

Definitions
- Bar n is the n-th 5-minute bar of the day (bar 1 = 09:30-09:35; bar 24 closes 11:30; bar 25 closes 11:35).
- R20 = mean high-low range of the last 20 five-minute bars, carried across days (includes the bar being judged).
- EMA60 = 20-period EMA of 60-minute closes. The strategy builds the 60-minute bars itself from its own
  5-minute bars, in blocks 09:30-10:30, 10:30-11:30, ..., 14:30-15:30, 15:30-16:00, carried across days.
  A block's close is the close of its last 5-minute bar (on a half day or with a missing bar, the last bar
  seen in the block). A 5-minute bar is judged against the EMA60 from the last block completed BEFORE that
  bar opened (no look-ahead). No trading until 20 hourly closes exist (always true after the 21 days of
  history every candidate needs).
- Good bear signal bar = close below open, body >= 40% of its range, close in the lower third (bull: mirror).

Short side
1. Open far below the level: today's first open <= EMA60 - 0.5 x R20 (R20 of the 20 bars before the open).
   Long side instead when the open >= EMA60 + 0.5 x R20. Neither: no setup today.
2. First high H1: the highest high since the open (or since a reset). It is fixed when a LATER bar's low is
   at least 0.5 x R20 below it. At that moment H1 must be inside the band
   [EMA60 - 0.25 x R20, EMA60 + 0.5 x R20] (overshoot up to 0.5 x R20 allowed):
   - inside: H1 is fixed;
   - below the band (the rally did not reach the level): drop it and look for a new H1 from the next bar;
   - above the band (the opening move went through the level): no setup today.
3. Second high H2: after the bar that confirmed the pullback, a high within 0.25 x R20 of H1
   (H2 >= H1 - 0.25 x R20). A later, higher high still within 0.25 x R20 of H1 becomes the new H2. A high
   more than 0.25 x R20 above H1 ends this double top: that bar becomes a new H1 candidate (back to step 2).
4. Signal bar: the FIRST good bear bar among the H2 bar and the 3 bars after it whose high >=
   max(H1, H2) - 0.25 x R20. It counts only if H2 <= EMA60 + 0.5 x R20. If that first signal bar does not
   trigger, this H2's window is spent; only a new, higher H2 opens a new window.
   H1, H2 and the signal bar must all be in bars 1-24.
5. Entry: the senior's "sell stop 1 cent below the signal bar's low, valid for the next bar only" becomes
   (the live engine has only market entries at the next bar's open): the very next bar closes below the
   signal bar's low -> the Signal is sent at that bar's close -> sell short at the following open. Latest
   trigger bar 25 (closes 11:35), so the latest entry is the 11:35 open.
6. Stop: 1 cent above the highest high since H1 (H1 bar through the trigger bar). Fixed: no breakeven,
   trail, giveback or profit lock. Skip if risk (stop - trigger close) > 1.5 x R20 or the stop is not above
   the trigger close; a skipped setup spends that window like a failed trigger.
7. Target (rule version): 2R from the trigger close. The senior's "limit, counted only if traded through
   by 1 cent" becomes: a bar CLOSES at least 1 cent beyond the target -> out at the next open. Otherwise
   out at 15:55 (the engine's flat-by-close).
8. One trade per ETF per day. Same-direction SPY/QQQ/IWM signals count as one bet (engine lesson, automatic).
9. Size: risk 0.05% of the account ($50 on $100,000), whole shares, with the engine's fill buffer; the
   engine refuses entries already past their own stop.
10. Ordinary days only, decided at the open from data known then: skip scheduled FOMC days, days the ETF
    opened 1.5% or more from its prior close, and days after an outsized day (prior range > 2.5 x the
    average range of the 20 days before it). The senior also named CPI and jobs days and (for QQQ)
    megacap report days: these are NOT tagged in our history, so they are not filtered (the engine's
    release blackout, no entries 30 minutes before to 10 after a release, still applies). Excluded days are
    simply not traded; the history test does not run them separately, so no separate big-news-day report.

How ambiguous points were settled (before any test)
- Which EMA60 and R20 a check uses: the values in force at the bar where the check is made (EMA60 from the
  last block completed before that bar opened; R20 including that bar). The open test uses the R20 before the open.
- "Within 3 bars after the H2 bar" includes the H2 bar itself (the bar that makes the second top is the
  usual Brooks signal bar) plus the next 3 bars.
- "The first good bear signal bar" is taken literally: one shot per H2 window.
- An H1 candidate that overshoots the band ends the day; one that falls short of the band is replaced.
- Target distance is measured from the trigger close (the price known when the Signal is sent), as in
  h2_trend_pullback; the fill is at the next open.

## Versions (2, same entries; only the exit differs)

| Version | Strategy | Exit |
|---|---|---|
| rule | `ema60_double` | 2R target (bar close through it by 1 cent, out at the next open), stop, or 15:55 |
| close | `ema60_double_close` | CONTROL: no target, hold to 15:55 unless stopped |

Only the rule version can pass. The control is reported and feeds PBO.

## Everything else

The live engine with settings v5 (risk gate, 1% day stop, 10% halt, sit-out rule, the five Dec 16 lessons,
$50,000 notional cap, fill buffer, spread, fees, stop slippage). EXITS = the fixed-stop profile. One fresh
$100,000 account a year; design years 2016-2024 only; 2025-2026 stays locked.

## Pass rules (the rule version must meet all)

1. Net profit after spread, fees and stop slippage over 2016-2024.
2. Made money in at least 70% of the 9 years (7 of 9).
3. Beat random entries in at least 95% of 200 draws: same number of trades, a random design day, a random
   entry bar 09:40-11:35 (slots 2-25), a random way, same holding time, same notional, same costs.
4. PBO across the 2 versions (daily P&L) under 0.2.
5. Deflated Sharpe at least 0.95, counting every trial in research/patterns/trials.jsonl plus these 2.
6. Random-walk gate: on the random walk with jumping daily volatility it must NOT beat random 95%.
7. At least 300 trades across SPY, QQQ and IWM (too thin to judge otherwise).
8. Stop-hit share (from the senior's falsified_if): the share of the rule version's trades that exit at
   the stop on real data must be LOWER than the share the same rule gets on the random-walk run (same
   geometry). No random-walk trades means it cannot be shown, which counts as a fail.

Also reported, not a pass rule: **desk_bar** = rule version net > 0 AND beat random in at least 95% of
draws (the combined desk's joining test).

Also reported (facts): trades, win rate, average win and loss, cost as a share of risk, exits by reason,
stop-hit share on real data and on the walk, results by year, by ETF and by side.

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper only on Nil's
signature. A fail is final: no re-tuning; a new idea needs a new page.

## Result (Dec 22 2026, run 50939014486): FAILED, final

Only 13 trades in nine years (needs 300): rule -$169 (23% wins, 2/9 years up, beat random 22%), control -$24. A morning double test of the 60-minute EMA after opening on its far side almost never lines up. Full report: knowledge-base/research/patterns/ema60-double-v1-2026-12-22.md. The rule stays off; no re-tuning.
