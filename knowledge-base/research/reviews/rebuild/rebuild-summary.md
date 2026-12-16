# Rebuild summary (climax-range fade, from spec.md)

Design years 2016-2024 only. net bps after cost.

| ETF | trades | total net bps | net bps/trade | win rate |
|---|---|---|---|---|
| SPY | 349 | 2284.5 | 6.55 | 61.3% |
| QQQ | 530 | 4646.6 | 8.77 | 57.9% |
| IWM | 640 | 6712.2 | 10.49 | 61.7% |
| GLD | 740 | 3325.3 | 4.49 | 54.7% |
| UNG | 579 | 11298.3 | 19.51 | 62.3% |

## Total net bps by year

| ETF | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| SPY | 74.2 | 31.5 | 267.0 | 135.7 | 349.2 | 387.0 | 601.8 | 233.1 | 204.9 |
| QQQ | 233.4 | 34.8 | 367.9 | 326.9 | 153.6 | 855.1 | 1598.4 | 807.4 | 269.0 |
| IWM | 346.1 | 632.7 | 387.2 | 790.5 | 726.4 | 913.4 | 1054.0 | 1055.8 | 806.0 |
| GLD | 186.5 | -26.6 | -27.8 | 268.9 | 594.0 | 340.5 | 561.5 | 885.7 | 542.5 |
| UNG | 980.7 | 694.8 | 1511.8 | 1475.1 | 1110.0 | 991.3 | 2837.9 | 719.5 | 977.2 |

## Ambiguities in the spec and the reading chosen

- **Days with fewer than 75 bars**: Dropped from the whole series: their bars feed neither the 20-bar average nor the 'previous bar' of a pair.
- **Missing bars and 'bars 2 to 24 after bar j', 'next bar', 'the bar just before'**: Counted over bars that exist in the series (index), not over clock slots. 'Yesterday's last bar' is the last existing bar of the previous used day.
- **22nd-bar rule**: Applied as a skip (try the next bar), not as the 'stop' of the pair walk; it only bites on the first day of the data.
- **Average range at j-2**: Series bar j-2 (may be yesterday's); the 20-bar window also spans previous days, fewer than 20 only at the very start.
- **Pair test**: Both ranges >= 2 x avg(j-2) (>=, not >); bar j-1 need not itself be 'usable'.
- **Signal window**: Stops at the first bar that is not today's, starts after 14:55, or is the day's last existing bar.
- **Entry bar after a gap**: The next existing bar; no trade if it starts at 15:55.
- **15:55 bar missing**: Exit at the close of the last bar managed (spec does not say).
- **Managing over missing bars**: Only existing bars from the entry bar to 15:50 are checked.
- **Float comparisons**: Prices are not rounded to cents; all tests use plain float >=, <=, == (entry == stop is exact).
- **Win rate**: Share of trades with net_bps > 0 (after cost).
- **Timestamps**: Converted to New York time; bars off the 5-minute grid or outside 09:30-15:55 are dropped; duplicate timestamps keep the first row; a naive timestamp is read as New York time.
- **Year boundaries**: The series runs on across years (Dec 31 bars feed Jan 2), starting with the 2016 file.
