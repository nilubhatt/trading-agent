# Late test of the open on trading-range days: second-entry fade from the day's extreme toward the open, after 14:00 (SPY, QQQ, IWM; pre-registered Dec 21 2026)

Written and committed BEFORE any test. Nothing below changes after a result; a fail is final.

## Why

Candidate 7 on the senior expert's Dec 21 ranked list (built from the whole knowledge base, Brooks folded in).
Brooks treats the day's open as a magnet, but only in a narrow context (course lessons 47d, 48c, 48h, B01,
B03, the TradersExpo "trading the open" talk and the site articles): range days inside a trading-range daily
chart, the open already in the middle third of the day, the last two hours of the session, and only second
signals without doji signal bars. None of our earlier fade-to-the-open tests isolated that late, two-sided
subset. It ranks low because our own measurements argue against the open as a general magnet:

- Q31, the B31 middle-third fade to the open on trading-range daily days in bars 27-52
  (research/patterns/brooks-round2-rules.md; results in research/patterns/scan-Q-2026-12-14.md): nothing
  passed. **Pre-check the senior asked for, on the index ETFs:** Q31s_5 (fade, hold to 15:55) was negative but
  mostly not significant, mean gross bps per trade IWM -3.6 (t -1.02), QQQ -6.1 (t -1.74), SPY -1.7 (t -0.53);
  Q31f_5 (target the open) and Q31r_5 (2R target) were near zero (t between -0.8 and +0.2). Per the senior,
  this therefore runs as **ONE trial only**: only the rule version can pass, and **if it fails, the
  open-as-a-magnet idea is closed** (no further fade-to-the-open variants).
- O3f (fade a strong first 30 minutes back to the open) lost everywhere (research/patterns/scan-brooks-open-2026-12-14.md).
- Our open facts (research/patterns/brooks-open-facts-2026-12-14.md): a strong first 30 minutes trades back to
  the open on 54% of days vs 66% on a random walk, and the day closes on the other side of the open 26% vs 34%.
- The early-extreme reversal (fade the day's extreme after 11:00, target the midpoint) failed because the
  probe kept going: 117-129 of 191 trades hit the stop (strategies/early_extreme_reversal/README.md,
  research/patterns/early-extreme-v1-2026-12-18.md).

What is different here: only after 14:00, when little time is left for a probe to keep running; the open must
already sit in the middle third of the day at 14:00 (a two-sided day), not just a trading-range daily chart;
and only the second entry is traded.

## The rule (5-minute regular-hours bars numbered from 1; bar 1 = 09:30-09:35, bar 54 closes 14:00, bar 72 closes 15:30; long is the mirror)

- R20 = mean high-low range of the last 20 bars, carried across days. "Good bear bar" = close below open, body
  at least 40% of its range, close in the lower third of its range (good bull bar is the mirror).
- **Daily trading-range context**, from the strategy's own list of completed days (open, high, low, close):
  at least 5 of the last 10 daily bodies are at most 40% of their daily range (a zero-range day counts as
  small), OR at least 6 direction changes among the last 10 daily close-to-close moves.
- **At the close of bar 54 (14:00)**: the 09:30 open (bar 1's open) lies in the middle third of the day's
  range so far (day low + range/3 <= open <= day high - range/3). Otherwise no trade today.
- **S1 (short)**, bars 55-72: the first good bear bar whose high is at least the day's high - 0.5 x R20 and
  whose close is at least 1.0 x R20 above the open. S1 is NOT traded.
- **S2**: a later good bear bar within 10 bars after S1 (and no later than bar 72) whose high is at least the
  day's high - 0.25 x R20 and at most (the day's high at S1's close) + 0.5 x R20.
- **Trigger** (the live engine has no resting stop entry, as in the other candidates): "sell stop 1 cent below
  S2's low, valid next bar only" becomes: the very next bar closes below S2's low -> the signal is emitted at
  that bar's close -> sell short at the open of the bar after it (market order). Risk and skip conditions are
  checked against that trigger bar's close.
- **Stop**: 1 cent above the highest high since S1 (S1 through the trigger bar). It never moves.
- **Skip** if risk (stop - trigger close) is more than 1.5 x R20, if the stop is not above the trigger close,
  or if the open is less than 1 x risk below the trigger close.
- **Target**: the 09:30 open price, counted only if traded through: a bar closing at or below the open (above,
  for longs) -> out at the next bar's open. Otherwise out at 15:55 (the engine's flat-by-close).
- Long is the mirror near the day's low: S1 = first good bull bar with its low at most day low + 0.5 x R20 and
  close at least 1.0 x R20 below the open; S2 low at most day low + 0.25 x R20 and at least (day low at S1)
  - 0.5 x R20; trigger = next bar closes above S2's high; stop 1 cent below the lowest low since S1.
- One trade per ETF per day; index trades the same way count as one bet (engine lesson, automatic).
- Size: risk 0.05% of the account ($50 on $100,000), whole shares; stop fixed (no breakeven, trail, giveback
  or lock).
- Ordinary sessions only, decided at the open from data known then: skip scheduled FOMC days, days that opened
  1.5% or more from the prior close, and days after an outsized day (prior day's range more than 2.5 x the
  average of the 20 days before it). The strategy needs 21 completed sessions of its own history. CPI and jobs
  days and megacap earnings are NOT tagged in our history, so they are not filtered (the engine's release
  blackout, no entries 30 minutes before to 10 after CPI, jobs and FOMC, still applies).

### How ambiguous points were settled (before any test)

- "6 direction changes among the last 10 daily closes": the last 10 close-to-close moves (11 closes) give 9
  neighbouring pairs of moves; a change is a pair with opposite signs (a flat move is not a change). Need >= 6.
- "The day's high" for S1 and S2 is the high so far including the bar being checked; "the day high at S1" is
  that value at S1's close.
- S1 is the first qualifying bar of the day, one per side. If the bar after an S2 does not close beyond it,
  a later qualifying bar inside the 10 bars after S1 can be S2 (an untriggered stop order is not an entry).
  Once a trigger fires, whether the trade is taken or skipped, that side is done for the day; if no S2
  triggers within the 10 bars, that side is done too. Both sides are watched; the first trigger taken is the
  day's one trade.
- S2 has no "1 x R20 from the open" condition of its own (the rule puts that on S1); the 1R-to-the-open skip
  covers it.
- Timing: the engine's no-new-entries time is 15:30 (a trigger bar must close before 15:30, so the latest
  entry is the 15:25 open). Signal bars 71-72 can therefore never be traded in the live engine; the rule's
  window is kept as written and the engine cut applies, as live.

