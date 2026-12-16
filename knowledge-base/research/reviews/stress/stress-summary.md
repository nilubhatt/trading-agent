# Stress test: climax-range fade (Q60f_5)

Design years 2016-2024 only. Rule rebuilt independently from spec.md. Net bps after costs; t = mean / standard error. Runtime 7.4 s.

## Base case (rule as written)

| ETF | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| SPY | 351 | 6.76 | 2373.7 | 6.15 | 1.00 | 2017 (24.1) |
| QQQ | 524 | 9.01 | 4719.3 | 8.01 | 1.00 | 2017 (40.8) |
| IWM | 641 | 10.64 | 6818.0 | 9.22 | 1.00 | 2016 (405.3) |
| GLD | 744 | 4.67 | 3477.8 | 7.34 | 0.89 | 2017 (-41.5) |
| UNG | 585 | 19.71 | 11531.3 | 8.45 | 1.00 | 2017 (694.8) |

Exit reasons (base): SPY {'stop': 293, 'target': 57, 'close': 1}; QQQ {'stop': 428, 'target': 96}; IWM {'stop': 521, 'target': 120}; GLD {'stop': 605, 'target': 136, 'close': 3}; UNG {'target': 101, 'stop': 481, 'close': 3}

Fill artifact (base): trades whose entry is already past the protective stop (long entry below the stop, short above). The rule as written skips only entry = stop, so these trades 'exit' at the stop in the entry bar, a price better than the entry and often outside anything that bar traded. On a pure random walk this alone produced a large fake edge in my tests.

| ETF | trades past stop | their total bps | share of base total | exits priced outside the exit bar |
|---|---|---|---|---|
| SPY | 165 | 2661.6 | 1.12 | 108 |
| QQQ | 221 | 5203.5 | 1.10 | 168 |
| IWM | 294 | 8008.0 | 1.18 | 214 |
| GLD | 370 | 4887.8 | 1.41 | 278 |
| UNG | 292 | 13242.2 | 1.15 | 214 |

## 1. Costs x2 and x3 (half-spread)

**SPY**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| costs_x2 | 351 | 6.42 | 2254.2 | 5.84 | 1.00 | 2017 (7.7) |
| costs_x3 | 351 | 6.08 | 2134.8 | 5.53 | 0.89 | 2017 (-8.7) |

**QQQ**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| costs_x2 | 524 | 8.53 | 4470.2 | 7.58 | 0.89 | 2017 (-8.2) |
| costs_x3 | 524 | 8.05 | 4221.0 | 7.15 | 0.89 | 2017 (-57.1) |

**IWM**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| costs_x2 | 641 | 9.99 | 6405.0 | 8.66 | 1.00 | 2016 (356.9) |
| costs_x3 | 641 | 9.35 | 5992.0 | 8.10 | 1.00 | 2016 (308.5) |

**GLD**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| costs_x2 | 744 | 2.10 | 1558.6 | 3.27 | 0.78 | 2017 (-208.6) |
| costs_x3 | 744 | -0.48 | -360.5 | -0.75 | 0.44 | 2018 (-383.7) |

**UNG**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| costs_x2 | 585 | 17.76 | 10391.3 | 7.61 | 1.00 | 2023 (608.7) |
| costs_x3 | 585 | 15.81 | 9251.2 | 6.76 | 1.00 | 2024 (284.6) |

## 2. Extra slippage on every entry and exit (losing direction)

**SPY**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| slip_0.01 | 351 | 6.08 | 2134.8 | 5.53 | 0.89 | 2017 (-8.7) |
| slip_0.02 | 351 | 5.40 | 1896.0 | 4.90 | 0.78 | 2017 (-41.5) |

**QQQ**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| slip_0.01 | 524 | 8.05 | 4221.0 | 7.15 | 0.89 | 2017 (-57.1) |
| slip_0.02 | 524 | 7.10 | 3722.7 | 6.29 | 0.89 | 2017 (-155.1) |

**IWM**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| slip_0.01 | 641 | 9.35 | 5992.0 | 8.10 | 1.00 | 2016 (308.5) |
| slip_0.02 | 641 | 8.06 | 5166.1 | 6.98 | 1.00 | 2016 (211.8) |

