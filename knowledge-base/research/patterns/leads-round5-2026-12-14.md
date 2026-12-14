# Full checks for the stage-1 leads (2026-12-14)

Design years 2016-2024 only; the vault was not read. Thresholds: money in at least 70% of years, beat 95% of 200 random-entry runs, deflated Sharpe at least 0.95, PBO under 0.2. $ a year assumes a $100k position on every trade.

| Lead | Trades | Net bps a trade | $ a year | Years up | Beat random | Deflated Sharpe | PBO | Passed |
|---|---|---|---|---|---|---|---|---|
| Q61s_5|UNG|fade | 1312 | 10.45 | $15,236 | 8/9 | 100% | 0.094 | 0.183 | no |
| Q65s_5|IWM|fade | 185 | 15.95 | $3,278 | 6/9 | 100% | 0.185 | 0.186 | no |
| Q61s_5~ord|UNG|fade | 1200 | 10.55 | $14,062 | 8/9 | 100% | 0.088 | 0.168 | no |
| Q65s_5~ord|IWM|fade | 173 | 13.63 | $2,619 | 6/9 | 100% | 0.132 | 0.255 | no |

- Q61s_5|UNG|fade: Late climax bar (biggest in a 30-bar run): fade it at its close; hold to 15:55; 5-min bars. Average hold 285 min. By year (bps): 2016 3076.9, 2017 -620.2, 2018 978.5, 2019 1143.3, 2020 2603.9, 2021 1359.8, 2022 1858.4, 2023 1350.0, 2024 1961.8. Failed: deflated_sharpe.
- Q65s_5|IWM|fade: Tight channel then 3 growing bars the other way: that way at the third close; hold to 15:55; 5-min bars. Average hold 223 min. By year (bps): 2016 64.5, 2017 -241.6, 2018 1194.9, 2019 -155.7, 2020 484.2, 2021 1058.1, 2022 441.8, 2023 -79.1, 2024 182.8. Failed: walk_forward, deflated_sharpe.
- Q61s_5~ord|UNG|fade: Late climax bar (biggest in a 30-bar run): fade it at its close; hold to 15:55; 5-min bars. Average hold 284 min. By year (bps): 2016 2729.5, 2017 -818.7, 2018 1804.3, 2019 1121.1, 2020 2159.7, 2021 1171.8, 2022 1321.3, 2023 684.4, 2024 2482.1. Failed: deflated_sharpe.
  - Big-news sessions left out (180), shown apart: 112 trades, 1057.1 bps in total. Worst: 2020-04-16 -775.9 bps (Covid crash and lockdowns); 2020-09-04 -505.3 bps (SPY's prior session range was 4.8x normal); 2020-11-05 -453.2 bps (SPY opened +1.7% from its prior close); 2022-11-15 -453.2 bps (SPY opened +1.5% from its prior close); 2020-09-21 -443.4 bps (SPY opened -1.5% from its prior close).
- Q65s_5~ord|IWM|fade: Tight channel then 3 growing bars the other way: that way at the third close; hold to 15:55; 5-min bars. Average hold 222 min. By year (bps): 2016 21.7, 2017 -241.6, 2018 842.7, 2019 -155.7, 2020 400.3, 2021 1058.1, 2022 333.8, 2023 -79.1, 2024 176.9. Failed: walk_forward, deflated_sharpe, pbo.
  - Big-news sessions left out (180), shown apart: 12 trades, 592.7 bps in total. Worst: 2020-03-19 -226.2 bps (Covid crash and lockdowns); 2020-09-17 -25.3 bps (SPY opened -1.5% from its prior close); 2018-02-06 -5.2 bps (volatility blow-up (VIX funds)); 2024-08-02 5.9 bps (SPY's prior session range was 2.9x normal); 2020-04-28 9.2 bps (Covid crash and lockdowns).

Next for a passer (Nil, Dec 14): one run on the locked 2025-2026 years; then 3 independent reviewers who don't see each other's work until all are done (one rebuilds it from the written rules alone and must get the same trades, one re-tests it with harsher costs, shuffled order and other years and ETFs, one hunts for look-ahead, leaks and overfitting); then shadow and paper for at least 50 trades, compared with the ranges above, before any talk of real money.
