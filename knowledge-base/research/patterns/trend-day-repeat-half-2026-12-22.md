# Trend-day repeat with a 0.05% target, and one trade a day (0.05% risk, both ways): history test (2026-12-22)

SPY, QQQ, IWM, design years 2016-2024 (2025-2026 locked, not read). Live engine with settings v5 except: risk 0.05% of the account ($50), stop never moves, one-index-bet lesson off in memory. half: target 1R (0.05%, $50), up to 30 trades a day. half_one: target 1R, the day's first trade only. full_one: target 2R (0.1%, $100), the day's first trade only. One fresh $100,000 account a year; spread, fees, fill buffer and stop slippage counted. Rule and pass rules written first: knowledge-base/strategies/trend_repeat_half/README.md.

## Verdict

FAILED: no version passed every check. The rule stays off; no re-tuning.

PBO across the 3 versions: 0.43 (needs under 0.2). Trials counted for deflated Sharpe: 3501.

| Version | Net | Trades | Win rate | Avg trade | Years up | Beat random | Deflated Sharpe | Random-walk gate | Pass |
|---|---|---|---|---|---|---|---|---|---|
| half | -$4,998 | 4017 | 44% | -$1 | 3/9 | 18% | 0.00 | ok | no |
| half_one | -$789 | 1356 | 45% | -$1 | 4/9 | 50% | 0.00 | ok | no |
| full_one | $396 | 1356 | 38% | $0 | 4/9 | 65% | 0.00 | ok | no |

## Net by year

| Year | half | half_one | full_one |
|---|---|---|---|
| 2016 | $181 | -$120 | $12 |
| 2017 | -$904 | $210 | $472 |
| 2018 | $755 | -$496 | -$616 |
| 2019 | -$2,256 | -$227 | -$260 |
| 2020 | -$278 | $602 | $753 |
| 2021 | -$1,023 | -$524 | -$965 |
| 2022 | $1,870 | $128 | $1,304 |
| 2023 | -$1,555 | $106 | -$109 |
| 2024 | -$1,786 | -$468 | -$195 |

## What Nil asked about ($100,000 account)

Win rate needed = the break-even win rate for the actual average win and loss after costs (33% if a win were exactly twice a loss).

| Version | Days traded | Trades a traded day | Most in a day | Win rate | Win rate needed | Avg win | Avg loss | Cost a trade | Cost share of target | Trades on winning / losing days | Traded days green | Days +1% | Days at the 1% stop (not strong) | Best / worst day |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| half | 1201 of 2264 | 3.3 | 15 | 44% | 46% | $50 | -$42 | $1 | 3% | 4.0 / 2.9 | 42% | 0 | 0 (0) | $698 / -$271 |
| half_one | 1201 of 2264 | 1.1 | 3 | 45% | 45% | $50 | -$42 | $1 | 3% | 1.1 / 1.1 | 45% | 0 | 0 (0) | $195 / -$140 |
| full_one | 1201 of 2264 | 1.1 | 3 | 38% | 37% | $70 | -$42 | $1 | 1% | 1.1 / 1.1 | 38% | 0 | 0 (0) | $357 / -$140 |

Signals the engine turned down: half: round-trip costs $6.16 are over 10% of the $50 risk budget 19, round-trip costs $5.10 are over 10% of the $50 risk budget 17, round-trip costs $6.74 are over 10% of the $50 risk budget 17, round-trip costs $5.60 are over 10% of the $50 risk budget 14, round-trip costs $6.27 are over 10% of the $50 risk budget 14, round-trip costs $6.20 are over 10% of the $50 risk budget 13; half_one: round-trip costs $6.27 are over 10% of the $50 risk budget 11, round-trip costs $7.17 are over 10% of the $50 risk budget 11, round-trip costs $6.74 are over 10% of the $50 risk budget 11, round-trip costs $6.16 are over 10% of the $50 risk budget 9, round-trip costs $5.77 are over 10% of the $50 risk budget 8, round-trip costs $5.35 are over 10% of the $50 risk budget 8; full_one: round-trip costs $6.27 are over 10% of the $50 risk budget 11, round-trip costs $7.17 are over 10% of the $50 risk budget 11, round-trip costs $6.74 are over 10% of the $50 risk budget 11, round-trip costs $6.16 are over 10% of the $50 risk budget 9, round-trip costs $5.77 are over 10% of the $50 risk budget 8, round-trip costs $5.35 are over 10% of the $50 risk budget 8.

## How much the one-index-bet limit changes 'half' (reported, not judged)

| Version | Net | Trades | Years up | Beat random |
|---|---|---|---|---|
| half (no limit, judged) | -$4,998 | 4017 | 3/9 | 18% |
| half_limit (live limit on) | -$2,823 | 2617 | 2/9 | 36% |

