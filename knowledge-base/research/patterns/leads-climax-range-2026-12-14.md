# Full checks for the stage-1 leads (2026-12-14)

Design years 2016-2024 only; the vault was not read. Thresholds: money in at least 70% of years, beat 95% of 200 random-entry runs, deflated Sharpe at least 0.95, PBO under 0.2. $ a year assumes a $100k position on every trade.

| Lead | Trades | Net bps a trade | $ a year | Years up | Beat random | Deflated Sharpe | PBO | Passed |
|---|---|---|---|---|---|---|---|---|
| Q60f_5|GLD | 743 | 4.56 | $3,765 | 7/9 | 100% | 1.0 | 0.364 | no |
| Q60f_5|IWM | 646 | 10.5 | $7,535 | 9/9 | 100% | 1.0 | 0.962 | no |
| Q60f_5|UNG | 578 | 19.52 | $12,539 | 9/9 | 100% | 1.0 | 0.679 | no |
| Q60f_5|QQQ | 532 | 8.82 | $5,211 | 9/9 | 100% | 1.0 | 0.77 | no |
| Q60f_5|SPY | 350 | 6.54 | $2,544 | 9/9 | 100% | 1.0 | 0.897 | no |
| Q60r_5|IWM | 801 | 8.42 | $7,492 | 9/9 | 100% | 1.0 | 0.962 | no |

- Q60f_5|GLD: Climax pair range: stop entry back toward the middle, stop past the end, target the middle; 5-min bars. Average hold 4 min. By year (bps): 2016 201.5, 2017 -23.2, 2018 -7.0, 2019 293.0, 2020 594.0, 2021 340.5, 2022 561.5, 2023 885.7, 2024 542.5. Failed: pbo.
- Q60f_5|IWM: Climax pair range: stop entry back toward the middle, stop past the end, target the middle; 5-min bars. Average hold 3 min. By year (bps): 2016 347.8, 2017 623.2, 2018 416.5, 2019 814.2, 2020 726.4, 2021 913.4, 2022 1078.0, 2023 1055.8, 2024 806.0. Failed: pbo.
- Q60f_5|UNG: Climax pair range: stop entry back toward the middle, stop past the end, target the middle; 5-min bars. Average hold 3 min. By year (bps): 2016 980.7, 2017 694.8, 2018 1511.8, 2019 1462.3, 2020 1110.0, 2021 991.3, 2022 2837.9, 2023 719.5, 2024 977.2. Failed: pbo.
- Q60f_5|QQQ: Climax pair range: stop entry back toward the middle, stop past the end, target the middle; 5-min bars. Average hold 3 min. By year (bps): 2016 233.4, 2017 34.8, 2018 367.9, 2019 336.3, 2020 160.6, 2021 855.1, 2022 1629.6, 2023 803.0, 2024 269.0. Failed: pbo.
- Q60f_5|SPY: Climax pair range: stop entry back toward the middle, stop past the end, target the middle; 5-min bars. Average hold 4 min. By year (bps): 2016 74.2, 2017 31.5, 2018 267.0, 2019 135.7, 2020 349.2, 2021 387.0, 2022 601.8, 2023 237.8, 2024 204.9. Failed: pbo.
- Q60r_5|IWM: Climax pair range: stop entry back toward the middle, stop past the end, 2x target; 5-min bars. Average hold 23 min. By year (bps): 2016 378.9, 2017 517.0, 2018 365.5, 2019 1004.5, 2020 721.7, 2021 454.4, 2022 769.5, 2023 1260.4, 2024 1271.2. Failed: pbo.

Next for a passer (Nil, Dec 14): one run on the locked 2025-2026 years; then 3 independent reviewers who don't see each other's work until all are done (one rebuilds it from the written rules alone and must get the same trades, one re-tests it with harsher costs, shuffled order and other years and ETFs, one hunts for look-ahead, leaks and overfitting); then shadow and paper for at least 50 trades, compared with the ranges above, before any talk of real money.
