# Late test of the open on trading-range days: history test (2026-12-22)

SPY, QQQ, IWM, design years 2016-2024 (2025-2026 locked, not read). Live engine with settings v5, risk 0.05% of the account ($50 on $100,000), fixed stop, target the 09:30 open at bar closes, one fresh $100,000 account a year, spread, fees and stop slippage counted. Rule and pass rules written first: knowledge-base/strategies/open_fade_late/README.md. Candidate 7 on the senior expert's Dec 21 ranked list. One trial only: a fail closes the open-as-a-magnet idea.

## Verdict

FAILED: the rule version did not pass every check. The rule stays off; no re-tuning; the open-as-a-magnet idea is closed.

desk_bar (rule net > 0 AND beat random >= 95%; the combined desk's joining test, not a pass rule): no.

PBO across the 2 versions: 0.50 (needs under 0.2). Only the rule version can pass; close is the control. Trials counted for deflated Sharpe: 3521.

Failed checks (rule): years, beat_random, beat_random_way_same_bars, pbo, deflated_sharpe, min_trades.

| Version | Net | Net bps/trade | Trades | Win rate | Avg trade | Years up | Beat random | Beat random way, same bars | Deflated Sharpe | Random-walk gate | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rule | $21 | 6.6 | 4 | 75% | $5 | 2/9 | 58% | 66% | 0.00 | ok | no |
| close | -$67 | -7.3 | 4 | 50% | -$17 | 1/9 | 18% | 48% | 0.00 | ok | no |

## Net by year

| Year | rule | close |
|---|---|---|
| 2016 | $0 | $0 |
| 2017 | $0 | $0 |
| 2018 | $0 | $0 |
| 2019 | $0 | $0 |
| 2020 | $43 | -$45 |
| 2021 | -$23 | -$23 |
| 2022 | $0 | $0 |
| 2023 | $0 | $0 |
| 2024 | $1 | $1 |

## Facts

| Version | Avg win | Avg loss | Avg cost | Cost / risk | Stops hit | Net by ETF | Net by way | Exits |
|---|---|---|---|---|---|---|---|---|
| rule | $22 | -$46 | $1 | 2% | 25% | IWM $23, QQQ -$2, SPY $1 | short $21 | flat by the close 2, setup no longer valid 1, stop loss 1 |
| close | $12 | -$45 | $1 | 2% | 50% | IWM $23, QQQ -$91, SPY $1 | short -$67 | stop loss 2, flat by the close 2 |

## Random-walk gate

| Version | Trades | Net | Beat random | OK |
|---|---|---|---|---|
| rule | 2 | -$89 | 10% | yes |
| close | 2 | -$89 | 10% | yes |
