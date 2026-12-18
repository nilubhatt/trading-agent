# Early-extreme reversal after 11:00: history test (2026-12-18)

SPY, QQQ, IWM, design years 2016-2024 (2025-2026 locked, not read). Live engine with settings v5, risk 0.05% of the account ($50 on $100,000), fixed stop, one fresh $100,000 account a year, spread, fees and stop slippage counted. Rule and pass rules written first: knowledge-base/strategies/early_extreme_reversal/README.md. Candidate 1 on knowledge-base/sme/ranked.md.

## Verdict

FAILED: no version passed every check. The rule stays off; no re-tuning.

PBO across the 2 versions: 0.39 (needs under 0.2). Trials counted for deflated Sharpe: 3481.

| Version | Net | Trades | Win rate | Avg trade | Years up | Beat random | Deflated Sharpe | Random-walk gate | Pass |
|---|---|---|---|---|---|---|---|---|---|
| mid | -$95 | 191 | 37% | -$0 | 4/9 | 48% | 0.00 | ok | no |
| close | -$562 | 191 | 28% | -$3 | 4/9 | 38% | 0.00 | ok | no |

## Net by year

| Year | mid | close |
|---|---|---|
| 2016 | $142 | $72 |
| 2017 | $77 | $173 |
| 2018 | $253 | $199 |
| 2019 | -$208 | -$156 |
| 2020 | -$43 | -$505 |
| 2021 | -$439 | -$492 |
| 2022 | -$232 | -$333 |
| 2023 | $374 | $501 |
| 2024 | -$19 | -$20 |

## Facts

| Version | Avg win | Avg loss | Avg cost | Cost / risk | Net by ETF | Exits |
|---|---|---|---|---|---|---|
| mid | $75 | -$44 | $1 | 1% | IWM $142, QQQ -$740, SPY $502 | stop loss 117, setup no longer valid 66, flat by the close 8 |
| close | $101 | -$43 | $1 | 1% | IWM -$167, QQQ -$638, SPY $242 | stop loss 129, flat by the close 62 |

## Random-walk gate

| Version | Trades | Net | Beat random | OK |
|---|---|---|---|---|
| mid | 58 | -$104 | 44% | yes |
| close | 58 | -$152 | 48% | yes |