**GLD**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| slip_0.01 | 744 | 3.38 | 2518.2 | 5.30 | 0.78 | 2017 (-125.1) |
| slip_0.02 | 744 | 2.10 | 1558.6 | 3.27 | 0.78 | 2017 (-208.6) |

**UNG**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| slip_0.01 | 585 | 15.81 | 9251.0 | 6.76 | 1.00 | 2024 (284.3) |
| slip_0.02 | 585 | 11.92 | 6970.6 | 5.06 | 0.89 | 2024 (-458.2) |

## 3. Extra stop-exit slippage

**SPY**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| stop_slip_2bps | 351 | 5.09 | 1787.7 | 4.62 | 0.89 | 2017 (-33.9) |
| stop_slip_5bps | 351 | 2.59 | 908.8 | 2.33 | 0.67 | 2017 (-120.9) |

**QQQ**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| stop_slip_2bps | 524 | 7.37 | 3863.2 | 6.53 | 0.89 | 2017 (-71.2) |
| stop_slip_5bps | 524 | 4.92 | 2579.1 | 4.33 | 0.78 | 2017 (-239.2) |

**IWM**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| stop_slip_2bps | 641 | 9.01 | 5776.1 | 7.79 | 1.00 | 2016 (323.3) |
| stop_slip_5bps | 641 | 6.57 | 4213.2 | 5.65 | 1.00 | 2016 (200.3) |

**GLD**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| stop_slip_2bps | 744 | 3.05 | 2267.8 | 4.78 | 0.78 | 2017 (-121.5) |
| stop_slip_5bps | 744 | 0.61 | 452.8 | 0.95 | 0.44 | 2017 (-241.6) |

**UNG**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| stop_slip_2bps | 585 | 18.07 | 10569.1 | 7.74 | 1.00 | 2017 (626.8) |
| stop_slip_5bps | 585 | 15.60 | 9125.9 | 6.68 | 1.00 | 2017 (524.7) |

## 4. Entry one bar late

| ETF | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| SPY | 296 | 6.30 | 1865.5 | 5.24 | 1.00 | 2016 (36.4) |
| QQQ | 393 | 9.18 | 3608.6 | 6.63 | 1.00 | 2017 (130.3) |
| IWM | 481 | 12.07 | 5803.7 | 8.79 | 1.00 | 2017 (234.7) |
| GLD | 565 | 3.97 | 2243.6 | 5.79 | 0.78 | 2017 (-73.5) |
| UNG | 475 | 19.71 | 9363.5 | 7.32 | 1.00 | 2017 (504.4) |

## 5. Neighbouring settings (one change at a time)

**SPY**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| pair_1.75x | 534 | 6.42 | 3430.6 | 7.44 | 1.00 | 2017 (90.7) |
| pair_2.25x | 241 | 7.30 | 1758.3 | 4.98 | 0.78 | 2017 (-17.1) |
| near_0.15 | 357 | 6.42 | 2290.3 | 6.17 | 1.00 | 2017 (14.9) |
| near_0.35 | 346 | 6.55 | 2267.8 | 6.01 | 1.00 | 2017 (27.6) |
| window_2-18 | 340 | 6.25 | 2125.3 | 5.85 | 1.00 | 2017 (32.4) |
| window_2-30 | 354 | 6.66 | 2357.5 | 6.10 | 1.00 | 2017 (24.1) |
| avg_14 | 311 | 7.60 | 2363.7 | 6.14 | 1.00 | 2016 (18.3) |
| avg_30 | 382 | 6.56 | 2506.7 | 6.22 | 1.00 | 2017 (25.4) |

**QQQ**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| pair_1.75x | 735 | 9.62 | 7072.1 | 10.19 | 1.00 | 2017 (121.7) |
| pair_2.25x | 386 | 7.86 | 3032.1 | 6.71 | 1.00 | 2017 (9.2) |
| near_0.15 | 524 | 8.32 | 4361.1 | 7.71 | 1.00 | 2017 (38.6) |
| near_0.35 | 515 | 8.88 | 4571.8 | 7.84 | 1.00 | 2017 (30.8) |
| window_2-18 | 507 | 8.47 | 4294.8 | 7.47 | 1.00 | 2017 (9.0) |
| window_2-30 | 531 | 9.22 | 4894.4 | 8.18 | 1.00 | 2017 (40.8) |
| avg_14 | 466 | 7.69 | 3584.2 | 7.07 | 1.00 | 2017 (25.3) |
| avg_30 | 593 | 8.74 | 5182.5 | 8.67 | 1.00 | 2017 (48.2) |

