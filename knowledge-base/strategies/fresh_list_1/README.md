# New ideas, list 1 under the fresh count (written down Dec 23 2026, before any run)

Nil, Dec 23 2026: "Yes, start fresh" (test count for new ideas; rule: knowledge-base/rules/trial-count.md), and the
build-and-test loop he asked for on Dec 14. Short on purpose: every test raises the bar again. Each idea has a reason
to make money and earns at different times than the QQQ pair (QQQ, 10:00-15:55, breakouts and Brooks hourly).
History only: live stays flat by the close unless Nil changes that; nothing is switched on or deployed.

## Common to all

- Design years 2016-2024, 5-minute bars, split and dividend adjusted. 2025-2026 stay locked; used once per idea, only
  for one that passes, only on Nil's yes.
- Decisions use completed sessions plus the price at the decision bar; fills at that bar's open plus half the spread;
  fees on sells; short borrow 0.3% a year.
- Sizes keep the account unlevered overnight: ON $15,000 per fund, TOM $15,000 per fund (together at most $90,000
  held overnight), IM $25,000 per fund (intraday only). No stops (holds of 25 minutes to 3 sessions).

## The ideas (one version each, plus the three together)

1. **IM, intraday momentum (SPY, IWM).** If the return from the prior session's close to 10:00 (close of the 9:55
   bar) is positive, buy at the 15:30 open; if negative, sell short; out at the 15:55 open. Every session.
   - Why: published (Gao, Han, Li and Zhou 2018, "Market intraday momentum", Journal of Financial Economics): the
     first half hour's move predicts the last half hour, through late-day hedging and informed trading. The Brooks
     notes in our knowledge base say the same of days that trend from the open.
   - Seen in 2016-2024: our diagnosis looked at the last half hour as a whole (it fell on most funds); this
     conditional rule has never been run by us. QQQ left out to stay apart from the pair.
   - Random entries: same number per fund per year, a random session, a random way, the same window.
2. **ON, overnight hold in an up-trend (SPY, QQQ, IWM).** On each session the fund is in an up-trend (15:55 price
   above its 100-day average, the average higher than twenty sessions earlier), buy at the 15:55 open and sell at the
   next session's first open.
   - Why: most of these funds' rise came overnight (our diagnosis), as published studies of the overnight return
     have found (for example Cliff, Cooper and Gulen 2008); the trend check steps aside in falling stretches.
   - Seen in 2016-2024: both the overnight split and the trend rule were looked at in these years, so they are not
     unseen for this idea; the locked years would be its only clean test.
   - Random entries: same number of nights per fund per year, random nights (no trend check), long.
3. **TOM, turn of the month (SPY, QQQ, IWM).** Buy at the 15:55 open of the last session of each month; sell at the
   15:55 open of the third session of the new month.
   - Why: published since Ariel (1987) and Lakonishok and Smidt (1988), and still found by McConnell and Xu (2008):
     month-end and month-start money flows (pay, pension and fund contributions) lift stocks around the turn.
   - Seen in 2016-2024: never run by us; it includes overnight moves, which we saw are strong.
   - Random entries: same number per fund per year, random three-session windows, long.
4. **ALL, the three together** (sleeves added up), to see whether they are steadier together.

## Counted trials

4 new (IM, ON, TOM, ALL) under the fresh count. The old count (3,552) is quoted beside every result, with the deflated
Sharpe each would have under it.

## Pass rules (each of the four), unchanged

1. Net profit after costs, 2016-2024.
2. Up in at least 7 of the 9 years.
3. Beat random entries (as above) in at least 95% of 200 draws.
4. Deflated Sharpe at least 0.95 on daily P&L, with the fresh count.
5. PBO under 0.2 across the four.
6. Random-walk gate: ALL on the random walk must not beat random entries in 95% of draws.
7. At least 300 trades.

Reported as well: dollars a year, years up, green days, worst drop, yearly Sharpe, long and short apart for IM,
and the four's daily P&L correlation with the QQQ pair. A passer goes to Nil for the one locked-years run.

## Result (Dec 23 2026, run 51233812368): nothing passed; final for these rules

Fresh count 4 (old count on record 3,552). PBO 0.03, random-walk gate ok.
- IM lost $11,560 (-$1,284 a year, 2 of 9 years up; longs -$11,080, shorts -$480). Failed nearly every check.
- ON made $35,316 ($3,924 a year), 8 of 9 years up, 57% green days, worst drop -$4,332, yearly Sharpe 1.34, deflated
  Sharpe 1.00 under the fresh count (0.66 under the old), correlation with the QQQ pair 0.00. It FAILED only
  beat-random (24%): random nights without the trend check earned as much, so the profit is the overnight rise
  itself, not the trend timing. Our random check is built to reject that kind of profit (owning the market).
- TOM made $10,471 ($1,163 a year) but only 5 of 9 years up, beat random 62%, deflated Sharpe 0.49.
- All three together: $3,803 a year, 7 of 9 years up, worst drop -$8,611, beat random 24%, deflated Sharpe 0.86.
Report: knowledge-base/research/patterns/fresh-list1-2026-12-23.md.

## Correction (Dec 23 2026, after the three reviews)

Under knowledge-base/rules/trial-count.md rule 3, the overnight hold reuses the up-trend rule of tests that failed
(trend_hold, swing_trend), so its deflated Sharpe belongs on the old count: 0.66, a fail, not 1.00. The "Deflated
Sharpe (fresh)" figures for it, CR1, CR2 and never-sell are not support. "CH|CR2 passed: true" in trials-new.jsonl
means "helped on bad nights", not a strategy pass.
