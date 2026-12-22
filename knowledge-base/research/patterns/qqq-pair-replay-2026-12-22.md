# QQQ pair: live code vs the test (2026-12-22)

Not a new test and not a trial: the QQQ pair's entries from the research test and from the live strategy (strategies/qqq_pair.py) through the backtest engine, on the same QQQ 5-minute bars, design years only. Each backtest year starts fresh, as in the test. The live code holds BH trades with a real stop at the signal bar; the test held them with no stop.

Test: 1844 trades, net $15,225.

## Live code with the signed settings (sit-out filter on)

- Live-code trades: 1728. Same day, entry bar and side as the test: 1662 (90.1% of the test's), by part {'BH': 678, 'NB': 984}.
- In the test only: 182 (by part {'BH': 176, 'NB': 6}); in the live code only: 66.
- Net: $13,177. Exits: {'stop loss': 815, 'flat by the close': 911, 'session end': 2}.
- Test only, examples (day, bar, side, part): ['2016-01-07', 12, 1, 'BH']; ['2016-01-08', 36, 1, 'BH']; ['2016-01-11', 60, 1, 'BH']; ['2016-01-26', 60, -1, 'BH']; ['2016-02-01', 24, 1, 'BH']; ['2016-02-02', 36, -1, 'NB']; ['2016-02-02', 54, -1, 'NB']; ['2016-03-24', 60, 1, 'BH']; ['2016-05-04', 36, 1, 'BH']; ['2016-05-13', 48, -1, 'BH']; ['2016-05-25', 60, -1, 'BH']; ['2016-05-31', 36, -1, 'BH']
- Live only, examples (day, bar, side): ['2016-02-08', 54, -1]; ['2016-02-08', 60, -1]; ['2016-04-26', 60, -1]; ['2016-04-29', 18, -1]; ['2016-04-29', 54, -1]; ['2016-06-30', 36, 1]; ['2016-07-01', 36, -1]; ['2016-09-29', 42, -1]; ['2016-09-29', 54, -1]; ['2017-01-31', 54, -1]; ['2017-02-28', 36, -1]; ['2017-04-05', 36, 1]
- Matched days, sample: 2016-01-12, 2016-12-13, 2018-01-16, 2018-11-28, 2019-11-04, 2020-10-01, 2021-08-30, 2022-06-10, 2023-04-13, 2024-02-29

## Live code with the sit-out filter off (as the test's BH entries were)

- Live-code trades: 1874. Same day, entry bar and side as the test: 1795 (97.3% of the test's), by part {'BH': 813, 'NB': 982}.
- In the test only: 49 (by part {'BH': 41, 'NB': 8}); in the live code only: 79.
- Net: $14,805. Exits: {'stop loss': 871, 'flat by the close': 1000, 'session end': 3}.
- Test only, examples (day, bar, side, part): ['2016-01-07', 12, 1, 'BH']; ['2016-01-08', 36, 1, 'BH']; ['2016-01-11', 60, 1, 'BH']; ['2016-02-02', 36, -1, 'NB']; ['2016-02-02', 54, -1, 'NB']; ['2016-07-14', 36, -1, 'BH']; ['2016-08-12', 36, -1, 'BH']; ['2016-08-23', 36, -1, 'BH']; ['2016-12-20', 24, 1, 'BH']; ['2017-01-03', 24, -1, 'BH']; ['2017-01-10', 48, -1, 'BH']; ['2017-01-27', 48, -1, 'BH']
- Live only, examples (day, bar, side): ['2016-02-02', 30, -1]; ['2016-02-08', 54, -1]; ['2016-02-08', 60, -1]; ['2016-04-26', 60, -1]; ['2016-04-29', 18, -1]; ['2016-04-29', 54, -1]; ['2016-06-30', 36, 1]; ['2016-07-01', 36, -1]; ['2016-07-05', 54, -1]; ['2016-09-29', 42, -1]; ['2016-09-29', 54, -1]; ['2016-11-15', 66, 1]
- Matched days, sample: 2016-01-12, 2016-12-01, 2018-01-17, 2018-11-12, 2019-10-17, 2020-09-16, 2021-08-12, 2022-06-01, 2023-04-06, 2024-02-13

| Year | Live, signed settings | Live, sit-out off | Test |
|---|---|---|---|
| 2016 | -$12 | $167 | $78 |
| 2017 | $372 | $560 | $612 |
| 2018 | $3,187 | $2,653 | $2,703 |
| 2019 | -$256 | -$160 | -$155 |
| 2020 | $1,753 | $2,123 | $2,525 |
| 2021 | $4,192 | $4,261 | $4,324 |
| 2022 | $2,525 | $3,358 | $3,143 |
| 2023 | $1,055 | $1,008 | $770 |
| 2024 | $362 | $834 | $1,225 |
