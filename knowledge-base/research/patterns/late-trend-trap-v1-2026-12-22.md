# Late trap on a trend day: history test (2026-12-22)

SPY, QQQ, IWM, design years 2016-2024 (2025-2026 locked, not read). Live engine with settings v5, risk 0.05% of the account ($50 on $100,000), fixed stop, target the day's extreme + 1 cent checked at bar closes, one fresh $100,000 account a year, spread, fees and stop slippage counted. Rule and pass rules written first: knowledge-base/strategies/late_trend_trap/README.md. Candidate 3 on the senior expert's Dec 21 ranked list.

## Verdict

FAILED: the rule version did not pass every check. The rule stays off; no re-tuning.

desk_bar (rule net > 0 and beat random >= 95%; the combined desk's joining test, not a pass rule): no.

PBO across the 2 versions: 1.00 (needs under 0.2). Only the rule version can pass; close is the control (same entries held to 15:55). Trials counted for deflated Sharpe: 3499.

| Version | Net | Trades | Win rate | Avg trade | Years up | Beat random | Beat random way | Deflated Sharpe | Random-walk gate | Pass |
|---|---|---|---|---|---|---|---|---|---|---|
| rule | $0 | 0 | 0% | $0 | 0/9 | - | - | 0.00 | FAIL | no |
| close | $0 | 0 | 0% | $0 | 0/9 | - | - | 0.00 | FAIL | no |

## Checks (rule version)

| Check | Result |
|---|---|
| net | FAIL |
| years | FAIL |
| beat_random | FAIL |
| pbo | FAIL |
| deflated_sharpe | FAIL |
| min_trades | FAIL |
| other_days_positive | FAIL |
| beat_random_direction | FAIL |
| random_walk_gate | FAIL |

## Strong trend days vs the other qualifying days

Strong trend day = the label of the earlier trend-day tests (open to close 1% or more, closing in the outer fifth of the day's range). Index ETF-days with that label: 1283. Pass check: the rule version must be net positive on the days without the label.

| Version | Trades on strong days | With the day's move | Net on strong days | Trades on other days | Net on other days | Win rate other days |
|---|---|---|---|---|---|---|
| rule | 0 | 0 | $0 | 0 | $0 | 0% |
| close | 0 | 0 | $0 | 0 | $0 | 0% |

## Net by year

| Year | rule | close |
|---|---|---|
| 2016 | $0 | $0 |
| 2017 | $0 | $0 |
| 2018 | $0 | $0 |
| 2019 | $0 | $0 |
| 2020 | $0 | $0 |
| 2021 | $0 | $0 |
| 2022 | $0 | $0 |
| 2023 | $0 | $0 |
| 2024 | $0 | $0 |

## Facts

| Version | Avg win | Avg loss | Avg cost | Cost / risk | Net by ETF | Net by side | Exits |
|---|---|---|---|---|---|---|---|
| rule | - | - | - | - | - | - | - |
| close | - | - | - | - | - | - | - |

## Random-walk gate

| Version | Trades | Net | Beat random | OK |
|---|---|---|---|---|
| rule | 7 | $338 | 96% | no |
| close | 7 | $338 | 96% | no |
