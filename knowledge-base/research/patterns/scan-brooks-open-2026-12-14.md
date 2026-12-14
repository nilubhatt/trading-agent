# Chart-only pattern scan (stage 1), run 2026-12-14T1847Z

Design years only: 2016-01-04 to 2024-12-31. The vault (2025 onward) was not read.
Tests in this run: 72; tests counted for the luck check: 1480.
Returns are per trade in basis points, no stops, entered at the open of the bar after the signal and closed at 15:55 unless the rule says otherwise; spread is taken off. Brooks full-form tests (ids with f_) use his stop entry, stop and 2x target, and count each day's trades as one result.

## Verdict

1 test(s) met every rule and go on to become strategies for the lab ladder:

| Test | ETF | Way | Trades | Net bps/trade | t | q | Halves (t) | Years same way |
|---|---|---|---|---|---|---|---|---|
| O2f_5 | UNG | follow | 317 | 19.7 | 3.73 | 0.002 | 1.8 / 3.3 | 6/9 |

## By timeframe

| Bars | Tests | q under 0.05 | Candidates | Best (t) |
|---|---|---|---|---|
| 5 min | 72 | 5 | 1 | O3f_5 XLE (-5.77) |

## Strongest 25 results (candidate or not)

| Test | ETF | Way | Trades | Gross bps | Net bps | t | q | Halves (t) | Years | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| O3f_5 | XLE | follow | 1124 | -6.3 | -14.4 | -5.77 | 0.000 | -4.9 / -3.3 | 0/9 | -14.4 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| O1f_5 | XLF | follow | 1766 | -5.9 | -9.8 | -3.86 | 0.001 | -2.9 / -2.6 | 0/9 | -9.8 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| O2f_5 | UNG | follow | 317 | 21.8 | 19.7 | 3.73 | 0.002 | 1.8 / 3.3 | 6/9 | candidate |
| O3f_5 | XLK | follow | 982 | -2.6 | -10.0 | -2.89 | 0.035 | -1.8 / -2.4 | 2/9 | -10.0 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 2/9 years |
| O1f_5 | XLE | follow | 1727 | -6.0 | -14.3 | -2.88 | 0.035 | -1.2 / -3.1 | 1/9 | -14.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 1/9 years |
| O3f_5 | XLF | follow | 1031 | -2.8 | -6.6 | -2.65 | 0.066 | -1.7 / -2.2 | 2/9 | q 0.07 (could be luck); -6.6 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 2/9 years |
| O5s_5 | XLK | fade | 54 | -43.9 | 37.2 | -2.57 | 0.082 | -2.3 / -1.4 | 2/2 | only 54 trades; q 0.08 (could be luck) |
| O3f_5 | UNG | follow | 429 | -5.5 | -7.7 | -2.20 | 0.182 | -1.8 / -1.4 | 3/9 | q 0.18 (could be luck); -7.7 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 3/9 years |
| O2s_5 | UNG | follow | 317 | 15.8 | 13.6 | 2.19 | 0.183 | -0.1 / 2.8 | 7/9 | q 0.18 (could be luck); weak or reversed in 2016-2020 |
| O3f_5 | IWM | follow | 1075 | -1.5 | -2.2 | -1.83 | 0.334 | -1.7 / -0.8 | 3/9 | q 0.33 (could be luck); -2.2 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 3/9 years |
| O3f_5 | QQQ | follow | 952 | -1.4 | -1.9 | -1.81 | 0.343 | -0.6 / -2.1 | 1/9 | q 0.34 (could be luck); -1.9 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 1/9 years |
| O3s_5 | XLF | follow | 1110 | 4.8 | 1.1 | 1.80 | 0.348 | 1.3 / 1.2 | 6/9 | q 0.35 (could be luck); 1.1 bps a trade after spread |
| O3s_5 | XLK | fade | 1049 | -5.2 | -2.2 | -1.73 | 0.381 | 0.1 / -2.4 | 7/9 | q 0.38 (could be luck); -2.2 bps a trade after spread; weak or reversed in 2016-2020 |
| O3f_5 | SPY | follow | 725 | -1.1 | -1.5 | -1.58 | 0.469 | -1.1 / -1.2 | 2/9 | q 0.47 (could be luck); -1.5 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 2/9 years |
| O1f_5 | QQQ | follow | 1972 | 2.3 | 1.8 | 1.50 | 0.510 | -0.0 / 2.2 | 4/9 | q 0.51 (could be luck); 1.8 bps a trade after spread; weak or reversed in 2016-2020; same direction in 4/9 years |
| O4s_5 | XLF | fade | 210 | -10.9 | 7.1 | -1.46 | 0.535 | -1.3 / -0.7 | 8/9 | q 0.54 (could be luck); weak or reversed in 2021-2024 |
| O4f_5 | XLF | follow | 210 | -8.5 | -12.3 | -1.44 | 0.552 | -1.3 / -0.7 | 1/9 | q 0.55 (could be luck); -12.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 1/9 years |
| O3s_5 | IWM | fade | 1123 | -4.3 | 3.6 | -1.39 | 0.582 | -1.0 / -0.9 | 6/9 | q 0.58 (could be luck); weak or reversed in 2021-2024 |
| O4s_5 | IWM | follow | 238 | 9.2 | 8.5 | 1.38 | 0.583 | 1.0 / 0.9 | 6/9 | q 0.58 (could be luck); weak or reversed in 2021-2024 |
| O3s_5 | SPY | follow | 749 | 4.2 | 3.8 | 1.36 | 0.593 | 1.7 / 0.3 | 5/9 | q 0.59 (could be luck); weak or reversed in 2021-2024; same direction in 5/9 years |
| O1s_5 | QQQ | follow | 1972 | 2.3 | 1.8 | 1.30 | 0.628 | -0.1 / 2.0 | 5/9 | q 0.63 (could be luck); 1.8 bps a trade after spread; weak or reversed in 2016-2020; same direction in 5/9 years |
| O2f_5 | XLF | follow | 103 | -8.8 | -12.5 | -1.23 | 0.676 | -0.8 / -0.9 | 2/5 | q 0.68 (could be luck); -12.5 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 2/5 years |
| O1s_5 | XLE | fade | 1727 | -2.6 | -5.7 | -1.22 | 0.679 | 0.2 / -2.2 | 5/9 | q 0.68 (could be luck); -5.7 bps a trade after spread; weak or reversed in 2016-2020; same direction in 5/9 years |
| O4s_5 | XLE | fade | 209 | -12.0 | 3.4 | -1.17 | 0.696 | -1.0 / -0.6 | 6/9 | q 0.70 (could be luck); weak or reversed in 2016-2020; weak or reversed in 2021-2024 |
| O1s_5 | XLK | follow | 1862 | 2.1 | -5.1 | 1.09 | 0.740 | -0.2 / 1.8 | 5/9 | q 0.74 (could be luck); -5.1 bps a trade after spread; weak or reversed in 2016-2020; same direction in 5/9 years |

