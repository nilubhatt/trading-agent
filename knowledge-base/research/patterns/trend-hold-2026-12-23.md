# Hold the funds only in an up-trend, with the QQQ pair on top (2026-12-23)

All eight ETFs, 5-minute bars (split and dividend adjusted), design years only (2025-2026 locked). From 2016-06-27 (the first day the 100-day average exists). Rules written first: knowledge-base/strategies/trend_hold/README.md. Trades at the 15:55 open, half the spread and fees on each fill. History only: nothing live changes.

## Verdict

Nothing passed.

Deflated Sharpe counts 3552 trials. PBO across the 4 configurations 0.04. Random-walk gate: ok.

| | $ a year | Net | Years up | Green days | Worst drop | 10% stop hit | Sharpe (a year) | Share of money in the market | Beat random | Deflated Sharpe | Passed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 8 funds, in up-trends only | $5,902 | $53,118 | 8/9 | 55% | -$16,695 | 2019-10-02 | 0.61 | 58% | 0% | 0.04 | no |
| SPY, in up-trends only | $9,751 | $87,758 | 7/9 | 56% | -$23,474 | 2018-05-29 | 0.90 | 72% | 4% | 0.17 | no |
| 8 funds + QQQ pair | $7,530 | $67,771 | 8/9 | 54% | -$14,199 | no | 0.78 | 58% | 0% | 0.10 | no |
| SPY + QQQ pair | $11,379 | $102,411 | 7/9 | 54% | -$20,910 | 2018-05-29 | 1.05 | 72% | 4% | 0.30 | no |
| QQQ pair alone | $1,628 | $14,653 | 7/9 | 48% | -$2,323 | no | 1.36 | - | - | - | - |
| SPY bought and held ($100,000) | $25,993 | $233,934 | 7/9 | 55% | -$63,846 | 2018-02-08 | 0.81 | 100% | - | - | - |

Failed checks: 8 funds, in up-trends only: beat_random, deflated_sharpe, min_trades; SPY, in up-trends only: beat_random, deflated_sharpe, min_trades; 8 funds + QQQ pair: beat_random, deflated_sharpe; SPY + QQQ pair: beat_random, deflated_sharpe

## Against SPY buy-and-hold on equal terms

| | Net | SPY at the same share of money in the market | This scaled to SPY's worst drop |
|---|---|---|---|
| 8 funds, in up-trends only | $53,118 | $135,979 | $203,136 |
| SPY, in up-trends only | $87,758 | $169,577 | $238,689 |
| 8 funds + QQQ pair | $67,771 | $135,979 | $304,745 |
| SPY + QQQ pair | $102,411 | $169,577 | $312,707 |

## The hard years

| | 2018 | worst drop in 2018 | 2020 | worst drop in 2020 | 2022 | worst drop in 2022 |
|---|---|---|---|---|---|---|
| 8 funds, in up-trends only | $161 | -$10,575 | $9,238 | -$11,512 | -$3,236 | -$14,595 |
| SPY, in up-trends only | -$3,923 | -$15,425 | $9,566 | -$16,803 | -$12,171 | -$12,832 |
| 8 funds + QQQ pair | $2,865 | -$10,122 | $11,762 | -$10,126 | -$93 | -$12,595 |
| SPY + QQQ pair | -$1,220 | -$15,001 | $12,091 | -$12,799 | -$9,028 | -$10,496 |
| SPY bought and held | -$6,716 | -$29,788 | $31,136 | -$60,482 | -$47,026 | -$63,846 |

| Year | 8 funds, in up-trends only | SPY, in up-trends only | 8 funds + QQQ pair | SPY + QQQ pair | SPY bought and held |
|---|---|---|---|---|---|
| 2016 | $3,070 | $9,919 | $2,576 | $9,425 | $12,108 |
| 2017 | $9,904 | $22,772 | $10,516 | $23,384 | $24,321 |
| 2018 | $161 | -$3,923 | $2,865 | -$1,220 | -$6,716 |
| 2019 | $542 | $901 | $388 | $746 | $40,368 |
| 2020 | $9,238 | $9,566 | $11,762 | $12,091 | $31,136 |
| 2021 | $19,117 | $26,135 | $23,441 | $30,459 | $57,775 |
| 2022 | -$3,236 | -$12,171 | -$93 | -$9,028 | -$47,026 |
| 2023 | $5,874 | $13,372 | $6,644 | $14,142 | $55,491 |
| 2024 | $8,447 | $21,187 | $9,672 | $22,412 | $66,478 |
