# Full checks for the stage-1 leads (2026-12-14)

Design years 2016-2024 only; the vault was not read. Thresholds: money in at least 70% of years, beat 95% of 200 random-entry runs, deflated Sharpe at least 0.95, PBO under 0.2. $ a year assumes a $100k position on every trade.

| Lead | Trades | Net bps a trade | $ a year | Years up | Beat random | Deflated Sharpe | PBO | Passed |
|---|---|---|---|---|---|---|---|---|
| B9as_60~ord|QQQ | 922 | 7.3 | $7,479 | 8/9 | 100% | 0.338 | 0.006 | no |
| B6uf_15~ord|UNG | 494 | 10.33 | $5,672 | 8/9 | 100% | 0.126 | 0.238 | no |
| B4lls_60~ord|QQQ | 406 | 9.58 | $4,320 | 9/9 | 100% | 0.168 | 0.266 | no |
| B9af_60~ord|QQQ | 826 | 4.46 | $4,096 | 8/9 | 100% | 0.111 | 0.006 | no |
| B4s_60~ord|QQQ | 702 | 6.81 | $5,315 | 7/9 | 100% | 0.134 | 0.154 | no |

- B9as_60~ord|QQQ: Confluence: exactly one of wedge, micro double, double, expanding triangle; 60-min bars; scan form (enter next bar, hold to 15:55). Average hold 245 min. By year (bps): 2016 -101.8, 2017 317.7, 2018 837.6, 2019 354.4, 2020 1541.9, 2021 1260.8, 2022 1107.9, 2023 618.8, 2024 793.7. Failed: deflated_sharpe.
  - Big-news sessions left out (391), shown apart: 205 trades, 3526.1 bps in total. Worst: 2020-03-10 -442.0 bps (Covid crash and lockdowns); 2018-02-05 -425.5 bps (volatility blow-up (VIX funds)); 2022-04-28 -293.7 bps (big report day: META); 2022-01-21 -268.9 bps (SPY's prior session range was 2.6x normal); 2020-03-26 -260.3 bps (Covid crash and lockdowns).
- B6uf_15~ord|UNG: Contracting triangle, upside breakout only; 15-min bars; Brooks's stop entry, stop, 2x target. Average hold 78 min. By year (bps): 2016 367.3, 2017 -72.5, 2018 1072.9, 2019 205.0, 2020 278.1, 2021 170.7, 2022 1411.7, 2023 685.0, 2024 986.4. Failed: deflated_sharpe, pbo.
  - Big-news sessions left out (180), shown apart: 47 trades, 162.7 bps in total. Worst: 2020-03-03 -157.2 bps (Covid crash and lockdowns); 2023-03-16 -134.2 bps (Silicon Valley Bank and bank failures); 2020-04-28 -116.2 bps (Covid crash and lockdowns); 2020-05-26 -102.6 bps (SPY opened +2.2% from its prior close); 2020-03-24 -101.1 bps (Covid crash and lockdowns).
- B4lls_60~ord|QQQ: Double bottom with a lower low (top with a higher high); 60-min bars; scan form (enter next bar, hold to 15:55). Average hold 239 min. By year (bps): 2016 128.6, 2017 51.6, 2018 515.1, 2019 156.3, 2020 626.6, 2021 590.6, 2022 1205.1, 2023 339.8, 2024 274.0. Failed: deflated_sharpe, pbo.
  - Big-news sessions left out (391), shown apart: 92 trades, 666.1 bps in total. Worst: 2020-03-10 -442.0 bps (Covid crash and lockdowns); 2022-04-28 -293.7 bps (big report day: META); 2020-03-26 -260.3 bps (Covid crash and lockdowns); 2020-09-08 -257.3 bps (SPY's prior session range was 3.8x normal); 2022-02-03 -235.9 bps (big report day: META).
- B9af_60~ord|QQQ: Confluence: exactly one of wedge, micro double, double, expanding triangle; 60-min bars; Brooks's stop entry, stop, 2x target. Average hold 160 min. By year (bps): 2016 -107.9, 2017 94.1, 2018 170.7, 2019 347.6, 2020 629.8, 2021 708.4, 2022 1087.8, 2023 198.5, 2024 557.3. Failed: deflated_sharpe.
  - Big-news sessions left out (391), shown apart: 183 trades, 2860.7 bps in total. Worst: 2020-03-10 -280.7 bps (Covid crash and lockdowns); 2020-03-24 -183.0 bps (Covid crash and lockdowns); 2022-03-08 -182.8 bps (Russia invades Ukraine); 2022-07-28 -162.6 bps (big report day: META); 2020-03-13 -155.3 bps (Covid crash and lockdowns).
- B4s_60~ord|QQQ: Double bottom or top (higher or lower second test) then a good signal bar; 60-min bars; scan form (enter next bar, hold to 15:55). Average hold 251 min. By year (bps): 2016 29.7, 2017 -101.6, 2018 257.9, 2019 -106.8, 2020 1377.0, 2021 753.3, 2022 967.0, 2023 969.5, 2024 637.8. Failed: deflated_sharpe.
  - Big-news sessions left out (391), shown apart: 142 trades, 2428.6 bps in total. Worst: 2020-03-10 -442.0 bps (Covid crash and lockdowns); 2022-04-28 -293.7 bps (big report day: META); 2020-03-26 -260.3 bps (Covid crash and lockdowns); 2020-09-08 -257.3 bps (SPY's prior session range was 3.8x normal); 2022-02-03 -235.9 bps (big report day: META).

Next for a passer (Nil, Dec 14): one run on the locked 2025-2026 years; then 3 independent reviewers who don't see each other's work until all are done (one rebuilds it from the written rules alone and must get the same trades, one re-tests it with harsher costs, shuffled order and other years and ETFs, one hunts for look-ahead, leaks and overfitting); then shadow and paper for at least 50 trades, compared with the ranges above, before any talk of real money.
