# Trend-day repeat with a 0.05% target, and one trade a day (pre-registered Dec 22 2026)

Written and committed BEFORE any test. Nothing below changes after a result; a fail is final.

## Why

Both trend-day repeat rules failed on Dec 18 2026 (strategies/trend_repeat/README.md and
strategies/trend_repeat_free/README.md). Their 0.1% target (2R) was reached by only 15% of trades.
On Dec 22 Nil asked: "If 0.1% is being a stretch, however, 0.05% is that $50 profit but instead of 10 we make
20 trades. Will that be easier on this past data? What if we just make one trade that day?"

These are NEW versions with their own page, not a re-tune of the failed rules. Only the target and the
number of trades a day change; the entry rule is the same, so the results compare directly with Dec 18.

Written down beforehand:
- The entry rule averaged 1.7 to 2.7 trades a traded day (13 at most) on Dec 18. Nothing here loosens the
  entries, so about 20 trades a day is not expected; the test reports the real count.
- With the target at 1R a win is about the size of a loss, so the break-even win rate rises to about 50% plus
  costs, and each trade's costs are a larger share of a $50 target than of a $100 target.
- Dec 16 scalp facts (research/patterns/scalp-facts-2026-12-16.md, 0.1% target, 0.05% stop on a $100k
  position, plain 5-minute rules) lost on every rule after costs.

## The rule

Exactly strategies/trend_repeat/README.md (Always In context, pullback entry, stop past the pullback and at
least 0.6 x R, risk 0.05% of the account, stop never moves, re-entry with no limit of its own, stop
re-entering after Always In is lost, two stop-outs in a row or 15:30, flat by 15:55, both ways), with the
"one index bet per direction" check switched off in memory as in trend_repeat_free (it has no effect on
the one-trade versions). Changes per version:

| Version | Target | Trades a day (account-wide) |
|---|---|---|
| half | 1R = 0.05% of the account ($50 on $100k) | up to 30 (the code's hard cap) |
| half_one | 1R = 0.05% | 1 (the day's first entry only) |
| full_one | 2R = 0.1% ($100 on $100k) | 1 (the day's first entry only) |

Everything else stays: risk gate, 1% day stop, 10% halt, sit-out rule, the other Dec 16 lessons, $50,000
notional cap, fill buffer, spread, fees and stop slippage.

## Pass rules (each version on its own; all must hold)

1. Net profit after all costs over 2016-2024 (one fresh $100,000 account a year).
2. Made money in at least 70% of the 9 years.
3. Beat random entries in at least 95% of 200 draws (same method as trend_repeat).
4. PBO across the 3 versions under 0.2.
5. Deflated Sharpe at least 0.95, counting every trial in research/patterns/trials.jsonl plus these 3.
6. Random-walk gate: on a random walk with jumping daily volatility it must NOT beat random 95%.

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper only on Nil's
signature. A fail is final.

## Also reported

For each version: total over the 9 years, years up, win rate against the break-even rate after costs,
trades a day, share of traded days that ended green, worst day, beat-random percentage, cost share of the
target, and the $10,000 account case. Plus a plain answer: is 0.05% easier than 0.1%?

Code: src/trading_agent/research/trend_test.py (`--name repeat-half`, action `trend`).

## Addendum (Dec 22 2026, written before any run read data)

Nil, Dec 22: "Who made the 1 index limit.. not me". The Dec 16 lesson only said to count SPY, QQQ and IWM
as one bet when they fire together; the blocking rule was added afterwards. So:

- The no-limit versions above stay the main, judged versions (unchanged: half, half_one, full_one).
- One extra comparison is reported, not judged: half_limit = the half version with the live
  "one index bet per direction" check switched ON. It answers how much the limit changes the result.
  It is counted as a trial for the deflated Sharpe (4 trials in all) but is not one of the 3 versions in
  the PBO and cannot pass.
- The live rule is not changed by this test; that is Nil's call.

## Status: FAILED (Dec 22 2026, run 50941692144; final, no re-tuning)

Results: knowledge-base/research/patterns/trend-day-repeat-half-2026-12-22.md.

- half (0.05% target, many trades): -$4,998 over 2016-2024 (4,017 trades, 3.3 a traded day, most 15),
  3/9 years up, beat random 18%. Win rate 44% against 46% needed; 42% of traded days green; worst day -$271.
- half_one (0.05% target, one trade a day): -$789 (1,356 trades), 4/9 years, beat random 50%, 45% green.
- full_one (0.1% target, one trade a day): +$396 (1,356 trades), 4/9 years, beat random 65%, 38% green.
- PBO 0.43, deflated Sharpe 0.00 for all.
- 0.05% is NOT easier after costs: the target is hit more often (44% vs 38% wins) but the break-even win
  rate rises by the same amount (46% vs 37%), so the edge is the same (none), and more trades lose more.
- With the live one-index-bet limit on (half_limit, not judged): -$2,823, 2,617 trades, 2/9 years.
  The limit cut the loss because every extra trade lost money on average.
- Known deviation: the one-trade versions allowed up to 3 entries on 13% of days when several ETFs signalled
  on the same bar (the engine checks the daily count before same-bar entries are counted). 1.1 a traded day.
- Same shape as every trend-day rule: +$24,724 on strong trend ETF-days, -$29,722 on others (half).