## Versions (one trial; only the rule version can pass)

| Version | Strategy | Exit |
|---|---|---|
| rule | open_fade_late | target the 09:30 open (bar closes, out at the next open), else 15:55 |
| close (control) | open_fade_late_close | the SAME entries held to 15:55 with no target |

The control feeds PBO and is reported; it can never pass. Trial keys: OFL_rule|SPY+QQQ+IWM and
OFL_close|SPY+QQQ+IWM. Code: src/trading_agent/strategies/open_fade_late.py, test harness
src/trading_agent/research/open_fade_late_test.py (report files open-fade-late-*).

## Everything else

The live engine with settings v5: risk gate, 1% day stop, 10% halt, sit-out rule, the five Dec 16 lessons,
$50,000 notional cap, fill buffer, spread, fees and stop slippage. One fresh $100,000 account a year, design
years 2016-2024 only; 2025-2026 stays locked.

## Pass rules (the rule version must meet all)

1. Net profit after all costs over 2016-2024, and mean net bps per trade above 0 (senior: "net bps per trade
   <= 0 after costs" falsifies).
2. Made money in at least 70% of the 9 years (7 of 9).
3. Beat random entries in at least 95% of 200 draws (same number of trades, a random index ETF design day, a
   random entry bar 14:05-15:35 (slots 55-73), a random way, same holding time, same notional, same costs).
4. **Beat random direction at the same bars and geometry in at least 95% of 200 draws** (senior's
   falsifier). Each draw keeps every trade's entry bar and price, stop distance and target distance, and
   flips a coin for the way: heads = the trade exactly as the engine took it, tails = its mirror (stop the
   same distance on the other side, checked on bar highs/lows, out at the stop or at a bar opening through
   it; the target, for the rule version, the same distance the other way, checked at bar closes and out at
   the next open; else out at the 15:55 bar's open), same shares, same costs. The mirror gets no stop
   slippage, which if anything makes the test harder for the rule.
5. PBO across the 2 versions (daily P&L) under 0.2.
6. Deflated Sharpe at least 0.95, counting every trial in research/patterns/trials.jsonl plus these 2.
7. Random-walk gate: on a random walk with jumping daily volatility it must NOT beat random 95%.
8. At least 300 trades across the three ETFs.

Also reported, not a pass rule: **desk_bar** = rule version net > 0 AND beat random entries >= 95% (the
combined desk's joining test). Facts: trades, win rate, average win and loss, share of stops hit, cost as a
share of risk, results by year, by ETF and by way.

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper only on Nil's
signature. A fail is final: no re-tuning, and the open-as-a-magnet idea is closed.

## Result (Dec 22 2026, run 50955238253): FAILED, final

Only 4 trades in nine years (needs 300): rule +$21 (2/9 years up, beat random 58%), control -$67. As pre-registered, the open-as-a-magnet idea is closed. Full report: knowledge-base/research/patterns/open-fade-late-v1-2026-12-22.md. The rule stays off; no re-tuning.
