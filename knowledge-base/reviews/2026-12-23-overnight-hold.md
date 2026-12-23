# Three independent reviews: overnight hold (Dec 23 2026)

Nil's Dec 14 rule: a picked strategy gets 3 independent reviewers before paper. Three separate reviewers, each given
the code, data and reports but not the author's conclusions, read-only. Condensed findings, in their words' substance.

## Reviewer 1: research code
- Look-ahead: none. Checked by scrambling all bars after a cut-off day and the cut-off day's 15:55 bar's high, low and
  close: no trend decision up to the cut-off changed. The 100-day average is 99 past closes plus the 15:55 price; the
  "20 sessions earlier" average uses only past closes (off by one session, harmless).
- Fills, costs, sizing, weekend nights: correct; daily marks add to each trade's net within half a cent.
- Moderate: prices are dividend-adjusted, so about $100 a year of the ~$1,270 is dividends; Alpaca paper may not credit
  dividends, so paper would run a little low against history.
- Moderate: a market-on-close order must be in by 3:50 PM, before the tested 15:55 price is known; use a market order at
  15:55 or decide on the 15:50 price.
- Minor: half days and gappy days are dropped from the rows, so a trade the day before a half day holds through it
  (about 3 nights per fund per year differ from the rule). Possible adjustment seam at the 2025/2026 file boundary
  (about -$15 a fund once). Lead name differs cosmetically between plan and code.

## Reviewer 2: statistics
- Nothing serious; Sharpe, worst drop, 10% check and days over 1% are right; the locked-years verdict follows the plan.
- Moderate: the fresh trial count shouldn't apply to the overnight hold: it uses the same 100-day up-trend rule as the
  trend-hold and swing tests that failed (knowledge-base/rules/trial-count.md, rule 3). Under the old count its deflated
  Sharpe is 0.66 (fails), not 1.00. CR1, CR2 and never-sell likewise. Nothing claimed a pass from it.
- Moderate: the random-entry test fairly shows the profit isn't timing within a year, but it can't see what the trend
  check mainly does, sitting out falling stretches (every-night: worst drop -$15.6k vs -$4.3k, 10% stop hit Mar 16 2020).
  That risk benefit rests on a few episodes (2020, 2022).
- Minor: the locked-years bar is loose (Sharpe error about +/-0.7 over 494 sessions) and the result is mostly 2025's
  rise; PBO over four series where ALL is the sum of the other three is not evidence; CH|CR2 "passed: true" in the trials
  log means "helps", not a strategy pass; $/year divides by 9 though trading starts mid-2016.

## Reviewer 3: the paper plan against the live code
- Serious: the plan's 1% premise is wrong. start_day already takes Alpaca's equity at the prior close (runner.py
  _start_session gets acct.last_equity), so a night's loss already counts in the 1% day stop; no guardrail edit is needed
  for that. Missed side effects: a halt on the first tick runs flatten_all, which only covers the engine's open trades
  (empty each morning), so it would not sell the overnight shares; and a bad night shrinks the day's room, which can
  block the QQQ pair all day.
- Serious: the 15:55 buy would not happen as tested: no_new_entries_after (15:30), the risk gate's close-time check, one
  position per symbol (the pair or climax_range_fade holding a fund at 15:55), the 3-position cap counting positions
  still closing, and the quiet-market, news and rulebook filters (not in the test) all block or skip it. "Its sale goes
  first" exists nowhere in the code. Needs a dedicated 15:55 step after the exits, a written list of what it bypasses,
  and a count of skipped nights.
- Moderate: no code runs before the open (tick returns while closed), so a pre-open step is needed for the auction
  order; no ledger of each night's fills against the test's prices; the stop-the-trial fill trigger (0.05% a trade) is
  as large as the whole edge (~$2.6 a trade, 0.05% of $5,000): use 0.01-0.015%, judge the trial on fills and operations
  rather than profit (one trade swings $40-50 against a $2.6 average), add a review at $500; the entry's day-order stop
  doesn't protect overnight.
- Minor: half days (test held through them; live would sell at the half day's open); live daily bars are unadjusted
  and only 45 days are loaded but the trend needs about 125 adjusted closes; end_of_day's safety flatten and alert need
  exemptions; partial fills at the 15:58 cancel; buying at the 4:00 close tested better and is worth a look.

## What changes in the plan (author's response)
See the "Corrections after the three reviews" section of knowledge-base/plans/overnight-hold-paper-plan.md.
