# Trend-day repeat with the stop at half the distance and a 0.05% target: history test (2026-12-22)

SPY, QQQ, IWM, design years 2016-2024 (2025-2026 locked, not read). Live engine with settings v5 except, in memory: price stop at half the rule's distance, risk 0.025% of the account ($25) so the size matches the 0.05% test, fixed target 2R (0.05%, $50, the same target price), minimum stop 0.25 ATR, one-index-bet lesson off. tight_many: up to 30 trades a day; tight_one: the day's first trade only. The cost check (skip if costs > 10% of the risk) now means over $2.50. Rule and pass rules written first: knowledge-base/strategies/trend_repeat_halfstop/README.md.

## Verdict

FAILED: no version passed every check. The rule stays off; no re-tuning.

PBO across the 2 versions: 0.58 (needs under 0.2). Trials counted for deflated Sharpe: 3501.

| Version | Net | Trades | Win rate | Avg trade | Years up | Beat random | Deflated Sharpe | Random-walk gate | Pass |
|---|---|---|---|---|---|---|---|---|---|
| tight_many | -$2,588 | 2711 | 30% | -$1 | 3/9 | 19% | 0.00 | ok | no |
| tight_one | -$1,398 | 1057 | 30% | -$1 | 3/9 | 22% | 0.00 | ok | no |

## Net by year

| Year | tight_many | tight_one |
|---|---|---|
| 2016 | -$550 | -$390 |
| 2017 | $179 | -$130 |
| 2018 | $670 | -$518 |
| 2019 | -$1,201 | -$311 |
| 2020 | -$232 | $42 |
| 2021 | -$1,129 | -$227 |
| 2022 | $329 | -$174 |
| 2023 | -$626 | $110 |
| 2024 | -$28 | $200 |

## What Nil asked about ($100,000 account)

Win rate needed = the break-even win rate for the actual average win and loss after costs (33% if a win were exactly twice a loss).

| Version | Days traded | Trades a traded day | Most in a day | Win rate | Win rate needed | Avg win | Avg loss | Cost a trade | Cost share of target | Trades on winning / losing days | Traded days green | Days +1% | Days at the 1% stop (not strong) | Best / worst day |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tight_many | 938 of 2264 | 2.9 | 14 | 30% | 32% | $46 | -$21 | $1 | 2% | 3.5 / 2.5 | 38% | 0 | 0 (0) | $448 / -$138 |
| tight_one | 938 of 2264 | 1.1 | 3 | 30% | 32% | $44 | -$21 | $1 | 2% | 1.2 / 1.1 | 30% | 0 | 0 (0) | $169 / -$67 |

Signals the engine turned down: tight_many: round-trip costs $2.61 are over 10% of the $25 risk budget 36, round-trip costs $3.40 are over 10% of the $25 risk budget 35, round-trip costs $2.78 are over 10% of the $25 risk budget 35, round-trip costs $2.84 are over 10% of the $25 risk budget 34, round-trip costs $2.91 are over 10% of the $25 risk budget 34, round-trip costs $2.70 are over 10% of the $25 risk budget 34; tight_one: round-trip costs $3.50 are over 10% of the $25 risk budget 23, round-trip costs $2.84 are over 10% of the $25 risk budget 22, round-trip costs $2.91 are over 10% of the $25 risk budget 22, round-trip costs $3.98 are over 10% of the $25 risk budget 21, round-trip costs $3.40 are over 10% of the $25 risk budget 21, round-trip costs $3.71 are over 10% of the $25 risk budget 20.

## Tight stop: wiggle-outs, cost share of the risk, and the old 0.05% test re-run

Wiggle-outs = stopped-out trades whose target price was still reached later the same day.

