# Chart-only pattern scan (stage 1), run 2026-12-14T2007Z

Design years only: 2016-01-04 to 2024-12-31. The vault (2025 onward) was not read.
Tests in this run: 864; tests counted for the luck check: 2533.
Returns are per trade in basis points, no stops, entered at the open of the bar after the signal and closed at 15:55 unless the rule says otherwise; spread is taken off. Brooks full-form tests (ids with f_) use his stop entry, stop and 2x target, and count each day's trades as one result.

**Ordinary sessions only** (Nil, Dec 14): big-news sessions (news-shock windows, SPY price shocks known by the open, big report days for the ETF's largest holdings; rule in src/trading_agent/research/ordinary.py, written before any results) are left out. Sessions left out: GLD 180, IWM 180, QQQ 391, SPY 180, UNG 180, XLE 184, XLF 186, XLK 391.

## Verdict

5 test(s) met every rule and go on to become strategies for the lab ladder:

| Test | ETF | Way | Trades | Net bps/trade | t | q | Halves (t) | Years same way |
|---|---|---|---|---|---|---|---|---|
| B9as_60~ord | QQQ | follow | 922 | 7.3 | 3.36 | 0.004 | 2.4 / 2.4 | 9/9 |
| B6uf_15~ord | UNG | follow | 483 | 10.6 | 2.98 | 0.015 | 1.9 / 2.3 | 8/9 |
| B4lls_60~ord | QQQ | follow | 406 | 9.6 | 2.77 | 0.028 | 1.7 / 2.1 | 9/9 |
| B9af_60~ord | QQQ | follow | 764 | 4.8 | 2.65 | 0.038 | 1.4 / 2.2 | 8/9 |
| B4s_60~ord | QQQ | follow | 702 | 6.8 | 2.62 | 0.041 | 1.5 / 2.2 | 7/9 |

## By timeframe

| Bars | Tests | q under 0.05 | Candidates | Best (t) |
|---|---|---|---|---|
| 5 min | 288 | 110 | 0 | B7f_5~ord XLF (-27.34) |
| 15 min | 288 | 49 | 1 | B7f_15~ord XLF (-12.39) |
| 60 min | 288 | 19 | 4 | B9af_60~ord XLE (-4.83) |

## Strongest 25 results (candidate or not)

| Test | ETF | Way | Trades | Gross bps | Net bps | t | q | Halves (t) | Years | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| B7f_5~ord | XLF | follow | 1964 | -23.2 | -32.4 | -27.34 | 0.000 | -23.3 / -15.0 | 0/9 | -32.4 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B7bf_5~ord | XLF | follow | 1786 | -18.1 | -25.3 | -23.36 | 0.000 | -19.2 / -13.6 | 0/9 | -25.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B9af_5~ord | XLE | follow | 1955 | -33.6 | -57.1 | -22.56 | 0.000 | -17.2 / -14.9 | 0/9 | -57.1 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B9af_5~ord | XLF | follow | 1829 | -23.5 | -32.6 | -22.14 | 0.000 | -15.7 / -15.7 | 0/9 | -32.6 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4f_5~ord | XLF | follow | 1649 | -20.1 | -27.5 | -19.92 | 0.000 | -14.7 / -13.6 | 0/9 | -27.5 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B7f_5~ord | XLE | follow | 1852 | -20.8 | -38.5 | -19.51 | 0.000 | -17.7 / -9.3 | 0/9 | -38.5 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4f_5~ord | XLE | follow | 1796 | -25.9 | -44.9 | -18.83 | 0.000 | -14.0 / -12.7 | 0/9 | -44.9 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4llf_5~ord | XLF | follow | 1371 | -17.1 | -23.1 | -18.10 | 0.000 | -12.3 / -13.3 | 0/9 | -23.1 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B7f_5~ord | XLK | follow | 1544 | -15.0 | -32.5 | -18.00 | 0.000 | -20.4 / -3.6 | 0/9 | -32.5 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B7bf_5~ord | XLE | follow | 1595 | -17.3 | -31.0 | -17.61 | 0.000 | -15.7 / -8.6 | 0/9 | -31.0 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4llf_5~ord | XLE | follow | 1553 | -19.1 | -33.2 | -16.14 | 0.000 | -13.0 / -9.9 | 0/9 | -33.2 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B7bf_5~ord | XLK | follow | 1326 | -12.8 | -27.6 | -15.55 | 0.000 | -17.3 / -3.6 | 0/9 | -27.6 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B9af_5~ord | XLK | follow | 1698 | -19.0 | -40.7 | -15.26 | 0.000 | -16.2 / -6.7 | 0/9 | -40.7 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B3f_5~ord | XLF | follow | 816 | -13.5 | -18.0 | -13.06 | 0.000 | -8.3 / -10.3 | 0/9 | -18.0 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4f_5~ord | XLK | follow | 1590 | -15.2 | -32.7 | -13.01 | 0.000 | -13.4 / -6.0 | 0/9 | -32.7 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B1f_5~ord | XLE | follow | 1201 | -16.4 | -28.0 | -12.66 | 0.000 | -10.1 / -8.1 | 0/9 | -28.0 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4hlf_5~ord | XLE | follow | 1225 | -16.4 | -28.7 | -12.65 | 0.000 | -9.0 / -8.9 | 0/9 | -28.7 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B7f_15~ord | XLF | follow | 1123 | -11.9 | -16.5 | -12.39 | 0.000 | -10.3 / -6.9 | 0/9 | -16.5 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B6uf_5~ord | XLF | follow | 814 | -10.9 | -15.2 | -12.00 | 0.000 | -10.2 / -6.8 | 0/9 | -15.2 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4hlf_5~ord | XLF | follow | 979 | -12.2 | -17.2 | -11.66 | 0.000 | -9.0 / -7.8 | 0/9 | -17.2 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B3f_5~ord | XLE | follow | 937 | -15.7 | -26.2 | -11.63 | 0.000 | -9.7 / -7.0 | 0/9 | -26.2 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B6df_5~ord | XLF | follow | 785 | -11.8 | -16.2 | -11.46 | 0.000 | -7.9 / -8.4 | 0/9 | -16.2 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4llf_5~ord | XLK | follow | 1422 | -11.2 | -23.9 | -11.35 | 0.000 | -11.3 / -5.3 | 0/9 | -23.9 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4bf_5~ord | XLE | follow | 1068 | -15.6 | -27.0 | -11.33 | 0.000 | -8.7 / -7.4 | 0/9 | -27.0 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| B4bf_5~ord | XLF | follow | 904 | -12.3 | -17.3 | -10.92 | 0.000 | -8.7 / -6.9 | 0/9 | -17.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |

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

