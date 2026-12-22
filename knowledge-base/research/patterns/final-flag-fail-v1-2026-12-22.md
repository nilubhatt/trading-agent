# Late-trend final flag: failed breakout of a small pattern: history test (2026-12-22)

SPY, QQQ, IWM, design years 2016-2024 (2025-2026 locked, not read). Live engine with settings v5, risk 0.05% of the account ($50 on $100,000), fixed stop, target at the pattern's far side (bar closes) or a 12-bar time exit, one fresh $100,000 account a year, spread, fees and stop slippage counted. Rule and pass rules written first: knowledge-base/strategies/final_flag_fail/README.md. Rank 5 on the senior expert's Dec 21 list.

## Verdict

FAILED: the rule version did not pass every check. The rule stays off; no re-tuning.

desk_bar (rule net > 0 and beat random >= 95%; the combined desk's joining test, not a pass rule): no.

PBO across the 2 versions: 0.50 (needs under 0.2). Only the rule version can pass; close is the control. Trials counted for deflated Sharpe: 3517.

| Version | Net | Trades | Win rate | Avg trade | Years up | Beat random | Deflated Sharpe | Stop share (real / walk) | Random-walk gate | Pass |
|---|---|---|---|---|---|---|---|---|---|---|
| rule | -$120 | 10 | 30% | -$12 | 1/9 | 28% | 0.00 | 70% / 67% | ok | no |
| close | -$231 | 10 | 10% | -$23 | 1/9 | 18% | 0.00 | 90% / 83% | ok | control |

## Checks (rule version)

| Check | Result |
|---|---|
| net | FAIL |
| years | FAIL |
| beat_random | FAIL |
| pbo | FAIL |
| deflated_sharpe | FAIL |
| min_trades | FAIL |
| random_walk_gate | ok |
| stop_share_below_random_walk | FAIL |

## Net by year

| Year | rule | close |
|---|---|---|
| 2016 | $0 | $0 |
| 2017 | $0 | $0 |
| 2018 | -$42 | -$42 |
| 2019 | -$43 | -$43 |
| 2020 | -$86 | -$86 |
| 2021 | -$87 | -$87 |
| 2022 | $184 | $73 |
| 2023 | -$45 | -$45 |
| 2024 | $0 | $0 |

## Facts

| Version | Avg win | Avg loss | Avg cost | Cost / risk | Avg hold (bars) | Long / short | Net by ETF | Exits |
|---|---|---|---|---|---|---|---|---|
| rule | $61 | -$43 | $1 | 2% | 4.6 | 4 / 6 | IWM $101, QQQ -$178, SPY -$42 | stop loss 7, setup no longer valid 3 |
| close | $159 | -$43 | $1 | 2% | 10.4 | 4 / 6 | IWM -$129, QQQ -$59, SPY -$42 | stop loss 9, flat by the close 1 |

## Random-walk gate

| Version | Trades | Net | Beat random | Stop share | OK |
|---|---|---|---|---|---|
| rule | 6 | -$66 | 25% | 67% | yes |
| close | 6 | -$128 | 24% | 83% | yes |
