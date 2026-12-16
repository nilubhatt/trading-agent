# Chart-only pattern scan (stage 1), run 2026-12-16T0111Z

Design years only: 2016-01-04 to 2024-12-31. The vault (2025 onward) was not read.
Tests in this run: 189; tests counted for the luck check: 3479.
Returns are per trade in basis points, no stops, entered at the open of the bar after the signal and closed at 15:55 unless the rule says otherwise; spread is taken off. Brooks full-form tests (ids with f_) use his stop entry, stop and 2x target, and count each day's trades as one result.

## Verdict

**No test met every rule.** Nothing here is ready to become a strategy on this evidence.

## By timeframe

| Bars | Tests | q under 0.05 | Candidates | Best (t) |
|---|---|---|---|---|
| 5 min | 21 | 21 | 0 | S0_5 QQQ (-45.77) |
| other min | 168 | 163 | 0 | S0_5t IWM (-47.65) |

## Strongest 25 results (candidate or not)

| Test | ETF | Way | Trades | Gross bps | Net bps | t | q | Halves (t) | Years | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| S0_5t | IWM | follow | 2248 | -51.4 | -75.0 | -47.65 | 0.000 | -33.0 / -34.8 | 0/9 | -75.0 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_5 | QQQ | follow | 2252 | -42.3 | -60.7 | -45.77 | 0.000 | -32.1 / -33.0 | 0/9 | -60.7 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_5t | SPY | follow | 2262 | -40.6 | -51.9 | -43.40 | 0.000 | -29.9 / -31.9 | 0/9 | -51.9 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_5 | SPY | follow | 2262 | -35.1 | -46.1 | -39.64 | 0.000 | -28.2 / -28.0 | 0/9 | -46.1 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_5t | QQQ | follow | 2252 | -41.4 | -59.0 | -38.95 | 0.000 | -26.5 / -28.9 | 0/9 | -59.0 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_10 | IWM | follow | 2248 | -38.3 | -59.5 | -33.85 | 0.000 | -24.9 / -23.0 | 0/9 | -59.5 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_5 | IWM | follow | 2248 | -35.0 | -64.4 | -33.13 | 0.000 | -25.5 / -21.3 | 0/9 | -64.4 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S1_5t | IWM | follow | 2248 | -24.6 | -34.8 | -31.64 | 0.000 | -24.2 / -20.5 | 0/9 | -34.8 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S4_5 | QQQ | follow | 2213 | -22.0 | -29.9 | -30.39 | 0.000 | -21.3 / -21.8 | 0/9 | -29.9 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_5h | SPY | follow | 2262 | -27.1 | -35.5 | -29.46 | 0.000 | -20.3 / -21.5 | 0/9 | -35.5 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S1_5 | QQQ | follow | 2252 | -18.7 | -26.3 | -29.05 | 0.000 | -21.0 / -20.1 | 0/9 | -26.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S1_5t | SPY | follow | 2262 | -17.5 | -22.0 | -29.04 | 0.000 | -22.7 / -18.2 | 0/9 | -22.0 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S4_5t | IWM | follow | 2247 | -27.3 | -38.6 | -28.29 | 0.000 | -17.6 / -23.2 | 0/9 | -38.6 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_5h | QQQ | follow | 2252 | -29.0 | -43.2 | -28.17 | 0.000 | -18.5 / -21.7 | 0/9 | -43.2 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S3_5t | IWM | follow | 2240 | -25.2 | -36.7 | -27.13 | 0.000 | -17.9 / -20.8 | 0/9 | -36.7 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S5_5 | QQQ | follow | 2213 | -18.7 | -26.7 | -26.57 | 0.000 | -17.1 / -20.7 | 0/9 | -26.7 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_10 | QQQ | follow | 2252 | -30.0 | -43.8 | -26.35 | 0.000 | -18.9 / -18.4 | 0/9 | -43.8 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S1_5 | SPY | follow | 2262 | -15.6 | -20.3 | -26.25 | 0.000 | -21.2 / -15.9 | 0/9 | -20.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_10t | IWM | follow | 2248 | -35.7 | -52.1 | -25.92 | 0.000 | -17.5 / -19.3 | 0/9 | -52.1 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S1_5t | QQQ | follow | 2252 | -18.0 | -25.1 | -25.76 | 0.000 | -18.1 / -18.4 | 0/9 | -25.1 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S3_5t | SPY | follow | 2241 | -17.5 | -22.3 | -24.59 | 0.000 | -16.9 / -17.9 | 0/9 | -22.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S4_5 | SPY | follow | 2017 | -16.4 | -20.5 | -24.43 | 0.000 | -18.7 / -15.8 | 0/9 | -20.5 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S4_5t | QQQ | follow | 2213 | -20.3 | -27.3 | -24.06 | 0.000 | -15.3 / -19.0 | 0/9 | -27.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S3_5 | QQQ | follow | 2235 | -18.3 | -26.2 | -23.93 | 0.000 | -16.9 / -17.0 | 0/9 | -26.2 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S4_10 | IWM | follow | 2247 | -22.5 | -35.3 | -23.68 | 0.000 | -17.2 / -16.4 | 0/9 | -35.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |

