# Chart-only pattern scan (stage 1), run 2026-12-14T2246Z

Design years only: 2016-01-04 to 2024-12-31. The vault (2025 onward) was not read.
Tests in this run: 146; tests counted for the luck check: 3407.
Returns are per trade in basis points, no stops, entered at the open of the bar after the signal and closed at 15:55 unless the rule says otherwise; spread is taken off. Brooks full-form tests (ids with f_) use his stop entry, stop and 2x target, and count each day's trades as one result.

## Verdict

10 test(s) met every rule and go on to become strategies for the lab ladder:

| Test | ETF | Way | Trades | Net bps/trade | t | q | Halves (t) | Years same way |
|---|---|---|---|---|---|---|---|---|
| Q60f_5 | GLD | follow | 743 | 4.6 | 11.32 | 0.000 | 7.1 / 8.8 | 9/9 |
| Q60f_5 | IWM | follow | 646 | 10.5 | 9.74 | 0.000 | 7.0 / 6.9 | 9/9 |
| Q60f_5 | UNG | follow | 578 | 19.5 | 9.13 | 0.000 | 8.2 / 5.5 | 9/9 |
| Q60r_5 | GLD | follow | 974 | 3.2 | 8.98 | 0.000 | 5.4 / 7.1 | 9/9 |
| Q60f_5 | QQQ | follow | 532 | 8.8 | 8.41 | 0.000 | 4.8 / 7.1 | 9/9 |
| Q60r_5 | IWM | follow | 801 | 8.4 | 7.13 | 0.000 | 5.0 / 5.1 | 9/9 |
| Q60r_5 | UNG | follow | 702 | 15.7 | 7.04 | 0.000 | 7.5 / 3.5 | 9/9 |
| Q60f_5 | SPY | follow | 350 | 6.5 | 6.38 | 0.000 | 4.1 / 4.9 | 9/9 |
| Q60r_5 | QQQ | follow | 649 | 7.0 | 6.18 | 0.000 | 2.9 / 5.5 | 8/9 |
| Q60r_5 | SPY | follow | 414 | 5.1 | 4.42 | 0.000 | 3.2 / 3.2 | 9/9 |

## By timeframe

| Bars | Tests | q under 0.05 | Candidates | Best (t) |
|---|---|---|---|---|
| 5 min | 94 | 18 | 10 | Q60f_5 GLD (11.32) |
| other min | 52 | 0 | 0 | I2 XLF (2.00) |

## Strongest 25 results (candidate or not)