| Version | Net | Trades | Years up | Beat random | Stopped out | Target reached later | Cost share of the risk |
|---|---|---|---|---|---|---|---|
| tight_many | -$2,588 | 2711 | 3/9 | 19% | 1823 | 641 (35%) | 3% |
| tight_one | -$1,398 | 1057 | 3/9 | 22% | 705 | 247 (35%) | 3% |
| half_ref (old stop, $50 risk) | -$4,998 | 4017 | 3/9 | 18% | 1947 | 619 (32%) | 3% |

Old 0.05% test, re-run:

| Version | Days traded | Trades a traded day | Most in a day | Win rate | Win rate needed | Avg win | Avg loss | Cost a trade | Cost share of target | Trades on winning / losing days | Traded days green | Days +1% | Days at the 1% stop (not strong) | Best / worst day |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| half_ref | 1201 of 2264 | 3.3 | 15 | 44% | 46% | $50 | -$42 | $1 | 3% | 4.0 / 2.9 | 42% | 0 | 0 (0) | $698 / -$271 |

## The $10,000 account (same % risk and targets as above, notional capped at $10,000)

| Version | Net | Trades | Years up | Beat random |
|---|---|---|---|---|
| tight_many | -$282 | 2831 | 4/9 | 12% |
| tight_one | -$209 | 1108 | 2/9 | 6% |

| Version | Days traded | Trades a traded day | Most in a day | Win rate | Win rate needed | Avg win | Avg loss | Cost a trade | Cost share of target | Trades on winning / losing days | Traded days green | Days +1% | Days at the 1% stop (not strong) | Best / worst day |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tight_many | 983 of 2264 | 2.9 | 14 | 29% | 30% | $4 | -$2 | $0 | 2% | 3.5 / 2.5 | 38% | 0 | 0 (0) | $38 / -$13 |
| tight_one | 983 of 2264 | 1.1 | 3 | 28% | 31% | $4 | -$2 | $0 | 2% | 1.1 / 1.1 | 28% | 0 | 0 (0) | $18 / -$6 |

Average shares a trade: tight_many 4.8, tight_one 5.1.
Signals the engine turned down: tight_many: round-trip costs $0.32 are over 10% of the $2 risk budget 247, round-trip costs $0.28 are over 10% of the $2 risk budget 244, round-trip costs $0.29 are over 10% of the $2 risk budget 238, round-trip costs $0.34 are over 10% of the $2 risk budget 230, round-trip costs $0.31 are over 10% of the $2 risk budget 229, round-trip costs $0.27 are over 10% of the $2 risk budget 207; tight_one: round-trip costs $0.34 are over 10% of the $2 risk budget 140, round-trip costs $0.32 are over 10% of the $2 risk budget 129, round-trip costs $0.31 are over 10% of the $2 risk budget 129, round-trip costs $0.42 are over 10% of the $2 risk budget 127, round-trip costs $0.36 are over 10% of the $2 risk budget 126, round-trip costs $0.33 are over 10% of the $2 risk budget 120.

## Strong trend days (open to close 1%+, close in the outer fifth)

Index ETF-days that were strong trend days: 1283.

| Version | Strong ETF-days traded | Net on them | Net on other days | Exits |
|---|---|---|---|---|
| tight_many | 648 | $9,690 | -$12,278 | stop loss 1823, profit target 542, flat by the close 345, session end 1 |
| tight_one | 430 | $3,390 | -$4,788 | stop loss 705, profit target 206, flat by the close 146 |

## The other five ETFs (side table, no luck checks)

| ETF | Version | Net | Trades | Years up | Win rate | Win rate needed | Cost share of target |
|---|---|---|---|---|---|---|---|

## Random-walk gate

| Version | Trades | Net | Beat random | OK |
|---|---|---|---|---|
| tight_many | 1651 | -$297 | 56% | yes |
| tight_one | 516 | $831 | 88% | yes |

The risk per trade, the $150 hard cap, the 12-trade daily setting, the 1% day stop and the 10% halt are Nil's rules; this test changes them only in memory and nothing goes live without his signature.