**IWM**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| pair_1.75x | 849 | 10.83 | 9192.7 | 10.97 | 1.00 | 2018 (598.8) |
| pair_2.25x | 497 | 11.10 | 5517.8 | 8.44 | 1.00 | 2018 (337.8) |
| near_0.15 | 656 | 10.60 | 6950.0 | 9.41 | 1.00 | 2016 (400.5) |
| near_0.35 | 635 | 10.43 | 6620.6 | 8.94 | 1.00 | 2016 (403.9) |
| window_2-18 | 627 | 9.61 | 6025.5 | 8.82 | 1.00 | 2016 (405.3) |
| window_2-30 | 646 | 10.77 | 6956.7 | 9.35 | 1.00 | 2016 (405.3) |
| avg_14 | 579 | 10.51 | 6087.4 | 8.60 | 1.00 | 2016 (333.7) |
| avg_30 | 727 | 10.93 | 7948.9 | 10.22 | 1.00 | 2016 (378.2) |

**GLD**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| pair_1.75x | 877 | 5.04 | 4424.3 | 8.01 | 0.89 | 2018 (-58.0) |
| pair_2.25x | 583 | 5.08 | 2962.0 | 6.70 | 0.89 | 2017 (-49.2) |
| near_0.15 | 766 | 4.87 | 3729.4 | 7.72 | 0.89 | 2017 (-27.3) |
| near_0.35 | 731 | 4.59 | 3353.4 | 7.08 | 0.78 | 2017 (-58.0) |
| window_2-18 | 722 | 4.26 | 3078.5 | 6.91 | 0.78 | 2017 (-66.2) |
| window_2-30 | 750 | 4.73 | 3546.7 | 7.47 | 0.89 | 2017 (-41.5) |
| avg_14 | 676 | 5.06 | 3418.5 | 6.90 | 0.78 | 2017 (-56.2) |
| avg_30 | 783 | 5.15 | 4034.8 | 7.69 | 0.78 | 2017 (-93.2) |

**UNG**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| pair_1.75x | 755 | 18.10 | 13664.6 | 9.30 | 1.00 | 2024 (573.1) |
| pair_2.25x | 395 | 16.09 | 6354.5 | 5.74 | 1.00 | 2023 (223.6) |
| near_0.15 | 589 | 19.20 | 11311.6 | 8.27 | 1.00 | 2017 (694.8) |
| near_0.35 | 571 | 20.10 | 11477.6 | 8.52 | 1.00 | 2023 (687.3) |
| window_2-18 | 559 | 17.86 | 9984.3 | 7.77 | 1.00 | 2023 (373.9) |
| window_2-30 | 591 | 19.67 | 11625.3 | 8.46 | 1.00 | 2017 (672.5) |
| avg_14 | 559 | 17.82 | 9959.0 | 7.70 | 1.00 | 2024 (65.2) |
| avg_30 | 497 | 16.75 | 8324.2 | 6.66 | 1.00 | 2023 (314.3) |

## Extra: combined costs x2 + $0.01 slippage + 2 bps stop slippage

| ETF | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| SPY | 351 | 4.07 | 1429.4 | 3.68 | 0.67 | 2017 (-83.1) |
| QQQ | 524 | 5.95 | 3115.8 | 5.25 | 0.89 | 2017 (-218.1) |
| IWM | 641 | 7.08 | 4537.1 | 6.12 | 1.00 | 2016 (178.2) |
| GLD | 744 | -0.82 | -610.9 | -1.28 | 0.44 | 2018 (-379.0) |
| UNG | 585 | 12.22 | 7148.8 | 5.20 | 0.89 | 2024 (-186.9) |

## Extra: fill artifact removed (skip trades whose entry is already past the protective stop)

