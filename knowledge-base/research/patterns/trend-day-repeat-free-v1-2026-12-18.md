# Trend-day repeat without the one-index-bet limit (0.1% targets, 0.05% risk, both ways): history test (2026-12-18)

SPY, QQQ, IWM, design years 2016-2024 (2025-2026 locked, not read). Live engine with settings v5 except: risk 0.05% of the account ($50), fixed target 2R (0.1%, $100), stop never moves, up to 30 trades a day (the code's hard cap). One fresh $100,000 account a year; spread, fees, fill buffer and stop slippage counted. Rule and pass rules written first: knowledge-base/strategies/trend_repeat_free/README.md (the one-index-bet lesson switched off in memory).

## Verdict

FAILED: no version passed every check. The rule stays off; no re-tuning.

PBO across the 2 versions: 0.68 (needs under 0.2). Trials counted for deflated Sharpe: 3491.

| Version | Net | Trades | Win rate | Avg trade | Years up | Beat random | Deflated Sharpe | Random-walk gate | Pass |
|---|---|---|---|---|---|---|---|---|---|
| free | -$2,036 | 3270 | 38% | -$1 | 4/9 | 48% | 0.00 | ok | no |
| free_tight | $27 | 575 | 32% | $0 | 4/9 | 57% | 0.00 | ok | no |

## Net by year

| Year | free | free_tight |
|---|---|---|
| 2016 | -$266 | $507 |
| 2017 | $474 | $260 |
| 2018 | $1,073 | -$271 |
| 2019 | -$1,662 | -$748 |
| 2020 | $388 | $859 |
| 2021 | -$1,748 | -$201 |
| 2022 | $2,272 | $582 |
| 2023 | -$1,061 | -$87 |
| 2024 | -$1,506 | -$874 |

## What Nil asked about ($100,000 account)

Win rate needed = the break-even win rate for the actual average win and loss after costs (33% if a win were exactly twice a loss).

| Version | Days traded | Trades a traded day | Most in a day | Win rate | Win rate needed | Avg win | Avg loss | Cost a trade | Cost share of target | Trades on winning / losing days | Days +1% | Days at the 1% stop (not strong) | Best / worst day |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| free | 1201 of 2264 | 2.7 | 13 | 38% | 38% | $66 | -$41 | $1 | 1% | 3.1 / 2.5 | 0 | 0 (0) | $616 / -$272 |
| free_tight | 395 of 2264 | 1.5 | 4 | 32% | 32% | $91 | -$43 | $1 | 1% | 1.6 / 1.4 | 0 | 0 (0) | $390 / -$177 |

Signals the engine turned down: free: round-trip costs $6.16 are over 10% of the $50 risk budget 17, round-trip costs $5.10 are over 10% of the $50 risk budget 15, round-trip costs $6.74 are over 10% of the $50 risk budget 15, round-trip costs $6.07 are over 10% of the $50 risk budget 14, round-trip costs $6.27 are over 10% of the $50 risk budget 13, round-trip costs $7.17 are over 10% of the $50 risk budget 13; free_tight: round-trip costs $7.17 are over 10% of the $50 risk budget 4, round-trip costs $5.79 are over 10% of the $50 risk budget 4, round-trip costs $6.42 are over 10% of the $50 risk budget 3, round-trip costs $5.60 are over 10% of the $50 risk budget 3, round-trip costs $5.37 are over 10% of the $50 risk budget 3, round-trip costs $7.23 are over 10% of the $50 risk budget 3.

## The $10,000 account (0.05% = $5 risk, $10 target, notional capped at $10,000)

| Version | Net | Trades | Years up | Beat random |
|---|---|---|---|---|
| free | -$159 | 3258 | 4/9 | 47% |
| free_tight | $118 | 582 | 6/9 | 85% |

| Version | Days traded | Trades a traded day | Most in a day | Win rate | Win rate needed | Avg win | Avg loss | Cost a trade | Cost share of target | Trades on winning / losing days | Days +1% | Days at the 1% stop (not strong) | Best / worst day |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| free | 1206 of 2264 | 2.7 | 13 | 37% | 38% | $6 | -$4 | $0 | 1% | 3.1 / 2.5 | 0 | 0 (0) | $62 / -$26 |
| free_tight | 399 of 2264 | 1.5 | 4 | 32% | 31% | $9 | -$4 | $0 | 1% | 1.6 / 1.4 | 0 | 0 (0) | $37 / -$17 |

Average shares a trade: free 8.2, free_tight 8.0.
Signals the engine turned down: free: round-trip costs $0.52 are over 10% of the $5 risk budget 61, round-trip costs $0.54 are over 10% of the $5 risk budget 54, round-trip costs $0.60 are over 10% of the $5 risk budget 52, round-trip costs $0.51 are over 10% of the $5 risk budget 49, round-trip costs $0.56 are over 10% of the $5 risk budget 46, round-trip costs $0.53 are over 10% of the $5 risk budget 46; free_tight: round-trip costs $0.56 are over 10% of the $5 risk budget 9, round-trip costs $0.51 are over 10% of the $5 risk budget 8, round-trip costs $0.52 are over 10% of the $5 risk budget 8, round-trip costs $0.54 are over 10% of the $5 risk budget 8, round-trip costs $0.69 are over 10% of the $5 risk budget 8, round-trip costs $0.55 are over 10% of the $5 risk budget 7.

## Strong trend days (open to close 1%+, close in the outer fifth)

Index ETF-days that were strong trend days: 1283.

| Version | Strong ETF-days traded | Net on them | Net on other days | Exits |
|---|---|---|---|---|
| free | 772 | $31,081 | -$33,117 | stop loss 1753, flat by the close 1011, profit target 504, session end 2 |
| free_tight | 199 | $5,426 | -$5,399 | stop loss 367, profit target 127, flat by the close 81 |

## The other five ETFs (side table, no luck checks)

| ETF | Version | Net | Trades | Years up | Win rate | Win rate needed | Cost share of target |
|---|---|---|---|---|---|---|---|

## Random-walk gate

| Version | Trades | Net | Beat random | OK |
|---|---|---|---|---|
| free | 1384 | $509 | 72% | yes |
| free_tight | 189 | -$264 | 44% | yes |

The risk per trade, the $150 hard cap, the 12-trade daily setting, the 1% day stop and the 10% halt are Nil's rules; this test changes them only in memory and nothing goes live without his signature.
