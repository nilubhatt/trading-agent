# Chart-only pattern scan (stage 1), run 2026-12-14T2016Z

Design years only: 2016-01-04 to 2024-12-31. The vault (2025 onward) was not read.
Tests in this run: 544; tests counted for the luck check: 3077.
Returns are per trade in basis points, no stops, entered at the open of the bar after the signal and closed at 15:55 unless the rule says otherwise; spread is taken off. Brooks full-form tests (ids with f_) use his stop entry, stop and 2x target, and count each day's trades as one result.

**Ordinary sessions only** (Nil, Dec 14): big-news sessions (news-shock windows, SPY price shocks known by the open, big report days for the ETF's largest holdings; rule in src/trading_agent/research/ordinary.py, written before any results) are left out. Sessions left out: GLD 180, IWM 180, QQQ 391, SPY 180, UNG 180, XLE 184, XLF 186, XLK 391.

## Verdict

4 test(s) met every rule and go on to become strategies for the lab ladder:

| Test | ETF | Way | Trades | Net bps/trade | t | q | Halves (t) | Years same way |
|---|---|---|---|---|---|---|---|---|
| C04l_60-nomacro~ord | XLE | fade | 355 | 14.9 | -4.43 | 0.000 | -2.5 / -3.7 | 8/9 |
| C04l_60~ord | XLE | fade | 365 | 13.3 | -4.13 | 0.000 | -2.4 / -3.4 | 8/9 |
| C04l_15-nomacro~ord | XLE | fade | 355 | 13.4 | -3.67 | 0.002 | -2.3 / -2.9 | 8/9 |
| C04l_15~ord | XLE | fade | 365 | 12.0 | -3.45 | 0.004 | -2.2 / -2.7 | 8/9 |

## By timeframe

| Bars | Tests | q under 0.05 | Candidates | Best (t) |
|---|---|---|---|---|
| 5 min | 128 | 0 | 0 | C04l_5-nomacro~ord XLE (-2.18) |
| 15 min | 128 | 2 | 2 | C04l_15-nomacro~ord XLE (-3.67) |
| 60 min | 96 | 2 | 2 | C04l_60-nomacro~ord XLE (-4.43) |
| other min | 192 | 1 | 0 | C01a-nomacro~ord XLE (-3.22) |

## Strongest 25 results (candidate or not)

| Test | ETF | Way | Trades | Gross bps | Net bps | t | q | Halves (t) | Years | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| C04l_60-nomacro~ord | XLE | fade | 355 | -22.8 | 14.9 | -4.43 | 0.000 | -2.5 / -3.7 | 8/9 | candidate |
| C04l_60~ord | XLE | fade | 365 | -21.2 | 13.3 | -4.13 | 0.000 | -2.4 / -3.4 | 8/9 | candidate |
| C04l_15-nomacro~ord | XLE | fade | 355 | -21.3 | 13.4 | -3.67 | 0.002 | -2.3 / -2.9 | 8/9 | candidate |
| C04l_15~ord | XLE | fade | 365 | -19.9 | 12.0 | -3.45 | 0.004 | -2.2 / -2.7 | 8/9 | candidate |
| C01a-nomacro~ord | XLE | fade | 1958 | -1.9 | -6.2 | -3.22 | 0.008 | -1.7 / -2.9 | 6/9 | -6.2 bps a trade after spread |
| C02_60-nomacro~ord | SPY | follow | 1434 | 3.2 | 2.8 | 2.44 | 0.079 | 1.6 / 1.9 | 6/9 | q 0.08 (could be luck) |
| C07_15-nomacro~ord | QQQ | follow | 1489 | 4.6 | 4.1 | 2.36 | 0.095 | 0.8 / 2.6 | 7/9 | q 0.10 (could be luck); weak or reversed in 2016-2020 |
| C10a~ord | XLF | fade | 468 | -4.8 | 0.9 | -2.35 | 0.098 | -1.9 / -1.4 | 7/9 | q 0.10 (could be luck); 0.9 bps a trade after spread |
| C01b-nomacro~ord | GLD | follow | 1975 | 0.4 | -2.3 | 2.32 | 0.104 | 1.4 / 2.1 | 7/9 | q 0.10 (could be luck); -2.3 bps a trade after spread |
| C13~ord | QQQ | follow | 1853 | 1.8 | 1.3 | 2.29 | 0.114 | 0.6 / 2.5 | 5/9 | q 0.11 (could be luck); 1.3 bps a trade after spread; weak or reversed in 2016-2020; same direction in 5/9 years |
| C01a~ord | XLE | fade | 2024 | -1.3 | -6.7 | -2.28 | 0.115 | -1.2 / -2.0 | 5/9 | q 0.11 (could be luck); -6.7 bps a trade after spread; same direction in 5/9 years |
| C13-nomacro~ord | IWM | follow | 1997 | 1.7 | 1.0 | 2.26 | 0.120 | 1.8 / 1.4 | 7/9 | q 0.12 (could be luck); 1.0 bps a trade after spread |
| C13-nomacro~ord | QQQ | follow | 1804 | 1.7 | 1.2 | 2.19 | 0.137 | 0.7 / 2.4 | 5/9 | q 0.14 (could be luck); 1.2 bps a trade after spread; weak or reversed in 2016-2020; same direction in 5/9 years |
| C01b~ord | GLD | follow | 2043 | 0.4 | -2.3 | 2.19 | 0.137 | 1.6 / 1.6 | 7/9 | q 0.14 (could be luck); -2.3 bps a trade after spread |
| C04l_5-nomacro~ord | XLE | fade | 355 | -13.7 | 5.8 | -2.18 | 0.142 | -1.3 / -1.8 | 6/9 | q 0.14 (could be luck) |
| C15_15~ord | IWM | fade | 464 | -8.1 | 7.4 | -2.17 | 0.143 | -1.6 / -1.4 | 7/9 | q 0.14 (could be luck) |
| C13-nomacro~ord | XLK | follow | 1781 | 1.7 | -5.6 | 2.16 | 0.147 | 0.7 / 2.3 | 5/9 | q 0.15 (could be luck); -5.6 bps a trade after spread; weak or reversed in 2016-2020; same direction in 5/9 years |
| C13~ord | XLK | follow | 1830 | 1.7 | -5.5 | 2.15 | 0.148 | 0.6 / 2.3 | 5/9 | q 0.15 (could be luck); -5.5 bps a trade after spread; weak or reversed in 2016-2020; same direction in 5/9 years |
| C07_15~ord | QQQ | follow | 1530 | 4.2 | 3.7 | 2.13 | 0.153 | 0.6 / 2.4 | 7/9 | q 0.15 (could be luck); weak or reversed in 2016-2020 |
| C15_15-nomacro~ord | IWM | fade | 451 | -7.9 | 7.3 | -2.12 | 0.157 | -1.7 / -1.3 | 7/9 | q 0.16 (could be luck) |
| C06_60-nomacro~ord | XLE | fade | 1358 | -5.1 | -2.9 | -2.11 | 0.159 | -0.7 / -2.4 | 7/9 | q 0.16 (could be luck); -2.9 bps a trade after spread; weak or reversed in 2016-2020 |
| C09-nomacro~ord | XLK | follow | 267 | 9.5 | 1.9 | 2.10 | 0.163 | 1.9 / 1.2 | 9/9 | q 0.16 (could be luck); 1.9 bps a trade after spread |
| C10a-nomacro~ord | QQQ | follow | 419 | 4.6 | 4.1 | 2.08 | 0.169 | 0.3 / 2.9 | 6/9 | q 0.17 (could be luck); weak or reversed in 2016-2020 |
| C12-nomacro~ord | XLK | follow | 1769 | 2.0 | -5.3 | 2.03 | 0.188 | 1.8 / 1.1 | 7/9 | q 0.19 (could be luck); -5.3 bps a trade after spread |
| C03_60-nomacro~ord | XLE | fade | 493 | -8.9 | 0.8 | -2.03 | 0.189 | -0.3 / -2.6 | 7/9 | q 0.19 (could be luck); 0.8 bps a trade after spread; weak or reversed in 2016-2020 |

## The rules tested

- **C01a**: Overnight plus first half hour direction, traded 15:30 to the close (Gao, Han, Li, Zhou 2018 (market intraday momentum)). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C01b**: First half hour direction (from the open), traded 15:30 to the close (Gao et al. 2018 variant). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C02_5**: Opening range = first 5-min bar; first 5-min close beyond it, before 14:00 (Crabel 1990, opening range breakout). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C03_5**: Gap of 0.25 ATR or more and the first 5-min bar closes the gap's way: go with the gap (gap and go). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C04s_5**: Small gap (0.1-0.5 ATR): gap's way, entered after the first 5-min bar (gap fill vs continuation). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C04l_5**: Large gap (0.5 ATR or more): gap's way, entered after the first 5-min bar (gap fill vs continuation). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C06_5**: First 5-min close beyond the prior day's high or low, before 14:00 (prior-day levels (course: support and resistance)). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C02_15**: Opening range = first 15-min bar; first 15-min close beyond it, before 14:00 (Crabel 1990, opening range breakout). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C03_15**: Gap of 0.25 ATR or more and the first 15-min bar closes the gap's way: go with the gap (gap and go). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C04s_15**: Small gap (0.1-0.5 ATR): gap's way, entered after the first 15-min bar (gap fill vs continuation). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C04l_15**: Large gap (0.5 ATR or more): gap's way, entered after the first 15-min bar (gap fill vs continuation). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C06_15**: First 15-min close beyond the prior day's high or low, before 14:00 (prior-day levels (course: support and resistance)). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C02_60**: Opening range = first 60-min bar; first 60-min close beyond it, before 14:00 (Crabel 1990, opening range breakout). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C03_60**: Gap of 0.25 ATR or more and the first 60-min bar closes the gap's way: go with the gap (gap and go). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C04s_60**: Small gap (0.1-0.5 ATR): gap's way, entered after the first 60-min bar (gap fill vs continuation). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C04l_60**: Large gap (0.5 ATR or more): gap's way, entered after the first 60-min bar (gap fill vs continuation). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C06_60**: First 60-min close beyond the prior day's high or low, before 14:00 (prior-day levels (course: support and resistance)). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C07_5**: Three 5-min bars in a row the same colour before noon (short-term momentum). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C08p_5**: VWAP trend at 10:30, then a 5-min pullback to VWAP that holds, before 14:30 (VWAP pullback). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C15_5**: Breakout of the prior day's extreme on 5-min bars that closes back inside within two bars (Al Brooks, failed breakouts). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C07_15**: Three 15-min bars in a row the same colour before noon (short-term momentum). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C08p_15**: VWAP trend at 10:30, then a 15-min pullback to VWAP that holds, before 14:30 (VWAP pullback). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C15_15**: Breakout of the prior day's extreme on 15-min bars that closes back inside within two bars (Al Brooks, failed breakouts). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C05_60**: Trend day: first hour range 0.5 ATR or more and closing in its top or bottom quarter (Crabel / trend-day studies). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C05_30**: Trend day early: first 30 min range 0.35 ATR or more and closing in its top or bottom quarter (Crabel / trend-day studies). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C08**: Price and VWAP both trending at 10:30 (VWAP trend). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C09**: Narrow-range day (smallest of 7) then a 30-min opening range breakout (Crabel 1990, NR7). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C10a**: Move from the open of 0.5-1 ATR by 14:00: its way to the close (late-day trend). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C10b**: Move from the open of 1 ATR or more by 14:00: its way to the close (late-day trend). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C11**: Prior day closed in its top or bottom tenth on a wide range: that way, open to close (next-day continuation). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C12**: Morning direction (open to noon), traded 12:00 to 14:00 (lunch reversal). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C13**: Direction from the open at 15:00, traded to the close (last-hour drift). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C14**: Inside day, then the first 15-min close beyond the prior day's high or low (inside-day breakout). Also run with FOMC, CPI and jobs days skipped (-nomacro).
- **C16**: Opening drive: first 30 min moves 0.3 ATR or more and closes near its extreme (opening drive). Also run with FOMC, CPI and jobs days skipped (-nomacro).

## Event tags available

- cpi: not fetched yet
- jobs: not fetched yet
- earnings: 792 8-K item 2.02 filings from SEC EDGAR
- insider: 0 filing days from SEC insider transaction data sets
- Counts by tag (design years): baker_hughes 366, earnings_banks 7, earnings_banks_intraday 122, earnings_energy 5, earnings_energy_intraday 43, earnings_mega_tech 228, earnings_mega_tech_intraday 28, eia_gas 385, fomc 71, fomc_next_day 71, fomc_unscheduled 1, month_end 107, month_start 321, opex 106, quad_witching 36