**SPY**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| skip_entry_past_stop | 186 | -1.55 | -287.9 | -1.54 | 0.33 | 2017 (-95.3) |
| skip_entry_past_stop_combined | 186 | -3.95 | -734.1 | -3.75 | 0.22 | 2016 (-161.6) |

**QQQ**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| skip_entry_past_stop | 303 | -1.60 | -484.2 | -1.57 | 0.33 | 2017 (-231.6) |
| skip_entry_past_stop_combined | 303 | -4.39 | -1329.9 | -4.16 | 0.11 | 2017 (-382.8) |

**IWM**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| skip_entry_past_stop | 347 | -3.43 | -1190.0 | -3.18 | 0.22 | 2024 (-360.3) |
| skip_entry_past_stop_combined | 347 | -6.65 | -2307.4 | -5.99 | 0.00 | 2024 (-515.4) |

**GLD**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| skip_entry_past_stop | 374 | -3.77 | -1410.0 | -7.72 | 0.00 | 2021 (-248.9) |
| skip_entry_past_stop_combined | 374 | -8.91 | -3333.7 | -16.75 | 0.00 | 2021 (-555.7) |

**UNG**

| case | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| skip_entry_past_stop | 293 | -5.84 | -1711.0 | -3.26 | 0.11 | 2024 (-577.1) |
| skip_entry_past_stop_combined | 293 | -13.12 | -3844.2 | -6.90 | 0.00 | 2024 (-1213.7) |

## 6. Other ETFs, base rule

| ETF | trades | net bps/trade | total bps | t | share yrs > 0 | worst year (bps) |
|---|---|---|---|---|---|---|
| XLK (half-spread $0.015) | 502 | 2.50 | 1254.1 | 1.77 | 0.44 | 2016 (-692.2) |
| XLF (half-spread $0.005) | 479 | -2.65 | -1266.8 | -2.01 | 0.22 | 2016 (-563.7) |
| XLE (half-spread $0.01) | 660 | -0.82 | -542.3 | -0.54 | 0.44 | 2020 (-1311.9) |

## 7. Order risk (1,000 shuffles of the base-case trade order, seed fixed)

| ETF | real-order max DD bps | shuffled median DD | shuffled 95th-pct DD | real longest losing streak | shuffled median streak | shuffled 95th-pct streak | total bps |
|---|---|---|---|---|---|---|---|
| SPY | 84.8 | 64.6 | 98.6 | 6 | 6 | 8 | 2373.7 |
| QQQ | 88.5 | 90.7 | 135.9 | 9 | 6 | 9 | 4719.3 |
| IWM | 125.1 | 118.1 | 179.5 | 5 | 6 | 9 | 6818.0 |
| GLD | 76.2 | 91.4 | 143.5 | 5 | 7 | 11 | 3477.8 |
| UNG | 301.0 | 194.1 | 285.9 | 6 | 6 | 8 | 11531.3 |
| XLK | 2444.0 | 413.7 | 641.9 | 22 | 9 | 13 | 1254.1 |
| XLF | 1896.1 | 1475.9 | 1820.3 | 18 | 11 | 17 | -1266.8 |
| XLE | 3247.0 | 1325.8 | 1920.7 | 13 | 11 | 15 | -542.3 |

## 8. Concentration (base case)

| ETF | total bps | best 5% (n) share | total without best 5% | bps/trade without | best 10 days share | total without best 10 days | bps/trade without |
|---|---|---|---|---|---|---|---|
| SPY | 2373.7 | 0.56 (18) | 1056.0 | 3.17 | 0.41 | 1407.9 | 4.13 |
| QQQ | 4719.3 | 0.51 (27) | 2301.1 | 4.63 | 0.26 | 3489.7 | 6.79 |
| IWM | 6818.0 | 0.49 (33) | 3487.5 | 5.74 | 0.21 | 5379.8 | 8.53 |
| GLD | 3477.8 | 0.63 (38) | 1275.2 | 1.81 | 0.26 | 2561.9 | 3.49 |
| UNG | 11531.3 | 0.48 (30) | 5935.4 | 10.69 | 0.24 | 8798.1 | 15.30 |
| XLK | 1254.1 | 2.02 (26) | -1282.9 | -2.69 | 1.05 | -61.7 | -0.12 |
| XLF | -1266.8 | n/a (24) | -3284.1 | -7.22 | n/a | -2372.3 | -5.06 |
| XLE | -542.3 | n/a (33) | -4165.5 | -6.64 | n/a | -2027.6 | -3.12 |
| BASE5_COMBINED | 28920.1 | 0.56 (143) | 12635.7 | 4.68 | 0.11 | 25684.7 | 9.12 |

