> **Invalid (Dec 16 review):** engine bug, see knowledge-base/research/reviews/climax-range-review-2026-12-16.md.

# Full checks for the stage-1 leads (2026-12-16)

Design years 2016-2024 only; the vault was not read. Thresholds: money in at least 70% of years, beat 95% of 200 random-entry runs, deflated Sharpe at least 0.95, PBO under 0.2. $ a year assumes a $100k position on every trade.

| Lead | Trades | Net bps a trade | $ a year | Years up | Beat random | Deflated Sharpe | PBO | Passed |
|---|---|---|---|---|---|---|---|---|
| Q60f_5|SPY|wide | 350 | 6.54 | $2,544 | 9/9 | 100% | 1.0 | 0.049 | yes |
| Q60f_5|QQQ|wide | 532 | 8.82 | $5,211 | 9/9 | 100% | 1.0 | 0.049 | yes |
| Q60f_5|IWM|wide | 646 | 10.5 | $7,535 | 9/9 | 100% | 1.0 | 0.049 | yes |
| Q60f_5|GLD|wide | 743 | 4.56 | $3,765 | 7/9 | 100% | 1.0 | 0.049 | yes |
| Q60f_5|UNG|wide | 578 | 19.52 | $12,539 | 9/9 | 100% | 1.0 | 0.049 | yes |

- Q60f_5|SPY|wide: Climax pair range: stop entry back toward the middle, stop past the end, target the middle; 5-min bars. Average hold 4 min. By year (bps): 2016 74.2, 2017 31.5, 2018 267.0, 2019 135.7, 2020 349.2, 2021 387.0, 2022 601.8, 2023 237.8, 2024 204.9. Passed every check.
- Q60f_5|QQQ|wide: Climax pair range: stop entry back toward the middle, stop past the end, target the middle; 5-min bars. Average hold 3 min. By year (bps): 2016 233.4, 2017 34.8, 2018 367.9, 2019 336.3, 2020 160.6, 2021 855.1, 2022 1629.6, 2023 803.0, 2024 269.0. Passed every check.
- Q60f_5|IWM|wide: Climax pair range: stop entry back toward the middle, stop past the end, target the middle; 5-min bars. Average hold 3 min. By year (bps): 2016 347.8, 2017 623.2, 2018 416.5, 2019 814.2, 2020 726.4, 2021 913.4, 2022 1078.0, 2023 1055.8, 2024 806.0. Passed every check.
- Q60f_5|GLD|wide: Climax pair range: stop entry back toward the middle, stop past the end, target the middle; 5-min bars. Average hold 4 min. By year (bps): 2016 201.5, 2017 -23.2, 2018 -7.0, 2019 293.0, 2020 594.0, 2021 340.5, 2022 561.5, 2023 885.7, 2024 542.5. Passed every check.
- Q60f_5|UNG|wide: Climax pair range: stop entry back toward the middle, stop past the end, target the middle; 5-min bars. Average hold 3 min. By year (bps): 2016 980.7, 2017 694.8, 2018 1511.8, 2019 1462.3, 2020 1110.0, 2021 991.3, 2022 2837.9, 2023 719.5, 2024 977.2. Passed every check.

## What 50 paper trades should look like (10th / 50th / 90th percentile, from history)

| Lead | Win rate | Net bps over 50 trades | Avg win bps | Avg loss bps |
|---|---|---|---|---|
| Q60f_5|SPY|wide | 0.52 / 0.62 / 0.7 | 145.099 / 315.967 / 517.325 | 9.924 / 14.525 / 19.938 | -8.484 / -6.62 / -5.077 |
| Q60f_5|QQQ|wide | 0.5 / 0.58 / 0.66 | 218.993 / 427.097 / 671.507 | 15.692 / 21.032 / 28.448 | -10.688 / -8.659 / -6.838 |
| Q60f_5|IWM|wide | 0.54 / 0.62 / 0.7 | 263.824 / 504.79 / 799.574 | 18.112 / 23.702 / 31.332 | -15.127 / -12.128 / -9.515 |
| Q60f_5|GLD|wide | 0.46 / 0.54 / 0.64 | 76.188 / 221.547 / 388.455 | 9.753 / 13.527 / 18.356 | -8.444 / -6.8 / -5.419 |
| Q60f_5|UNG|wide | 0.52 / 0.62 / 0.7 | 480.345 / 925.224 / 1484.394 | 31.208 / 41.789 / 57.664 | -25.197 / -19.761 / -14.918 |

Next for a passer (Nil, Dec 14): one run on the locked 2025-2026 years; then 3 independent reviewers who don't see each other's work until all are done (one rebuilds it from the written rules alone and must get the same trades, one re-tests it with harsher costs, shuffled order and other years and ETFs, one hunts for look-ahead, leaks and overfitting); then shadow and paper for at least 50 trades, compared with the ranges above, before any talk of real money.
