# Chart-only pattern scan (stage 1), run 2026-12-14T1837Z

Design years only: 2016-01-04 to 2024-12-31. The vault (2025 onward) was not read.
Tests in this run: 864; tests counted for the luck check: 1408.
Returns are per trade in basis points, no stops, entered at the open of the bar after the signal and closed at 15:55 unless the rule says otherwise; spread is taken off. Brooks full-form tests (ids with f_) use his stop entry, stop and 2x target, and count each day's trades as one result.

## Verdict

6 test(s) met every rule and go on to become strategies for the lab ladder:

| Test | ETF | Way | Trades | Net bps/trade | t | q | Halves (t) | Years same way |
|---|---|---|---|---|---|---|---|---|
| B9as_60 | XLK | follow | 1133 | 2.6 | 4.07 | 0.001 | 2.9 / 2.9 | 9/9 |
| B9as_60 | QQQ | follow | 1127 | 9.1 | 3.95 | 0.001 | 2.8 / 2.8 | 9/9 |
| B9af_60 | QQQ | follow | 940 | 7.0 | 3.56 | 0.004 | 1.9 / 3.1 | 8/9 |
| B4s_60 | QQQ | follow | 844 | 8.5 | 3.16 | 0.015 | 2.1 / 2.3 | 8/9 |
| B4s_60 | XLK | follow | 812 | 2.0 | 3.15 | 0.016 | 2.4 / 2.1 | 8/9 |
| B6uf_15 | UNG | follow | 530 | 9.9 | 2.97 | 0.026 | 1.8 / 2.3 | 8/9 |

## By timeframe

| Bars | Tests | q under 0.05 | Candidates | Best (t) |
|---|---|---|---|---|
| 5 min | 288 | 105 | 0 | B7f_5 XLF (-27.01) |
| 15 min | 288 | 42 | 1 | B7f_15 XLF (-10.69) |
| 60 min | 288 | 13 | 5 | B7f_60 XLF (-4.91) |

## Strongest 25 results (candidate or not)

| Test | ETF | Way | Trades | Gross bps | Net bps | t | q | Halves (t) | Years | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| B7f_5 | XLF | follow | 2127 | -22.8 | -31.9 | -27.01 | 0.000 | -22.8 / -15.0 | 0/9 | -31.9 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B7bf_5 | XLF | follow | 1925 | -18.2 | -25.3 | -23.60 | 0.000 | -19.4 / -13.7 | 0/9 | -25.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B9af_5 | XLF | follow | 2005 | -23.8 | -33.3 | -20.93 | 0.000 | -14.0 / -15.8 | 0/9 | -33.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B9af_5 | XLE | follow | 2129 | -33.8 | -58.4 | -20.28 | 0.000 | -14.2 / -14.6 | 0/9 | -58.4 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4f_5 | XLE | follow | 1964 | -26.7 | -46.5 | -18.41 | 0.000 | -13.1 / -13.1 | 0/9 | -46.5 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B7f_5 | XLE | follow | 1995 | -20.1 | -37.8 | -18.36 | 0.000 | -16.5 / -8.8 | 0/9 | -37.8 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B7f_5 | XLK | follow | 1834 | -14.6 | -32.0 | -18.32 | 0.000 | -21.1 / -3.2 | 1/9 | -32.0 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 1/9 years |
| B4f_5 | XLF | follow | 1813 | -20.4 | -28.2 | -17.75 | 0.000 | -12.0 / -13.2 | 0/9 | -28.2 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B7bf_5 | XLE | follow | 1714 | -16.9 | -30.8 | -16.71 | 0.000 | -14.6 / -8.3 | 0/9 | -30.8 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B7bf_5 | XLK | follow | 1563 | -12.6 | -27.3 | -16.06 | 0.000 | -18.6 / -3.1 | 0/9 | -27.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4llf_5 | XLF | follow | 1514 | -17.0 | -23.2 | -15.63 | 0.000 | -10.3 / -12.3 | 0/9 | -23.2 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4llf_5 | XLE | follow | 1706 | -18.9 | -33.4 | -15.32 | 0.000 | -11.8 / -9.8 | 0/9 | -33.4 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B9af_5 | XLK | follow | 2072 | -18.2 | -40.5 | -14.79 | 0.000 | -14.0 / -7.3 | 0/9 | -40.5 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4f_5 | XLK | follow | 1939 | -14.3 | -32.2 | -12.59 | 0.000 | -12.6 / -5.7 | 0/9 | -32.2 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4hlf_5 | XLE | follow | 1347 | -17.3 | -30.1 | -12.35 | 0.000 | -8.4 / -9.1 | 0/9 | -30.1 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4hlf_5 | XLF | follow | 1092 | -13.3 | -18.5 | -11.89 | 0.000 | -8.2 / -8.7 | 0/9 | -18.5 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B3f_5 | XLF | follow | 903 | -13.5 | -18.2 | -11.81 | 0.000 | -7.3 / -10.1 | 0/9 | -18.2 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4bf_5 | XLE | follow | 1184 | -15.5 | -27.3 | -10.94 | 0.000 | -8.2 / -7.3 | 0/9 | -27.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4llf_5 | XLK | follow | 1736 | -10.3 | -23.1 | -10.87 | 0.000 | -10.8 / -4.9 | 0/9 | -23.1 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B3f_5 | XLE | follow | 1035 | -15.8 | -26.7 | -10.78 | 0.000 | -8.2 / -7.0 | 0/9 | -26.7 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4f_5 | GLD | follow | 2196 | -5.4 | -14.8 | -10.69 | 0.000 | -6.9 / -8.3 | 0/9 | -14.8 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B7f_15 | XLF | follow | 1182 | -11.6 | -16.2 | -10.69 | 0.000 | -8.3 / -7.0 | 0/9 | -16.2 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B1f_5 | XLE | follow | 1327 | -15.3 | -27.3 | -10.36 | 0.000 | -6.8 / -8.0 | 0/9 | -27.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B6uf_5 | XLF | follow | 898 | -10.5 | -14.8 | -10.30 | 0.000 | -7.9 / -6.7 | 0/9 | -14.8 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4bf_5 | XLF | follow | 1014 | -12.3 | -17.5 | -10.05 | 0.000 | -7.3 / -6.9 | 0/9 | -17.5 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |

