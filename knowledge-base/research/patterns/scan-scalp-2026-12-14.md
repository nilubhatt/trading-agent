# Chart-only pattern scan (stage 1), run 2026-12-14T1909Z

Design years only: 2016-01-04 to 2024-12-31. The vault (2025 onward) was not read.
Tests in this run: 189; tests counted for the luck check: 1669.
Returns are per trade in basis points, no stops, entered at the open of the bar after the signal and closed at 15:55 unless the rule says otherwise; spread is taken off. Brooks full-form tests (ids with f_) use his stop entry, stop and 2x target, and count each day's trades as one result.

## Verdict

**No test met every rule.** Nothing here is ready to become a strategy on this evidence.

## By timeframe

| Bars | Tests | q under 0.05 | Candidates | Best (t) |
|---|---|---|---|---|
| 5 min | 21 | 21 | 0 | S0_5 IWM (-89.78) |
| other min | 168 | 166 | 0 | S0_5h IWM (-53.89) |

## Strongest 25 results (candidate or not)

| Test | ETF | Way | Trades | Gross bps | Net bps | t | q | Halves (t) | Years | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| S0_5 | IWM | follow | 2248 | -64.9 | -86.7 | -89.78 | 0.000 | -57.7 / -75.8 | 0/9 | -86.7 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_5 | QQQ | follow | 2252 | -53.3 | -69.2 | -59.72 | 0.000 | -39.7 / -46.5 | 0/9 | -69.2 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S4_5 | IWM | follow | 2247 | -42.1 | -54.0 | -54.94 | 0.000 | -34.7 / -45.7 | 0/9 | -54.0 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_5h | IWM | follow | 2248 | -49.9 | -69.4 | -53.89 | 0.000 | -37.0 / -39.9 | 0/9 | -69.4 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_10 | IWM | follow | 2248 | -53.0 | -70.6 | -51.46 | 0.000 | -33.1 / -41.4 | 0/9 | -70.6 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S5_5 | IWM | follow | 2247 | -38.5 | -50.6 | -49.77 | 0.000 | -30.6 / -42.5 | 0/9 | -50.6 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S1_5 | IWM | follow | 2248 | -33.6 | -44.8 | -48.71 | 0.000 | -35.1 / -33.9 | 0/9 | -44.8 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_5t | IWM | follow | 2248 | -51.4 | -75.0 | -47.65 | 0.000 | -33.0 / -34.8 | 0/9 | -75.0 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_5 | SPY | follow | 2262 | -41.8 | -51.9 | -46.98 | 0.000 | -33.0 / -33.7 | 0/9 | -51.9 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_5t | SPY | follow | 2262 | -40.6 | -51.9 | -43.40 | 0.000 | -29.9 / -31.9 | 0/9 | -51.9 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_5h | QQQ | follow | 2252 | -39.7 | -53.3 | -40.58 | 0.000 | -27.0 / -31.0 | 0/9 | -53.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S4_5 | QQQ | follow | 2213 | -32.0 | -39.2 | -40.52 | 0.000 | -26.7 / -31.2 | 0/9 | -39.2 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S4_10 | IWM | follow | 2247 | -38.0 | -48.9 | -39.73 | 0.000 | -24.9 / -32.4 | 0/9 | -48.9 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S5_5 | QQQ | follow | 2213 | -30.4 | -37.7 | -39.56 | 0.000 | -25.7 / -31.0 | 0/9 | -37.7 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_5t | QQQ | follow | 2252 | -41.4 | -59.0 | -38.95 | 0.000 | -26.5 / -28.9 | 0/9 | -59.0 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S4_5h | IWM | follow | 2247 | -32.2 | -42.7 | -38.78 | 0.000 | -24.9 / -30.8 | 0/9 | -42.7 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S1_5 | QQQ | follow | 2252 | -25.9 | -33.5 | -38.58 | 0.000 | -26.4 / -28.5 | 0/9 | -33.5 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_10 | QQQ | follow | 2252 | -41.4 | -53.3 | -37.28 | 0.000 | -25.1 / -28.1 | 0/9 | -53.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S5_10 | IWM | follow | 2247 | -35.4 | -46.4 | -36.91 | 0.000 | -23.3 / -29.8 | 0/9 | -46.4 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S3_5 | IWM | follow | 2240 | -29.9 | -40.9 | -36.61 | 0.000 | -24.1 / -28.3 | 0/9 | -40.9 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_5h | SPY | follow | 2262 | -32.4 | -40.6 | -36.16 | 0.000 | -25.4 / -25.9 | 0/9 | -40.6 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S1_5h | IWM | follow | 2248 | -25.6 | -34.8 | -35.57 | 0.000 | -27.2 / -23.2 | 0/9 | -34.8 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S1_10 | IWM | follow | 2248 | -29.3 | -39.3 | -33.04 | 0.000 | -22.9 / -24.0 | 0/9 | -39.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S0_10h | IWM | follow | 2248 | -36.6 | -50.3 | -32.25 | 0.000 | -22.4 / -23.4 | 0/9 | -50.3 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |
| S1_5 | SPY | follow | 2262 | -19.7 | -24.5 | -31.87 | 0.000 | -24.3 / -20.6 | 0/9 | -24.5 bps a trade after spread; weak or reversed in 2016-2020; weak or reversed in 2021-2024; same direction in 0/9 years |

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
- insider: 0 filing days from SEC insider transaction data sets
- Counts by tag (design years): baker_hughes 366, earnings_banks 7, earnings_banks_intraday 122, earnings_energy 5, earnings_energy_intraday 43, earnings_mega_tech 228, earnings_mega_tech_intraday 28, eia_gas 385, fomc 71, fomc_next_day 71, fomc_unscheduled 1, month_end 107, month_start 321, opex 106, quad_witching 36

