# Full checks for the stage-1 leads (2026-12-14)

Design years 2016-2024 only; the vault was not read. Thresholds: money in at least 70% of years, beat 95% of 200 random-entry runs, deflated Sharpe at least 0.95, PBO under 0.2. $ a year assumes a $100k position on every trade.

| Lead | Trades | Net bps a trade | $ a year | Years up | Beat random | Deflated Sharpe | PBO | Passed |
|---|---|---|---|---|---|---|---|---|
| B9as_60|QQQ | 1127 | 9.1 | $11,397 | 8/9 | 100% | 0.637 | 0.013 | no |
| B9as_60|XLK | 1133 | 2.62 | $3,301 | 6/9 | 100% | 0.01 | 0.0 | no |
| B9af_60|QQQ | 1009 | 6.49 | $7,274 | 8/9 | 100% | 0.467 | 0.013 | no |
| B4s_60|QQQ | 844 | 8.55 | $8,014 | 8/9 | 100% | 0.341 | 0.12 | no |
| B4s_60|XLK | 812 | 2.01 | $1,817 | 6/9 | 100% | 0.003 | 0.001 | no |
| B6uf_15|UNG | 541 | 9.74 | $5,852 | 8/9 | 100% | 0.158 | 0.146 | no |
| O2f_5|UNG | 317 | 19.73 | $6,948 | 6/9 | 100% | 0.487 | 0.272 | no |

- B9as_60|QQQ: Confluence: exactly one of wedge, micro double, double, expanding triangle; 60-min bars; scan form (enter next bar, hold to 15:55). Average hold 246 min. By year (bps): 2016 -60.4, 2017 356.1, 2018 1056.0, 2019 1080.4, 2020 2403.4, 2021 1228.3, 2022 2000.8, 2023 865.3, 2024 1327.2. Failed: deflated_sharpe.
- B9as_60|XLK: Confluence: exactly one of wedge, micro double, double, expanding triangle; 60-min bars; scan form (enter next bar, hold to 15:55). Average hold 243 min. By year (bps): 2016 -648.0, 2017 -1218.9, 2018 192.0, 2019 -1033.5, 2020 2135.1, 2021 1569.7, 2022 959.1, 2023 184.4, 2024 830.6. Failed: walk_forward, deflated_sharpe.
- B9af_60|QQQ: Confluence: exactly one of wedge, micro double, double, expanding triangle; 60-min bars; Brooks's stop entry, stop, 2x target. Average hold 163 min. By year (bps): 2016 -220.5, 2017 107.7, 2018 837.4, 2019 509.5, 2020 1022.2, 2021 725.5, 2022 2179.4, 2023 490.1, 2024 895.4. Failed: deflated_sharpe.
- B4s_60|QQQ: Double bottom or top (higher or lower second test) then a good signal bar; 60-min bars; scan form (enter next bar, hold to 15:55). Average hold 251 min. By year (bps): 2016 22.7, 2017 -207.1, 2018 732.6, 2019 652.4, 2020 1989.3, 2021 583.2, 2022 1661.4, 2023 817.1, 2024 960.9. Failed: deflated_sharpe.
- B4s_60|XLK: Double bottom or top (higher or lower second test) then a good signal bar; 60-min bars; scan form (enter next bar, hold to 15:55). Average hold 250 min. By year (bps): 2016 -638.9, 2017 -1025.1, 2018 275.2, 2019 -633.9, 2020 1519.2, 2021 329.6, 2022 521.8, 2023 867.5, 2024 420.3. Failed: walk_forward, deflated_sharpe.
- B6uf_15|UNG: Contracting triangle, upside breakout only; 15-min bars; Brooks's stop entry, stop, 2x target. Average hold 76 min. By year (bps): 2016 348.7, 2017 -117.1, 2018 1050.1, 2019 69.4, 2020 532.0, 2021 113.1, 2022 1598.5, 2023 548.5, 2024 1124.1. Failed: deflated_sharpe.
- O2f_5|UNG: Failed 18-bar breakout, other side: stop beyond the day's extreme, measured-move target; 5-min bars. Average hold 115 min. By year (bps): 2016 650.9, 2017 -133.0, 2018 -82.3, 2019 1161.0, 2020 80.6, 2021 1189.2, 2022 2970.5, 2023 1290.7, 2024 -874.2. Failed: walk_forward, deflated_sharpe, pbo.

Next for a passer (Nil, Dec 14): one run on the locked 2025-2026 years; then 3 independent reviewers who don't see each other's work until all are done (one rebuilds it from the written rules alone and must get the same trades, one re-tests it with harsher costs, shuffled order and other years and ETFs, one hunts for look-ahead, leaks and overfitting); then shadow and paper for at least 50 trades, compared with the ranges above, before any talk of real money.
