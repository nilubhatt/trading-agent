# Full checks for the stage-1 leads (2026-12-14)

Design years 2016-2024 only; the vault was not read. Thresholds: money in at least 70% of years, beat 95% of 200 random-entry runs, deflated Sharpe at least 0.95, PBO under 0.2. $ a year assumes a $100k position on every trade.

| Lead | Trades | Net bps a trade | $ a year | Years up | Beat random | Deflated Sharpe | PBO | Passed |
|---|---|---|---|---|---|---|---|---|
| Q60f_5~ord|GLD | 697 | 4.28 | $3,314 | 7/9 | 100% | 1.0 | 0.407 | no |
| Q60f_5~ord|IWM | 600 | 9.74 | $6,495 | 9/9 | 100% | 1.0 | 0.668 | no |
| Q60f_5~ord|UNG | 533 | 19.5 | $11,547 | 9/9 | 100% | 1.0 | 0.779 | no |
| Q60f_5~ord|QQQ | 453 | 8.05 | $4,051 | 8/9 | 100% | 1.0 | 0.916 | no |
| Q60f_5~ord|SPY | 323 | 5.28 | $1,896 | 9/9 | 100% | 0.997 | 0.981 | no |

- Q60f_5~ord|GLD: Climax pair range: stop entry back toward the middle, stop past the end, target the middle; 5-min bars. Average hold 4 min. By year (bps): 2016 222.1, 2017 -23.2, 2018 -11.5, 2019 303.6, 2020 400.8, 2021 340.5, 2022 338.1, 2023 858.4, 2024 553.7. Failed: pbo.
  - Big-news sessions left out (180), shown apart: 46 trades, 406.1 bps in total. Worst: 2020-03-18 -33.9 bps (Covid crash and lockdowns); 2024-08-05 -21.3 bps (yen carry-trade unwind); 2022-10-14 -17.6 bps (SPY's prior session range was 2.7x normal); 2020-09-21 -17.2 bps (SPY opened -1.5% from its prior close); 2016-11-09 -17.1 bps (US election result).
- Q60f_5~ord|IWM: Climax pair range: stop entry back toward the middle, stop past the end, target the middle; 5-min bars. Average hold 3 min. By year (bps): 2016 328.8, 2017 604.4, 2018 398.0, 2019 814.2, 2020 252.4, 2021 917.6, 2022 687.8, 2023 1034.7, 2024 807.7. Failed: pbo.
  - Big-news sessions left out (180), shown apart: 46 trades, 935.6 bps in total. Worst: 2020-04-15 -45.8 bps (Covid crash and lockdowns); 2020-04-07 -32.2 bps (Covid crash and lockdowns); 2022-11-15 -30.7 bps (SPY opened +1.5% from its prior close); 2022-11-04 -26.1 bps (SPY opened +1.6% from its prior close); 2022-10-17 -22.6 bps (SPY opened +1.8% from its prior close).
- Q60f_5~ord|UNG: Climax pair range: stop entry back toward the middle, stop past the end, target the middle; 5-min bars. Average hold 3 min. By year (bps): 2016 1018.2, 2017 680.2, 2018 1458.4, 2019 1469.0, 2020 618.6, 2021 978.6, 2022 2451.5, 2023 719.5, 2024 998.4. Failed: pbo.
  - Big-news sessions left out (180), shown apart: 45 trades, 893.0 bps in total. Worst: 2020-10-02 -69.0 bps (SPY opened -1.6% from its prior close); 2020-04-21 -60.3 bps (Covid crash and lockdowns); 2020-04-01 -57.4 bps (Covid crash and lockdowns); 2016-09-12 -37.5 bps (SPY's prior session range was 3.3x normal); 2022-10-17 -34.8 bps (SPY opened +1.8% from its prior close).
- Q60f_5~ord|QQQ: Climax pair range: stop entry back toward the middle, stop past the end, target the middle; 5-min bars. Average hold 3 min. By year (bps): 2016 135.4, 2017 -34.8, 2018 255.8, 2019 280.8, 2020 175.4, 2021 828.6, 2022 1034.5, 2023 751.3, 2024 218.8. Failed: pbo.
  - Big-news sessions left out (391), shown apart: 79 trades, 1044.0 bps in total. Worst: 2022-02-24 -32.5 bps (Russia invades Ukraine); 2022-12-09 -31.9 bps (big report day: AVGO); 2024-11-21 -30.0 bps (big report day: NVDA); 2023-09-01 -19.1 bps (big report day: AVGO); 2022-07-21 -19.0 bps (big report day: TSLA).
- Q60f_5~ord|SPY: Climax pair range: stop entry back toward the middle, stop past the end, target the middle; 5-min bars. Average hold 4 min. By year (bps): 2016 82.8, 2017 31.5, 2018 204.5, 2019 143.8, 2020 160.5, 2021 399.5, 2022 237.7, 2023 237.8, 2024 208.4. Failed: pbo.
  - Big-news sessions left out (180), shown apart: 27 trades, 582.7 bps in total. Worst: 2016-11-09 -14.2 bps (US election result); 2020-04-23 -13.6 bps (Covid crash and lockdowns); 2021-11-29 -12.5 bps (SPY opened +1.6% from its prior close); 2016-02-11 -9.7 bps (SPY opened -1.6% from its prior close); 2019-05-06 -8.1 bps (SPY opened -1.6% from its prior close).

Next for a passer (Nil, Dec 14): one run on the locked 2025-2026 years; then 3 independent reviewers who don't see each other's work until all are done (one rebuilds it from the written rules alone and must get the same trades, one re-tests it with harsher costs, shuffled order and other years and ETFs, one hunts for look-ahead, leaks and overfitting); then shadow and paper for at least 50 trades, compared with the ranges above, before any talk of real money.