## The rules tested

- **O1s_5**: After 11:00, break of the first 90 minutes' range: its way, hold to 15:55; 5-min bars (Al Brooks, trading the open videos).
- **O1f_5**: Break of the 18-bar range: stop order, stop at the other end, measured-move target; 5-min bars (Al Brooks, trading the open videos).
- **O2s_5**: 18-bar breakout fails and the other side breaks: that way, hold to 15:55; 5-min bars (Al Brooks, trading the open videos).
- **O2f_5**: Failed 18-bar breakout, other side: stop beyond the day's extreme, measured-move target; 5-min bars (Al Brooks, trading the open videos).
- **O3s_5**: Strong first 30 minutes: fade it from 10:00, hold to 15:55; 5-min bars (Al Brooks, trading the open videos).
- **O3f_5**: Strong first 30 minutes: fade it from 10:00, stop beyond its extreme, target the open; 5-min bars (Al Brooks, trading the open videos).
- **O4s_5**: Three strong trend bars in a row in the first 30 minutes: their way, hold to 15:55; 5-min bars (Al Brooks, trading the open videos).
- **O4f_5**: Three strong trend bars: their way, stop beyond the day's extreme so far, 2x target; 5-min bars (Al Brooks, trading the open videos).
- **O5s_5**: Four bull (bear) days in a row: buy (sell) an early move against them at 10:00; 5-min bars (Al Brooks, trading the open videos).

## Event tags available

- cpi: not fetched yet
- jobs: not fetched yet
- earnings: 792 8-K item 2.02 filings from SEC EDGAR
- insider: 0 filing days from SEC insider transaction data sets
- Counts by tag (design years): baker_hughes 366, earnings_banks 7, earnings_banks_intraday 122, earnings_energy 5, earnings_energy_intraday 43, earnings_mega_tech 228, earnings_mega_tech_intraday 28, eia_gas 385, fomc 71, fomc_next_day 71, fomc_unscheduled 1, month_end 107, month_start 321, opex 106, quad_witching 36