| Version | Days traded | Trades a traded day | Most in a day | Win rate | Win rate needed | Avg win | Avg loss | Cost a trade | Cost share of target | Trades on winning / losing days | Traded days green | Days +1% | Days at the 1% stop (not strong) | Best / worst day |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| half_limit | 1201 of 2264 | 2.2 | 9 | 44% | 46% | $49 | -$41 | $1 | 3% | 2.4 / 2.0 | 46% | 0 | 0 (0) | $263 / -$203 |

Signals the engine turned down with the limit on: IWM already carries the index bet this way 2627, QQQ already carries the index bet this way 2104, SPY already carries the index bet this way 648, round-trip costs $6.74 are over 10% of the $50 risk budget 13, round-trip costs $7.17 are over 10% of the $50 risk budget 13, round-trip costs $5.02 are over 10% of the $50 risk budget 11.

## The $10,000 account (0.05% = $5 risk, same targets in R, notional capped at $10,000)

| Version | Net | Trades | Years up | Beat random |
|---|---|---|---|---|
| half | -$408 | 3978 | 4/9 | 26% |
| half_one | $3 | 1364 | 6/9 | 68% |
| full_one | $163 | 1364 | 6/9 | 80% |

| Version | Days traded | Trades a traded day | Most in a day | Win rate | Win rate needed | Avg win | Avg loss | Cost a trade | Cost share of target | Trades on winning / losing days | Traded days green | Days +1% | Days at the 1% stop (not strong) | Best / worst day |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| half | 1206 of 2264 | 3.3 | 14 | 43% | 44% | $5 | -$4 | $0 | 3% | 3.9 / 2.9 | 41% | 0 | 0 (0) | $67 / -$26 |
| half_one | 1206 of 2264 | 1.1 | 3 | 44% | 44% | $5 | -$4 | $0 | 3% | 1.1 / 1.1 | 44% | 0 | 0 (0) | $21 / -$13 |
| full_one | 1206 of 2264 | 1.1 | 3 | 38% | 37% | $7 | -$4 | $0 | 1% | 1.1 / 1.1 | 38% | 0 | 0 (0) | $32 / -$13 |

Average shares a trade: half 8.3, half_one 8.4, full_one 8.4.
Signals the engine turned down: half: round-trip costs $0.52 are over 10% of the $5 risk budget 83, round-trip costs $0.60 are over 10% of the $5 risk budget 69, round-trip costs $0.54 are over 10% of the $5 risk budget 68, round-trip costs $0.51 are over 10% of the $5 risk budget 62, round-trip costs $0.59 are over 10% of the $5 risk budget 59, round-trip costs $0.56 are over 10% of the $5 risk budget 58; half_one: round-trip costs $0.52 are over 10% of the $5 risk budget 29, round-trip costs $0.54 are over 10% of the $5 risk budget 25, round-trip costs $0.60 are over 10% of the $5 risk budget 23, round-trip costs $0.56 are over 10% of the $5 risk budget 23, round-trip costs $0.59 are over 10% of the $5 risk budget 23, round-trip costs $0.51 are over 10% of the $5 risk budget 22; full_one: round-trip costs $0.52 are over 10% of the $5 risk budget 29, round-trip costs $0.54 are over 10% of the $5 risk budget 25, round-trip costs $0.60 are over 10% of the $5 risk budget 23, round-trip costs $0.56 are over 10% of the $5 risk budget 23, round-trip costs $0.59 are over 10% of the $5 risk budget 23, round-trip costs $0.51 are over 10% of the $5 risk budget 22.

## Strong trend days (open to close 1%+, close in the outer fifth)

Index ETF-days that were strong trend days: 1283.

| Version | Strong ETF-days traded | Net on them | Net on other days | Exits |
|---|---|---|---|---|
| half | 772 | $24,724 | -$29,722 | stop loss 1947, profit target 1347, flat by the close 721, session end 2 |
| half_one | 487 | $7,415 | -$8,204 | stop loss 663, profit target 480, flat by the close 213 |
| full_one | 487 | $12,694 | -$12,299 | stop loss 742, flat by the close 382, profit target 232 |

## The other five ETFs (side table, no luck checks)

| ETF | Version | Net | Trades | Years up | Win rate | Win rate needed | Cost share of target |
|---|---|---|---|---|---|---|---|

## Random-walk gate

| Version | Trades | Net | Beat random | OK |
|---|---|---|---|---|
| half | 1755 | $268 | 66% | yes |
| half_one | 526 | $889 | 83% | yes |
| full_one | 526 | $891 | 79% | yes |

The risk per trade, the $150 hard cap, the 12-trade daily setting, the 1% day stop and the 10% halt are Nil's rules; this test changes them only in memory and nothing goes live without his signature.
