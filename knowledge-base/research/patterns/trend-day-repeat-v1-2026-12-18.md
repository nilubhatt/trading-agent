# Trend-day repeat (0.1% targets, 0.05% risk, both ways): history test (2026-12-18)

SPY, QQQ, IWM, design years 2016-2024 (2025-2026 locked, not read). Live engine with settings v5 except: risk 0.05% of the account ($50), fixed target 2R (0.1%, $100), stop never moves, up to 30 trades a day (the code's hard cap). One fresh $100,000 account a year; spread, fees, fill buffer and stop slippage counted. Rule and pass rules written first: knowledge-base/strategies/trend_repeat/README.md.

## Verdict

FAILED: no version passed every check. The rule stays off; no re-tuning.

PBO across the 2 versions: 0.46 (needs under 0.2). Trials counted for deflated Sharpe: 3481.

| Version | Net | Trades | Win rate | Avg trade | Years up | Beat random | Deflated Sharpe | Random-walk gate | Pass |
|---|---|---|---|---|---|---|---|---|---|
| pct | -$1,693 | 2069 | 38% | -$1 | 4/9 | 50% | 0.00 | ok | no |
| pct_tight | $93 | 430 | 33% | $0 | 4/9 | 61% | 0.00 | ok | no |

## Net by year

| Year | pct | pct_tight |
|---|---|---|
| 2016 | -$471 | $419 |
| 2017 | $143 | $489 |
| 2018 | $345 | -$331 |
| 2019 | -$609 | -$219 |
| 2020 | $282 | $317 |
| 2021 | -$907 | -$100 |
| 2022 | $878 | $236 |
| 2023 | -$892 | -$151 |
| 2024 | -$460 | -$566 |

## What Nil asked about ($100,000 account)

Win rate needed = the break-even win rate for the actual average win and loss after costs (33% if a win were exactly twice a loss).

| Version | Days traded | Trades a traded day | Most in a day | Win rate | Win rate needed | Avg win | Avg loss | Cost a trade | Cost share of target | Trades on winning / losing days | Days +1% | Days at the 1% stop (not strong) | Best / worst day |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pct | 1201 of 2264 | 1.7 | 7 | 38% | 38% | $66 | -$41 | $0 | 0% | 1.8 / 1.7 | 0 | 0 (0) | $331 / -$184 |
| pct_tight | 395 of 2264 | 1.1 | 3 | 33% | 33% | $88 | -$43 | $0 | 0% | 1.1 / 1.1 | 0 | 0 (0) | $219 / -$135 |

Signals the engine turned down: pct: IWM already carries the index bet this way 2570, QQQ already carries the index bet this way 2202, SPY already carries the index bet this way 869, round-trip costs $6.74 are over 10% of the $50 risk budget 13, round-trip costs $7.17 are over 10% of the $50 risk budget 11, round-trip costs $5.35 are over 10% of the $50 risk budget 10; pct_tight: IWM already carries the index bet this way 137, QQQ already carries the index bet this way 103, SPY already carries the index bet this way 36, round-trip costs $7.17 are over 10% of the $50 risk budget 4, round-trip costs $5.37 are over 10% of the $50 risk budget 3, round-trip costs $7.23 are over 10% of the $50 risk budget 3.

## The $10,000 account (0.05% = $5 risk, $10 target, notional capped at $10,000)

| Version | Net | Trades | Years up | Beat random |
|---|---|---|---|---|
| pct | -$77 | 2053 | 5/9 | 57% |
| pct_tight | $74 | 433 | 4/9 | 76% |

| Version | Days traded | Trades a traded day | Most in a day | Win rate | Win rate needed | Avg win | Avg loss | Cost a trade | Cost share of target | Trades on winning / losing days | Days +1% | Days at the 1% stop (not strong) | Best / worst day |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pct | 1206 of 2264 | 1.7 | 6 | 38% | 38% | $6 | -$4 | $0 | 0% | 1.7 / 1.7 | 0 | 0 (0) | $26 / -$18 |
| pct_tight | 399 of 2264 | 1.1 | 3 | 33% | 32% | $9 | -$4 | $0 | 0% | 1.1 / 1.1 | 0 | 0 (0) | $22 / -$12 |

Average shares a trade: pct 8.5, pct_tight 8.4.
Signals the engine turned down: pct: IWM already carries the index bet this way 2542, QQQ already carries the index bet this way 2279, SPY already carries the index bet this way 854, round-trip costs $0.52 are over 10% of the $5 risk budget 44, round-trip costs $0.60 are over 10% of the $5 risk budget 40, round-trip costs $0.54 are over 10% of the $5 risk budget 40; pct_tight: IWM already carries the index bet this way 137, QQQ already carries the index bet this way 104, SPY already carries the index bet this way 37, round-trip costs $0.56 are over 10% of the $5 risk budget 8, round-trip costs $0.54 are over 10% of the $5 risk budget 8, round-trip costs $0.53 are over 10% of the $5 risk budget 7.

## Strong trend days (open to close 1%+, close in the outer fifth)

Index ETF-days that were strong trend days: 1283.

| Version | Strong ETF-days traded | Net on them | Net on other days | Exits |
|---|---|---|---|---|
| pct | 561 | $19,488 | -$21,181 | stop loss 1101, flat by the close 660, profit target 307, session end 1 |
| pct_tight | 154 | $4,328 | -$4,235 | stop loss 271, profit target 92, flat by the close 67 |

## The other five ETFs (side table, no luck checks)

| ETF | Version | Net | Trades | Years up | Win rate | Win rate needed | Cost share of target |
|---|---|---|---|---|---|---|---|
| XLK | pct | $108 | 263 | 2/9 | 47% | 47% | 0% |
| XLK | pct_tight | $140 | 20 | 3/9 | 40% | 34% | 0% |
| XLF | pct | -$1,700 | 390 | 1/9 | 40% | 46% | 0% |
| XLF | pct_tight | -$456 | 36 | 1/9 | 22% | 33% | 0% |
| XLE | pct | -$807 | 228 | 2/9 | 44% | 51% | 0% |
| XLE | pct_tight | $17 | 16 | 2/9 | 44% | 43% | 0% |
| UNG | pct | -$1,481 | 675 | 2/9 | 36% | 41% | 0% |
| UNG | pct_tight | -$92 | 46 | 4/9 | 35% | 38% | 0% |
| GLD | pct | -$396 | 240 | 3/9 | 46% | 49% | 0% |
| GLD | pct_tight | $293 | 21 | 4/9 | 52% | 37% | 0% |

## Random-walk gate

| Version | Trades | Net | Beat random | OK |
|---|---|---|---|---|
| pct | 1252 | $1,294 | 78% | yes |
| pct_tight | 185 | -$263 | 48% | yes |

The risk per trade, the $150 hard cap, the 12-trade daily setting, the 1% day stop and the 10% halt are Nil's rules; this test changes them only in memory and nothing goes live without his signature.
