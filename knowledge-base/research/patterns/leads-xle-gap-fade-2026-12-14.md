# Full checks for the stage-1 leads (2026-12-14)

Design years 2016-2024 only; the vault was not read. Thresholds: money in at least 70% of years, beat 95% of 200 random-entry runs, deflated Sharpe at least 0.95, PBO under 0.2. $ a year assumes a $100k position on every trade.

| Lead | Trades | Net bps a trade | $ a year | Years up | Beat random | Deflated Sharpe | PBO | Passed |
|---|---|---|---|---|---|---|---|---|
| C04l_60~ord|XLE|fade | 365 | 13.34 | $5,412 | 7/9 | 100% | 0.162 | 0.564 | no |
| C04l_15~ord|XLE|fade | 365 | 12.02 | $4,875 | 7/9 | 100% | 0.067 | 0.564 | no |
| C04l_60-nomacro~ord|XLE|fade | 355 | 14.92 | $5,884 | 8/9 | 100% | 0.246 | 0.484 | no |
| C04l_15-nomacro~ord|XLE|fade | 355 | 13.41 | $5,290 | 7/9 | 100% | 0.101 | 0.484 | no |

- C04l_60~ord|XLE|fade: Large gap (0.5 ATR or more): gap's way, entered after the first 60-min bar. Average hold 325 min. By year (bps): 2016 830.1, 2017 529.4, 2018 447.0, 2019 -1020.1, 2020 520.0, 2021 -106.4, 2022 2341.0, 2023 184.7, 2024 1144.9. Failed: deflated_sharpe, pbo.
  - Big-news sessions left out (184), shown apart: 78 trades, -4738.8 bps in total. Worst: 2020-03-18 -756.6 bps (Covid crash and lockdowns); 2018-12-26 -637.4 bps (Christmas Eve sell-off and rebound); 2020-03-13 -469.2 bps (Covid crash and lockdowns); 2020-03-09 -434.5 bps (Covid crash and lockdowns); 2020-06-11 -411.9 bps (SPY opened -2.4% from its prior close).
- C04l_15~ord|XLE|fade: Large gap (0.5 ATR or more): gap's way, entered after the first 15-min bar. Average hold 370 min. By year (bps): 2016 800.5, 2017 487.2, 2018 32.0, 2019 -753.9, 2020 901.3, 2021 -459.4, 2022 2015.8, 2023 201.3, 2024 1162.7. Failed: deflated_sharpe, pbo.
  - Big-news sessions left out (184), shown apart: 78 trades, -5737.5 bps in total. Worst: 2020-03-18 -767.9 bps (Covid crash and lockdowns); 2020-03-12 -730.7 bps (Covid crash and lockdowns); 2020-03-24 -581.3 bps (Covid crash and lockdowns); 2018-12-26 -560.2 bps (Christmas Eve sell-off and rebound); 2022-05-09 -504.7 bps (SPY opened -1.5% from its prior close).
- C04l_60-nomacro~ord|XLE|fade: Large gap (0.5 ATR or more): gap's way, entered after the first 60-min bar. Average hold 325 min. By year (bps): 2016 821.2, 2017 653.6, 2018 447.0, 2019 -1020.1, 2020 520.0, 2021 53.7, 2022 2449.3, 2023 271.6, 2024 1099.3. Failed: deflated_sharpe, pbo.
  - Big-news sessions left out (184), shown apart: 77 trades, -4446.7 bps in total. Worst: 2020-03-18 -756.6 bps (Covid crash and lockdowns); 2018-12-26 -637.4 bps (Christmas Eve sell-off and rebound); 2020-03-13 -469.2 bps (Covid crash and lockdowns); 2020-03-09 -434.5 bps (Covid crash and lockdowns); 2020-06-11 -411.9 bps (SPY opened -2.4% from its prior close).
- C04l_15-nomacro~ord|XLE|fade: Large gap (0.5 ATR or more): gap's way, entered after the first 15-min bar. Average hold 370 min. By year (bps): 2016 835.8, 2017 676.4, 2018 9.5, 2019 -753.9, 2020 901.3, 2021 -394.0, 2022 2062.5, 2023 288.2, 2024 1135.3. Failed: deflated_sharpe, pbo.
  - Big-news sessions left out (184), shown apart: 77 trades, -5360.7 bps in total. Worst: 2020-03-18 -767.9 bps (Covid crash and lockdowns); 2020-03-12 -730.7 bps (Covid crash and lockdowns); 2020-03-24 -581.3 bps (Covid crash and lockdowns); 2018-12-26 -560.2 bps (Christmas Eve sell-off and rebound); 2022-05-09 -504.7 bps (SPY opened -1.5% from its prior close).

Next for a passer (Nil, Dec 14): one run on the locked 2025-2026 years; then 3 independent reviewers who don't see each other's work until all are done (one rebuilds it from the written rules alone and must get the same trades, one re-tests it with harsher costs, shuffled order and other years and ETFs, one hunts for look-ahead, leaks and overfitting); then shadow and paper for at least 50 trades, compared with the ranges above, before any talk of real money.