| Test | ETF | Way | Trades | Gross bps | Net bps | t | q | Halves (t) | Years | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| Q60f_5 | GLD | follow | 743 | 7.1 | 4.6 | 11.32 | 0.000 | 7.1 / 8.8 | 9/9 | candidate |
| Q60f_5 | IWM | follow | 646 | 11.1 | 10.5 | 9.74 | 0.000 | 7.0 / 6.9 | 9/9 | candidate |
| Q60f_5 | UNG | follow | 578 | 21.5 | 19.5 | 9.13 | 0.000 | 8.2 / 5.5 | 9/9 | candidate |
| Q60r_5 | GLD | follow | 974 | 5.7 | 3.2 | 8.98 | 0.000 | 5.4 / 7.1 | 9/9 | candidate |
| Q60f_5 | QQQ | follow | 532 | 9.3 | 8.8 | 8.41 | 0.000 | 4.8 / 7.1 | 9/9 | candidate |
| Q60r_5 | IWM | follow | 801 | 9.1 | 8.4 | 7.13 | 0.000 | 5.0 / 5.1 | 9/9 | candidate |
| Q60r_5 | UNG | follow | 702 | 17.8 | 15.7 | 7.04 | 0.000 | 7.5 / 3.5 | 9/9 | candidate |
| Q60f_5 | XLK | follow | 495 | 9.4 | 3.3 | 6.82 | 0.000 | 0.2 / 7.9 | 7/9 | weak or reversed in 2016-2020 |
| Q60f_5 | SPY | follow | 350 | 6.9 | 6.5 | 6.38 | 0.000 | 4.1 / 4.9 | 9/9 | candidate |
| Q90f_5 | XLE | follow | 2098 | -10.2 | -18.4 | -6.32 | 0.000 | -4.9 / -4.0 | 0/9 | -18.4 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| Q90f_5 | XLF | follow | 2001 | -7.4 | -11.2 | -6.26 | 0.000 | -4.4 / -4.5 | 0/9 | -11.2 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| Q60r_5 | QQQ | follow | 649 | 7.5 | 7.0 | 6.18 | 0.000 | 2.9 / 5.5 | 8/9 | candidate |
| Q60f_5 | XLE | follow | 657 | 7.9 | 0.0 | 5.30 | 0.000 | 0.7 / 6.0 | 7/9 | 0.0 bps a trade after spread; weak or reversed in 2016-2020 |
| Q90r_5 | XLE | follow | 2098 | -9.2 | -17.4 | -5.05 | 0.000 | -3.5 / -3.6 | 0/9 | -17.4 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| Q90r_5 | XLF | follow | 2001 | -6.2 | -10.0 | -4.46 | 0.000 | -3.1 / -3.3 | 0/9 | -10.0 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| Q60r_5 | SPY | follow | 414 | 5.4 | 5.1 | 4.42 | 0.000 | 3.2 / 3.2 | 9/9 | candidate |
| Q60r_5 | XLK | follow | 624 | 5.9 | -0.3 | 4.04 | 0.000 | -1.4 / 5.7 | 5/9 | -0.3 bps a trade after spread; weak or reversed in 2016-2020; same direction in 5/9 years |
| Q90f_5 | XLK | follow | 2083 | -3.7 | -10.7 | -3.25 | 0.008 | -3.8 / -0.6 | 1/9 | -10.7 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 1/9 years |
| Q55f_5 | SPY | follow | 5 | 20.9 | 20.5 | 2.51 | 0.068 | 1.1 / 2.4 | 0/0 | only 5 trades; q 0.07 (could be luck); same direction in 0/0 years |
| Q55r_5 | SPY | follow | 5 | 20.9 | 20.5 | 2.51 | 0.068 | 1.1 / 2.4 | 0/0 | only 5 trades; q 0.07 (could be luck); same direction in 0/0 years |
| Q30f_5 | XLF | follow | 26 | -21.8 | -25.7 | -2.50 | 0.068 | -1.6 / -5.0 | 0/0 | only 26 trades; q 0.07 (could be luck); -25.7 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/0 years |
| Q55f_5 | QQQ | follow | 8 | 12.7 | 12.3 | 2.23 | 0.130 | 5.5 / 0.7 | 0/0 | only 8 trades; q 0.13 (could be luck); weak or reversed in 2021-2024; same direction in 0/0 years |
| Q55r_5 | QQQ | follow | 8 | 12.7 | 12.3 | 2.23 | 0.130 | 5.5 / 0.7 | 0/0 | only 8 trades; q 0.13 (could be luck); weak or reversed in 2021-2024; same direction in 0/0 years |
| Q30r_5 | XLE | follow | 31 | -21.7 | -28.7 | -2.10 | 0.169 | -6.7 / -0.9 | 0/0 | only 31 trades; q 0.17 (could be luck); -28.7 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/0 years |
| Q90r_5 | XLK | follow | 2083 | -2.8 | -9.8 | -2.00 | 0.201 | -3.0 / 0.3 | 2/9 | q 0.20 (could be luck); -9.8 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 2/9 years |

## The rules tested