## The rules tested

- **B1s_5**: Wedge reversal: three pushes, then a good signal bar the other way; 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B1f_5**: Wedge reversal: three pushes, then a good signal bar the other way; 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B1bs_5**: Wedge reversal whose third push overshoots the line through the first two; 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B1bf_5**: Wedge reversal whose third push overshoots the line through the first two; 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B2s_5**: Failed wedge: the wedge entry doesn't fill, go the other way; 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B2f_5**: Failed wedge: the wedge entry doesn't fill, go the other way; 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B3s_5**: Wedge, micro double bottom or top, then a second trend bar in a row; 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B3f_5**: Wedge, micro double bottom or top, then a second trend bar in a row; 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4s_5**: Double bottom or top (higher or lower second test) then a good signal bar; 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4f_5**: Double bottom or top (higher or lower second test) then a good signal bar; 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4hls_5**: Double bottom with a higher low (top with a lower high); 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4hlf_5**: Double bottom with a higher low (top with a lower high); 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4lls_5**: Double bottom with a lower low (top with a higher high); 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4llf_5**: Double bottom with a lower low (top with a higher high); 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4bs_5**: Double top bear flag below the 20 EMA; 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4bf_5**: Double top bear flag below the 20 EMA; 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B5s_5**: Major trend reversal: trend, break of the 20 EMA, higher low (lower high); 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B5f_5**: Major trend reversal: trend, break of the 20 EMA, higher low (lower high); 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6es_5**: Contracting triangle breakout the 20 EMA's way; 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6ef_5**: Contracting triangle breakout the 20 EMA's way; 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6us_5**: Contracting triangle, upside breakout only; 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6uf_5**: Contracting triangle, upside breakout only; 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6ds_5**: Contracting triangle, downside breakout only; 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6df_5**: Contracting triangle, downside breakout only; 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6xs_5**: Expanding triangle: fade the fifth point; 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6xf_5**: Expanding triangle: fade the fifth point; 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B7s_5**: Breakout mode (oo, ii, ioi): stop orders both sides; 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B7f_5**: Breakout mode (oo, ii, ioi): stop orders both sides; 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B7bs_5**: Breakout mode, only the side of the 20 EMA; 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B7bf_5**: Breakout mode, only the side of the 20 EMA; 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B8s_5**: Strong run or surprise bar, then buy the first pullback; 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B8f_5**: Strong run or surprise bar, then buy the first pullback; 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B9as_5**: Confluence: exactly one of wedge, micro double, double, expanding triangle; 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B9af_5**: Confluence: exactly one of wedge, micro double, double, expanding triangle; 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B9bs_5**: Confluence: two or more of them at the same bar; 5-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B9bf_5**: Confluence: two or more of them at the same bar; 5-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B1s_15**: Wedge reversal: three pushes, then a good signal bar the other way; 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B1f_15**: Wedge reversal: three pushes, then a good signal bar the other way; 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B1bs_15**: Wedge reversal whose third push overshoots the line through the first two; 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B1bf_15**: Wedge reversal whose third push overshoots the line through the first two; 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B2s_15**: Failed wedge: the wedge entry doesn't fill, go the other way; 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B2f_15**: Failed wedge: the wedge entry doesn't fill, go the other way; 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B3s_15**: Wedge, micro double bottom or top, then a second trend bar in a row; 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B3f_15**: Wedge, micro double bottom or top, then a second trend bar in a row; 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4s_15**: Double bottom or top (higher or lower second test) then a good signal bar; 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4f_15**: Double bottom or top (higher or lower second test) then a good signal bar; 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4hls_15**: Double bottom with a higher low (top with a lower high); 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4hlf_15**: Double bottom with a higher low (top with a lower high); 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4lls_15**: Double bottom with a lower low (top with a higher high); 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4llf_15**: Double bottom with a lower low (top with a higher high); 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4bs_15**: Double top bear flag below the 20 EMA; 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4bf_15**: Double top bear flag below the 20 EMA; 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B5s_15**: Major trend reversal: trend, break of the 20 EMA, higher low (lower high); 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B5f_15**: Major trend reversal: trend, break of the 20 EMA, higher low (lower high); 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6es_15**: Contracting triangle breakout the 20 EMA's way; 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6ef_15**: Contracting triangle breakout the 20 EMA's way; 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6us_15**: Contracting triangle, upside breakout only; 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6uf_15**: Contracting triangle, upside breakout only; 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6ds_15**: Contracting triangle, downside breakout only; 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6df_15**: Contracting triangle, downside breakout only; 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6xs_15**: Expanding triangle: fade the fifth point; 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6xf_15**: Expanding triangle: fade the fifth point; 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B7s_15**: Breakout mode (oo, ii, ioi): stop orders both sides; 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B7f_15**: Breakout mode (oo, ii, ioi): stop orders both sides; 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B7bs_15**: Breakout mode, only the side of the 20 EMA; 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B7bf_15**: Breakout mode, only the side of the 20 EMA; 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B8s_15**: Strong run or surprise bar, then buy the first pullback; 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B8f_15**: Strong run or surprise bar, then buy the first pullback; 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B9as_15**: Confluence: exactly one of wedge, micro double, double, expanding triangle; 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B9af_15**: Confluence: exactly one of wedge, micro double, double, expanding triangle; 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B9bs_15**: Confluence: two or more of them at the same bar; 15-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B9bf_15**: Confluence: two or more of them at the same bar; 15-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B1s_60**: Wedge reversal: three pushes, then a good signal bar the other way; 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B1f_60**: Wedge reversal: three pushes, then a good signal bar the other way; 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B1bs_60**: Wedge reversal whose third push overshoots the line through the first two; 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B1bf_60**: Wedge reversal whose third push overshoots the line through the first two; 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B2s_60**: Failed wedge: the wedge entry doesn't fill, go the other way; 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B2f_60**: Failed wedge: the wedge entry doesn't fill, go the other way; 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B3s_60**: Wedge, micro double bottom or top, then a second trend bar in a row; 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B3f_60**: Wedge, micro double bottom or top, then a second trend bar in a row; 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4s_60**: Double bottom or top (higher or lower second test) then a good signal bar; 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4f_60**: Double bottom or top (higher or lower second test) then a good signal bar; 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4hls_60**: Double bottom with a higher low (top with a lower high); 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4hlf_60**: Double bottom with a higher low (top with a lower high); 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4lls_60**: Double bottom with a lower low (top with a higher high); 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4llf_60**: Double bottom with a lower low (top with a higher high); 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4bs_60**: Double top bear flag below the 20 EMA; 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B4bf_60**: Double top bear flag below the 20 EMA; 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B5s_60**: Major trend reversal: trend, break of the 20 EMA, higher low (lower high); 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B5f_60**: Major trend reversal: trend, break of the 20 EMA, higher low (lower high); 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6es_60**: Contracting triangle breakout the 20 EMA's way; 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6ef_60**: Contracting triangle breakout the 20 EMA's way; 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6us_60**: Contracting triangle, upside breakout only; 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6uf_60**: Contracting triangle, upside breakout only; 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6ds_60**: Contracting triangle, downside breakout only; 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6df_60**: Contracting triangle, downside breakout only; 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6xs_60**: Expanding triangle: fade the fifth point; 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B6xf_60**: Expanding triangle: fade the fifth point; 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B7s_60**: Breakout mode (oo, ii, ioi): stop orders both sides; 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B7f_60**: Breakout mode (oo, ii, ioi): stop orders both sides; 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B7bs_60**: Breakout mode, only the side of the 20 EMA; 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B7bf_60**: Breakout mode, only the side of the 20 EMA; 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B8s_60**: Strong run or surprise bar, then buy the first pullback; 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B8f_60**: Strong run or surprise bar, then buy the first pullback; 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B9as_60**: Confluence: exactly one of wedge, micro double, double, expanding triangle; 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B9af_60**: Confluence: exactly one of wedge, micro double, double, expanding triangle; 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B9bs_60**: Confluence: two or more of them at the same bar; 60-min bars; scan form (enter next bar, hold to 15:55) (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).
- **B9bf_60**: Confluence: two or more of them at the same bar; 60-min bars; Brooks's stop entry, stop, 2x target (Al Brooks, 5 Steps to Finding Today's Trades (rules.md)).

## Event tags available

- cpi: not fetched yet
- jobs: not fetched yet
- earnings: 792 8-K item 2.02 filings from SEC EDGAR
- insider: 0 filing days from SEC insider transaction data sets
- Counts by tag (design years): baker_hughes 366, earnings_banks 7, earnings_banks_intraday 122, earnings_energy 5, earnings_energy_intraday 43, earnings_mega_tech 228, earnings_mega_tech_intraday 28, eia_gas 385, fomc 71, fomc_next_day 71, fomc_unscheduled 1, month_end 107, month_start 321, opex 106, quad_witching 36