Shares are n/a when the total is not positive. BASE5_COMBINED pools the five base ETFs by date.

## Verdict

**Edge under harsher, realistic conditions** (judged on the combined case: costs x2, $0.01 extra slippage on entry and exit, 2 bps extra on stop exits; and on the late entry):
- Still positive: SPY (4.07 bps/trade, t=3.68, late entry 6.30); QQQ (5.95 bps/trade, t=5.25, late entry 9.18); IWM (7.08 bps/trade, t=6.12, late entry 12.07); UNG (12.22 bps/trade, t=5.20, late entry 19.71).
- Not positive: GLD (-0.82 bps/trade, t=-1.28, late entry 3.97).

**Knife-edge check on the settings** (8 neighbouring settings per ETF):
- SPY: base 6.76 bps/trade; 8/8 neighbours positive, median 6.56, worst window_2-18 6.25. Robust to these nudges.
- QQQ: base 9.01 bps/trade; 8/8 neighbours positive, median 8.61, worst avg_14 7.69. Robust to these nudges.
- IWM: base 10.64 bps/trade; 8/8 neighbours positive, median 10.68, worst window_2-18 9.61. Robust to these nudges.
- GLD: base 4.67 bps/trade; 8/8 neighbours positive, median 4.96, worst window_2-18 4.26. Robust to these nudges.
- UNG: base 19.71 bps/trade; 8/8 neighbours positive, median 17.98, worst pair_2.25x 16.09. Robust to these nudges.

**Other worries** (flags raised by fixed thresholds):
- SPY: 165 trades enter already past their stop and book 2661.6 bps that a real order could not get; without them -1.55 bps/trade (t=-1.54).
- QQQ: 221 trades enter already past their stop and book 5203.5 bps that a real order could not get; without them -1.60 bps/trade (t=-1.57).
- IWM: 294 trades enter already past their stop and book 8008.0 bps that a real order could not get; without them -3.43 bps/trade (t=-3.18).
- GLD: 370 trades enter already past their stop and book 4887.8 bps that a real order could not get; without them -3.77 bps/trade (t=-7.72).
- UNG: 292 trades enter already past their stop and book 13242.2 bps that a real order could not get; without them -5.84 bps/trade (t=-3.26).

Read these flags as prompts to look at the tables, not as a final judgement; the text above is produced by fixed rules from the numbers.

## Readings of the spec used here

- The bar series holds every regular-hours bar loaded (2016-2024), including days with fewer than 75 bars; such days feed the average range and the 'previous bar' but are never traded.
- Bars are counted by position in that series (missing bars are simply absent): 'j-1', 'j-2', '2 to 24 bars after' and 'the next bar' are series positions, not clock slots.
- The 22nd-bar rule (index >= avg length + 1, so 22nd for 20) skips such a bar rather than ending the day's pair walk; it only touches the first day of data.
- Pair walk and signal search stop at the first bar that is not today's, starts after 14:55, or is the day's last bar.
- Prices are compared with a 1e-9 tolerance so cent steps are not lost to float error.
- If the 15:55 bar is missing the trade exits at the close of the last bar held (reason close_fallback).
- Late entry: the same signal; the stop order is live only on the second bar after the signal bar, which must exist today and start before 15:55; management starts at that bar.
- Slippage stresses change only the fill and exit prices used for P&L, not which trades are taken; cost stays 2 x half-spread / filled entry. Stop slippage in bps applies to exits by the protective stop only.
- Neighbour settings for the average length move the 22nd-bar rule with it (avg length + 2).
- Share of years positive counts every design year with a file, so a year with no trades counts as not positive.
- Best 10 days per ETF equal its best 10 trades (one trade a day); BASE5_COMBINED pools ETFs by date.
- The combined case (costs x2 + $0.01 + 2 bps stop) is an extra, not in the brief.
