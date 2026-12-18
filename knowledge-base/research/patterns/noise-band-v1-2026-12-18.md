# Noise-band breakout, SPY and QQQ: history test (2026-12-18)

Design years 2016-2024 (2025-2026 locked, not read). Live engine with settings v5, risk 0.05% of the account ($50 on $100,000), one fresh $100,000 account a year, spread, fees and stop slippage counted. Rule and pass rules written first: knowledge-base/strategies/noise_band_breakout/README.md. Candidate 2 on knowledge-base/sme/ranked.md.

## Verdict

FAILED: no version passed every check. The rule stays off; no re-tuning.

PBO across the 2 versions: 0.29 (needs under 0.2). Trials counted for deflated Sharpe: 3483.

| Version | Net | Trades | Win rate | Avg trade | Years up | Top year share | Beat random | Deflated Sharpe | Random-walk gate | Pass |
|---|---|---|---|---|---|---|---|---|---|---|
| band_vwap | $11,886 | 1597 | 35% | $7 | 6/9 | 31% | 100% | 0.53 | ok | no |
| band | $10,945 | 1594 | 35% | $7 | 6/9 | 30% | 100% | 0.42 | ok | no |

## Net by year

| Year | band_vwap | band |
|---|---|---|
| 2016 | -$225 | -$160 |
| 2017 | $1,020 | $934 |
| 2018 | $3,292 | $3,282 |
| 2019 | -$29 | -$356 |
| 2020 | $1,075 | $1,545 |
| 2021 | $3,641 | $3,253 |
| 2022 | $2,269 | $1,856 |
| 2023 | $977 | $806 |
| 2024 | -$136 | -$216 |

## Facts

| Version | Avg win | Avg loss | Avg cost | Cost / risk | Net by ETF | Exits |
|---|---|---|---|---|---|---|
| band_vwap | $92 | -$39 | $1 | 1% | QQQ $11,460, SPY $426 | stop loss 808, flat by the close 536, setup no longer valid 253 |
| band | $91 | -$40 | $1 | 1% | QQQ $10,505, SPY $440 | stop loss 817, flat by the close 581, setup no longer valid 196 |

## Random-walk gate

| Version | Trades | Net | Beat random | OK |
|---|---|---|---|---|
| band_vwap | 1296 | -$1,897 | 28% | yes |
| band | 1256 | -$1,296 | 39% | yes |
