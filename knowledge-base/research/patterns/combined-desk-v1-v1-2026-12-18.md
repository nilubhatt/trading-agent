# Combined desk desk-v1: history test (2026-12-18)

Design years 2016-2024 (2025-2026 locked, not read). Live engine with settings v5 and its risk rules, risk 0.05% of the account, one fresh $100,000 account a year, spread, fees and stop slippage counted, scheduled FOMC days and weekly releases fed in. Mix, selector and pass rules written first: knowledge-base/strategies/combined_desk/README.md.

## Verdict

FAILED: no desk version passed every check. Final for this mix and selector.

PBO across desk_open, mix_open, desk_pct, mix_pct: 0.05 (needs under 0.2). Trials counted for deflated Sharpe: 3493.

| Check | desk_open | desk_pct |
|---|---|---|
| net | pass | pass |
| years | pass | pass |
| beat_random | pass | pass |
| pbo | pass | pass |
| deflated_sharpe | FAIL | FAIL |
| no_year_over_half | pass | pass |
| random_walk_gate | pass | pass |
| mix_adds | FAIL | FAIL |
| clean | FAIL | FAIL |

| | desk_open | desk_pct |
|---|---|---|
| Net | $9,913 | $7,469 |
| Trades | 1744 | 2066 |
| Win rate | 37% | 40% |
| Years up | 8/9 | 7/9 |
| Beat random | 100% | 100% |
| Deflated Sharpe | 0.30 (needs 0.95) | 0.22 (needs 0.95) |
| Best part alone | part_noise_band_open $11,886 | part_noise_band_pct $9,796 |
| Random walk | 1098 trades, $-2,460, beat random 0.29 | 1305 trades, $120, beat random 0.635 |
| Day stops / halts | 0 / 0 | 0 / 0 |
| Bar and invariant problems | 2 | 2 |

## Net by year vs SPY buy-and-hold (fresh account each year)

| Year | desk_open | desk_pct | SPY buy-and-hold |
|---|---|---|---|
| 2016 | $-315 | $-362 | $13,311 |
| 2017 | $969 | $389 | $20,899 |
| 2018 | $2,868 | $2,075 | $-5,267 |
| 2019 | $128 | $82 | $33,341 |
| 2020 | $811 | $1,040 | $17,707 |
| 2021 | $1,959 | $1,716 | $28,218 |
| 2022 | $2,434 | $1,738 | $-18,407 |
| 2023 | $992 | $832 | $25,551 |
| 2024 | $66 | $-39 | $25,703 |

## Every run (net, trades, years up, daily Sharpe)

| Run | Net | Trades | Years up | Sharpe |
|---|---|---|---|---|
| desk_open | $9,913 | 1744 | 8/9 | 0.066 |
| desk_pct | $7,469 | 2066 | 7/9 | 0.059 |
| loo_early_extreme_open | $10,164 | 1643 | 8/9 | 0.068 |
| loo_early_extreme_pct | $7,817 | 1964 | 7/9 | 0.063 |
| loo_h2_daily_open | $10,080 | 1717 | 8/9 | 0.067 |
| loo_h2_daily_pct | $7,475 | 2041 | 8/9 | 0.060 |
| loo_noise_band_open | $1,072 | 832 | 5/9 | 0.012 |
| loo_noise_band_pct | $593 | 953 | 5/9 | 0.007 |
| loo_trend_repeat_open | $10,790 | 1508 | 8/9 | 0.075 |
| loo_trend_repeat_pct | $8,958 | 1782 | 8/9 | 0.076 |
| mix_open | $7,082 | 2409 | 5/9 | 0.042 |
| mix_pct | $5,599 | 2862 | 5/9 | 0.038 |
| part_early_extreme_open | $-95 | 191 | 4/9 | -0.002 |
| part_early_extreme_pct | $-148 | 191 | 4/9 | -0.004 |
| part_h2_daily_open | $57 | 67 | 6/9 | 0.002 |
| part_h2_daily_pct | $57 | 67 | 6/9 | 0.002 |
| part_noise_band_open | $11,886 | 1597 | 6/9 | 0.077 |
| part_noise_band_pct | $9,796 | 1922 | 7/9 | 0.078 |
| part_trend_repeat_open | $-14 | 1727 | 4/9 | -0.000 |
| part_trend_repeat_pct | $-1,619 | 2063 | 4/9 | -0.013 |
| small_open | $983 | 1773 | 9/9 | 0.068 |
| small_pct | $782 | 2066 | 8/9 | 0.065 |
| walk_open | $-2,460 | 1098 | 0/3 | -0.032 |
| walk_pct | $120 | 1305 | 2/3 | 0.002 |

## Inside desk_open: each part's own trades

| Part | Trades | Net |
|---|---|---|
| early_extreme_reversal | 101 | $-251 |
| h2_trend_pullback | 32 | $69 |
| noise_band_breakout | 1240 | $10,909 |
| trend_repeat | 371 | $-814 |

By kind of day (desk_open):

- neutral: 778 trades, $8,042
- range_likely: 29 trades, $-122
- shock: 130 trades, $59
- trend_likely: 807 trades, $1,934

## Inside desk_pct: each part's own trades

| Part | Trades | Net |
|---|---|---|
| early_extreme_reversal | 102 | $-349 |
| h2_trend_pullback | 33 | $203 |
| noise_band_breakout | 1507 | $9,189 |
| trend_repeat | 424 | $-1,574 |

By kind of day (desk_pct):

- neutral: 929 trades, $6,475
- range_likely: 29 trades, $-134
- shock: 154 trades, $-190
- trend_likely: 954 trades, $1,318

## Kind-of-day counts (ETF-days)

- neutral: 3171
- range_likely: 804
- shock: 387
- trend_likely: 2367

## Problems found by the bar and invariant checks

desk_open: 2, desk_pct: 2, loo_early_extreme_open: 2, loo_early_extreme_pct: 2, loo_h2_daily_open: 2, loo_h2_daily_pct: 2, loo_trend_repeat_open: 2, loo_trend_repeat_pct: 2, mix_open: 2, mix_pct: 2, part_noise_band_open: 2, part_noise_band_pct: 2, part_trend_repeat_open: 1, part_trend_repeat_pct: 1, small_open: 1, small_pct: 1
- 2016: QQQ 2016-12-30T15:00:00+00:00: risk $50.81 above the $50 budget
- 2019: QQQ 2019-09-05T14:00:00+00:00: risk $58.93 above the $50 budget
- 2016: QQQ 2016-12-30T15:00:00+00:00: risk $50.81 above the $50 budget
- 2019: QQQ 2019-09-05T14:00:00+00:00: risk $58.93 above the $50 budget
