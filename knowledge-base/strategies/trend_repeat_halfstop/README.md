# Trend-day repeat with a stop at half the distance and a 0.05% target (pre-registered Dec 22 2026)

Written and committed BEFORE any test. Nothing below changes after a result; a fail is final.

## Why

Nil, Dec 22 after the 0.05% target test failed: "we did not adjust the stoploss to 0.025 right?"
Correct: in strategies/trend_repeat_half the risk stayed 0.05% of the account ($50).

How the stop works in the code (all trend_repeat versions): the PRICE stop sits past the pullback, at least
0.6 x the 5-minute ATR from the entry bar's close. The position SIZE is the risk budget divided by that price
distance. So the percentages are of the account, and the size follows the stop. Cutting only the budget to
0.025% with the same price stop would halve the size and repeat the Dec 18 test (0.05% risk, 0.1% target)
at half size, which tells us nothing new.

So the version tested here keeps the SIZE of the 0.05% target test and puts the price stop at HALF the
distance. The target price stays where it was in that test (1x the old stop distance = 2x the new one).
In account terms: risk 0.025% ($25 on $100k), target 0.05% ($50), so 2R.

## The rule

Exactly strategies/trend_repeat_half/README.md (version half / half_one: same entries, one-index-bet check
off in memory), with these changes, all in memory:

- price stop = entry bar's close + half of (the rule's stop - that close): half the distance;
- risk budget 0.025% of the account ($25 on $100k), so the share count matches the 0.05% test;
- fixed target 2R ($50, the same price as the 0.05% test's target);
- the engine's minimum stop distance lowered from 0.6 to 0.25 x ATR (otherwise every halved stop is
  turned down as "tighter than min ATR");
- everything else the live engine does stays, including "skip if round-trip costs are over 10% of the risk
  budget", which now means over $2.50. More trades will be skipped by it; the count is reported.

| Version | Trades a day (account-wide) |
|---|---|
| tight_many | up to 30 (the code's hard cap) |
| tight_one | 1 (the day's first entry) |

## Pass rules (each version on its own; all must hold)

1. Net profit after all costs over 2016-2024 (one fresh $100,000 account a year).
2. Made money in at least 70% of the 9 years.
3. Beat random entries in at least 95% of 200 draws.
4. PBO across the 2 versions under 0.2.
5. Deflated Sharpe at least 0.95, counting every trial in research/patterns/trials.jsonl plus these 2.
6. Random-walk gate: on a random walk with jumping daily volatility it must NOT beat random 95%.

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper only on Nil's
signature. $25 risk is below the signed settings' $50 minimum, so going live would also need Nil to change
that. A fail is final.

## Also reported

The same measures as trend_repeat_half (total, years up, win rate vs break-even, trades a day, traded days
green, worst day, beat random, cost share of the target and of the $25 risk, signals turned down), plus:
- wiggle-outs: the share of stopped-out trades whose target price was still reached later the same day;
- the same measures for the old 0.05% target version (half) re-run alongside for comparison
  (half_ref; not a new trial, not judged).

Code: src/trading_agent/research/trend_test.py (`--name repeat-halfstop`, action `trend`).

## Status: FAILED (Dec 22 2026, run 50946892915; final, no re-tuning)

Results: knowledge-base/research/patterns/trend-day-repeat-halfstop-2026-12-22.md.

- tight_many: -$2,588 over 2016-2024 (2,711 trades, 2.9 a traded day, most 14), 3/9 years up, beat random
  19%. Win rate 30% against 32% needed; 38% of traded days green; worst day -$138.
- tight_one: -$1,398 (1,057 trades), 3/9 years, beat random 22%, 30% of traded days green, worst day -$67.
- PBO 0.58, deflated Sharpe 0.00.
- Wiggle-outs: 35% of stopped-out trades (641 of 1,823) still reached the target price later the same day,
  against 32% with the old stop (half_ref re-run: -$4,998, same as Dec 22).
- Costs about $1 a trade, 3% of the $25 risk. The live cost check (over 10% of risk = $2.50) turned down
  hundreds more signals than at $50, which is most of why it traded less and lost less than the old stop.
- Trial log: the trend-day tests since Dec 17 had not been written to research/patterns/trials.jsonl; all 14
  were added on Dec 22 (file now 3,513). No verdict changes (every deflated Sharpe was 0.00).
