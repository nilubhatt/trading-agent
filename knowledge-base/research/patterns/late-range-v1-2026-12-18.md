# Late-day breakout of the 13:00-14:30 range: history test (2026-12-18)

SPY and QQQ, design years 2016-2024 (2025-2026 locked, not read). Live engine with settings v5, risk 0.05% of the account ($50 on $100,000), fixed stop, held to 15:55, one fresh $100,000 account a year, spread, fees and stop slippage counted. Rule and pass rules written first: knowledge-base/strategies/late_range_breakout/README.md. Candidate 5 on knowledge-base/sme/ranked.md.

## Verdict

FAILED: no version passed every check. The rule stays off; no re-tuning.

PBO across the 2 versions: 0.62 (needs under 0.2). Trials counted for deflated Sharpe: 3485.

| Version | Net | Trades | Win rate | Avg trade | Years up | Beat random | Deflated Sharpe | Random-walk gate | Pass |
|---|---|---|---|---|---|---|---|---|---|
| confirm | -$195 | 236 | 47% | -$1 | 3/9 | 35% | 0.00 | ok | no |
| direct | -$587 | 653 | 49% | -$1 | 2/9 | 39% | 0.00 | ok | no |

## Net by year

| Year | confirm | direct |
|---|---|---|
| 2016 | -$8 | -$193 |
| 2017 | -$245 | -$357 |
| 2018 | $72 | -$47 |
| 2019 | -$217 | -$430 |
| 2020 | -$62 | $71 |
| 2021 | -$11 | -$63 |
| 2022 | $187 | $550 |
| 2023 | $200 | -$80 |
| 2024 | -$111 | -$36 |

## Facts

| Version | Avg win | Avg loss | Avg cost | Cost / risk | Net by ETF | Exits |
|---|---|---|---|---|---|---|
| confirm | $18 | -$17 | $0 | 1% | QQQ $24, SPY -$219 | flat by the close 221, stop loss 15 |
| direct | $21 | -$22 | $0 | 1% | QQQ -$214, SPY -$373 | flat by the close 583, stop loss 70 |

## Random-walk gate

| Version | Trades | Net | Beat random | OK |
|---|---|---|---|---|
| confirm | 156 | -$455 | 5% | yes |
| direct | 380 | -$774 | 10% | yes |
