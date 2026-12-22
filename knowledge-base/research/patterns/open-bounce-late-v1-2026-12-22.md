# Late sell-vacuum test of the open on range days: history test (2026-12-22)

SPY, QQQ, IWM, design years 2016-2024 (2025-2026 locked, not read). Live engine with settings v5, risk 0.05% of the account ($50 on $100,000), fixed stop, 2R target at bar closes, one fresh $100,000 account a year, spread, fees and stop slippage counted. Rule and pass rules written first: knowledge-base/strategies/open_bounce_late/README.md. Rank 6 on the senior expert's Dec 21 list.

## Verdict

FAILED: the rule version did not pass every check. The rule stays off; no re-tuning.

desk_bar (rule version net > 0 AND beat random >= 95%; the combined desk's joining test, not a pass rule): no.

PBO across the 2 versions: 1.00 (needs under 0.2). Only the rule version can pass; close is the control. Needs at least 300 trades. Trials counted for deflated Sharpe: 3519.

| Version | Net | Trades | Win rate | Avg trade | Years up | Beat random | Deflated Sharpe | Stop share (real / random walk) | Random-walk gate | Pass |
|---|---|---|---|---|---|---|---|---|---|---|
| rule | -$65 | 4 | 25% | -$16 | 0/9 | 22% | 0.00 | 50% / 33% | ok | no |
| close | -$65 | 4 | 25% | -$16 | 0/9 | 22% | 0.00 | 50% / 33% | ok | no |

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
| 2018 | $0 | $0 |
| 2019 | $0 | $0 |
| 2020 | $0 | $0 |
| 2021 | $0 | $0 |
| 2022 | -$46 | -$46 |
| 2023 | -$19 | -$19 |
| 2024 | $0 | $0 |

## Facts

| Version | Avg win | Avg loss | Avg cost | Cost / risk | Net by ETF | Net by side | Exits |
|---|---|---|---|---|---|---|---|
| rule | $27 | -$31 | $1 | 2% | IWM -$3, QQQ $27, SPY -$90 | long -$49, short -$16 | stop loss 2, flat by the close 2 |
| close | $27 | -$31 | $1 | 2% | IWM -$3, QQQ $27, SPY -$90 | long -$49, short -$16 | stop loss 2, flat by the close 2 |

## Random-walk gate

| Version | Trades | Net | Beat random | Stop share | OK |
|---|---|---|---|---|---|
| rule | 3 | $52 | 78% | 33% | yes |
| close | 3 | $141 | 93% | 33% | yes |