- **Q30s_5**: Gap day: first pullback to the EMA, 35-65% deep, signal bar its way; hold to 15:55; 5-min bars (Al Brooks, written setups round 2 (rules.md section 7)).
- **Q30f_5**: Gap-day EMA flag: stop entry, stop past the pullback low, target the high plus the pullback; 5-min bars (Al Brooks, written setups round 2 (rules.md section 7)).
- **Q30r_5**: Gap-day EMA flag: stop entry, stop past the pullback low, 2x target; 5-min bars (Al Brooks, written setups round 2 (rules.md section 7)).
- **Q60s_5**: Climax pair (big bar then big opposite bar): fade a test of either end; hold to 15:55; 5-min bars (Al Brooks, written setups round 2 (rules.md section 7)).
- **Q60f_5**: Climax pair range: stop entry back toward the middle, stop past the end, target the middle; 5-min bars (Al Brooks, written setups round 2 (rules.md section 7)).
- **Q60r_5**: Climax pair range: stop entry back toward the middle, stop past the end, 2x target; 5-min bars (Al Brooks, written setups round 2 (rules.md section 7)).
- **Q55s_5**: Strong morning, quiet midday: afternoon break of the midday range the morning's way; hold to 15:55; 5-min bars (Al Brooks, written setups round 2 (rules.md section 7)).
- **Q55f_5**: Afternoon resumption: stop entry beyond the midday range, stop at its other side, hold to 15:55; 5-min bars (Al Brooks, written setups round 2 (rules.md section 7)).
- **Q55r_5**: Afternoon resumption: stop entry beyond the midday range, stop at its other side, 2x target; 5-min bars (Al Brooks, written setups round 2 (rules.md section 7)).
- **Q90s_5**: Second entry after a new 20-bar low (high): with the reversal; hold to 15:55; 5-min bars (Al Brooks, written setups round 2 (rules.md section 7)).
- **Q90f_5**: Second entry after a new 20-bar low: stop entry, stop past the lowest low, target 1x risk; 5-min bars (Al Brooks, written setups round 2 (rules.md section 7)).
- **Q90r_5**: Second entry after a new 20-bar low: stop entry, stop past the lowest low, 2x target; 5-min bars (Al Brooks, written setups round 2 (rules.md section 7)).
- **N1**: News surge on a linked theme: prior day's way, 09:35 to 15:55 (Nil Dec 14 (news build-ups), GDELT daily article counts).
- **N2**: News build-up over 5 days on a linked theme: the 5-day way, 09:35 to 15:55 (Nil Dec 14 (news build-ups), GDELT daily article counts).
- **N3**: News build-up on a linked theme: first half hour's way, 10:00 to 15:55 (Nil Dec 14 (news build-ups), GDELT daily article counts).
- **N4**: News surge on a linked theme: first half hour's way, 10:00 to 15:55 (Nil Dec 14 (news build-ups), GDELT daily article counts).
- **I1**: Many companies' insiders bought on the last filing day (top fifth of the year): long, 09:35 to 15:55 (Nil Dec 14 (politicians and big funds); SEC insider transaction data sets (Form 4)).
- **I2**: Few companies' insiders bought on the last filing day (bottom fifth): long, 09:35 to 15:55 (Nil Dec 14 (politicians and big funds); SEC insider transaction data sets (Form 4)).
- **I3**: Insider buying vs selling over 5 filing days in the top fifth of the year: long, 09:35 to 15:55 (Nil Dec 14 (politicians and big funds); SEC insider transaction data sets (Form 4)).
- **I4**: Insider buying vs selling over 5 filing days in the bottom fifth: long, 09:35 to 15:55 (Nil Dec 14 (politicians and big funds); SEC insider transaction data sets (Form 4)).
- **I5**: Insider buying spree: companies buying over 5 filing days >= 2x the usual: long, 09:35 to 15:55 (Nil Dec 14 (politicians and big funds); SEC insider transaction data sets (Form 4)).

## Event tags available

- cpi: not fetched yet
- jobs: not fetched yet
- earnings: 792 8-K item 2.02 filings from SEC EDGAR
- insider: 2809 filing days from SEC insider transaction data sets
- news: news surges or build-ups on 66 sessions (GDELT DOC 2.0 API, daily article counts (timelinevolraw))
- Counts by tag (design years): baker_hughes 366, earnings_banks 7, earnings_banks_intraday 122, earnings_energy 5, earnings_energy_intraday 43, earnings_mega_tech 228, earnings_mega_tech_intraday 28, eia_gas 385, fomc 71, fomc_next_day 71, fomc_unscheduled 1, insider_buy_high 401, insider_buy_low 470, insider_ratio_high 447, insider_ratio_low 490, insider_surge 126, month_end 107, month_start 321, news_build 56, news_surge 30, opex 106, quad_witching 36