## The rules tested

- **S0_5**: coin toss on every bar (the baseline); 0.05% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S0_10**: coin toss on every bar (the baseline); 0.1% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S0_20**: coin toss on every bar (the baseline); 0.2% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S0_5t**: coin toss on every bar (the baseline); 0.05% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S0_10t**: coin toss on every bar (the baseline); 0.1% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S0_20t**: coin toss on every bar (the baseline); 0.2% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S0_5h**: coin toss on every bar (the baseline); 0.05% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S0_10h**: coin toss on every bar (the baseline); 0.1% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S0_20h**: coin toss on every bar (the baseline); 0.2% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S1_5**: good trend bar with the EMA20 trend, go its way; 0.05% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S1_10**: good trend bar with the EMA20 trend, go its way; 0.1% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S1_20**: good trend bar with the EMA20 trend, go its way; 0.2% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S1_5t**: good trend bar with the EMA20 trend, go its way; 0.05% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S1_10t**: good trend bar with the EMA20 trend, go its way; 0.1% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S1_20t**: good trend bar with the EMA20 trend, go its way; 0.2% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S1_5h**: good trend bar with the EMA20 trend, go its way; 0.05% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S1_10h**: good trend bar with the EMA20 trend, go its way; 0.1% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S1_20h**: good trend bar with the EMA20 trend, go its way; 0.2% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S2_5**: pullback to the EMA20, then a bar closing beyond the prior bar, with the trend; 0.05% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S2_10**: pullback to the EMA20, then a bar closing beyond the prior bar, with the trend; 0.1% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S2_20**: pullback to the EMA20, then a bar closing beyond the prior bar, with the trend; 0.2% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S2_5t**: pullback to the EMA20, then a bar closing beyond the prior bar, with the trend; 0.05% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S2_10t**: pullback to the EMA20, then a bar closing beyond the prior bar, with the trend; 0.1% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S2_20t**: pullback to the EMA20, then a bar closing beyond the prior bar, with the trend; 0.2% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S2_5h**: pullback to the EMA20, then a bar closing beyond the prior bar, with the trend; 0.05% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S2_10h**: pullback to the EMA20, then a bar closing beyond the prior bar, with the trend; 0.1% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S2_20h**: pullback to the EMA20, then a bar closing beyond the prior bar, with the trend; 0.2% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S3_5**: stretched 2 bar-ranges from VWAP, fade it; 0.05% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S3_10**: stretched 2 bar-ranges from VWAP, fade it; 0.1% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S3_20**: stretched 2 bar-ranges from VWAP, fade it; 0.2% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S3_5t**: stretched 2 bar-ranges from VWAP, fade it; 0.05% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S3_10t**: stretched 2 bar-ranges from VWAP, fade it; 0.1% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S3_20t**: stretched 2 bar-ranges from VWAP, fade it; 0.2% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S3_5h**: stretched 2 bar-ranges from VWAP, fade it; 0.05% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S3_10h**: stretched 2 bar-ranges from VWAP, fade it; 0.1% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S3_20h**: stretched 2 bar-ranges from VWAP, fade it; 0.2% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S4_5**: a 5-minute bar moved more than 0.1%, follow it; 0.05% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S4_10**: a 5-minute bar moved more than 0.1%, follow it; 0.1% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S4_20**: a 5-minute bar moved more than 0.1%, follow it; 0.2% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S4_5t**: a 5-minute bar moved more than 0.1%, follow it; 0.05% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S4_10t**: a 5-minute bar moved more than 0.1%, follow it; 0.1% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S4_20t**: a 5-minute bar moved more than 0.1%, follow it; 0.2% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S4_5h**: a 5-minute bar moved more than 0.1%, follow it; 0.05% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S4_10h**: a 5-minute bar moved more than 0.1%, follow it; 0.1% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S4_20h**: a 5-minute bar moved more than 0.1%, follow it; 0.2% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S5_5**: a 5-minute bar moved more than 0.1%, fade it; 0.05% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S5_10**: a 5-minute bar moved more than 0.1%, fade it; 0.1% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S5_20**: a 5-minute bar moved more than 0.1%, fade it; 0.2% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S5_5t**: a 5-minute bar moved more than 0.1%, fade it; 0.05% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S5_10t**: a 5-minute bar moved more than 0.1%, fade it; 0.1% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S5_20t**: a 5-minute bar moved more than 0.1%, fade it; 0.2% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S5_5h**: a 5-minute bar moved more than 0.1%, fade it; 0.05% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S5_10h**: a 5-minute bar moved more than 0.1%, fade it; 0.1% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S5_20h**: a 5-minute bar moved more than 0.1%, fade it; 0.2% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S6_5**: close beyond the first 30 minutes' range, its way; 0.05% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S6_10**: close beyond the first 30 minutes' range, its way; 0.1% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S6_20**: close beyond the first 30 minutes' range, its way; 0.2% stop; exit: take the whole position off at +0.1%; at most an hour; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S6_5t**: close beyond the first 30 minutes' range, its way; 0.05% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S6_10t**: close beyond the first 30 minutes' range, its way; 0.1% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S6_20t**: close beyond the first 30 minutes' range, its way; 0.2% stop; exit: no target: a trailing stop the stop's distance behind the best price, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S6_5h**: close beyond the first 30 minutes' range, its way; 0.05% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S6_10h**: close beyond the first 30 minutes' range, its way; 0.1% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).
- **S6_20h**: close beyond the first 30 minutes' range, its way; 0.2% stop; exit: half off at +0.1%, stop on the rest to breakeven, then trail it the stop's distance, flat by 15:55; 5-min bars (Nil's 0.1% scalping goal (Dec 14)).

## Event tags available

- cpi: not fetched yet
- jobs: not fetched yet
- earnings: 792 8-K item 2.02 filings from SEC EDGAR
- insider: 2809 filing days from SEC insider transaction data sets
- news: news surges or build-ups on 66 sessions (GDELT DOC 2.0 API, daily article counts (timelinevolraw))
- Counts by tag (design years): baker_hughes 366, earnings_banks 7, earnings_banks_intraday 122, earnings_energy 5, earnings_energy_intraday 43, earnings_mega_tech 228, earnings_mega_tech_intraday 28, eia_gas 385, fomc 71, fomc_next_day 71, fomc_unscheduled 1, insider_buy_high 401, insider_buy_low 470, insider_ratio_high 447, insider_ratio_low 490, insider_surge 126, month_end 107, month_start 321, news_build 56, news_surge 30, opex 106, quad_witching 36

