# Q60f_5 flaw-hunt measures (design years 2016-2024 only)

Net bps a trade after the lab's costs unless stated. Same signals in every row; only fills and costs change.

## Reproduction and harsher fills

| ETF | Lab: trades, net | Ours: trades, net | Variant | Trades | Net bps a trade | Win | t |
|---|---|---|---|---|---|---|---|
| SPY | 350, 6.54 | 350, 6.54 (match) | base (lab rules) | 350 | 6.54 | 0.614 | 6.07 |
|  |  |  | target capped at target | 350 | 6.2 | 0.609 | 5.79 |
|  |  |  | lab stop slippage bps added | 350 | 4.71 | 0.503 | 4.36 |
|  |  |  | +1 cent on entry | 346 | 6.28 | 0.601 | 5.77 |
|  |  |  | +2 cents on entry | 341 | 6.03 | 0.587 | 5.45 |
|  |  |  | +3 cents on entry | 334 | 5.99 | 0.572 | 5.35 |
|  |  |  | double spread | 350 | 6.2 | 0.6 | 5.75 |
|  |  |  | real ticks (cents x adjustment factor) | 350 | 6.54 | 0.614 | 6.07 |
|  |  |  | real ticks + lab stop slippage + capped target | 350 | 4.37 | 0.491 | 4.07 |
|  |  |  | no cent frictions (tick, slip, spread = 0) | 380 | 7.54 | 0.637 | 7.47 |
|  |  |  | FIX: skip trades whose stop is on the profit side | 185 | -1.51 | 0.314 | -1.49 |
|  |  |  | FIX + capped target | 185 | -2.15 | 0.303 | -2.25 |
|  |  |  | FIX + real ticks + lab stop slippage + capped target | 185 | -3.84 | 0.276 | -3.92 |
| QQQ | 532, 8.82 | 532, 8.82 (match) | base (lab rules) | 532 | 8.82 | 0.581 | 7.98 |
|  |  |  | target capped at target | 532 | 7.96 | 0.577 | 7.3 |
|  |  |  | lab stop slippage bps added | 532 | 7.0 | 0.521 | 6.32 |
|  |  |  | +1 cent on entry | 518 | 8.68 | 0.573 | 7.67 |
|  |  |  | +2 cents on entry | 513 | 8.26 | 0.554 | 7.24 |
|  |  |  | +3 cents on entry | 502 | 7.98 | 0.544 | 6.84 |
|  |  |  | double spread | 532 | 8.34 | 0.57 | 7.54 |
|  |  |  | real ticks (cents x adjustment factor) | 534 | 8.68 | 0.579 | 7.86 |
|  |  |  | real ticks + lab stop slippage + capped target | 534 | 6.01 | 0.502 | 5.51 |
|  |  |  | no cent frictions (tick, slip, spread = 0) | 568 | 10.57 | 0.636 | 9.98 |
|  |  |  | FIX: skip trades whose stop is on the profit side | 305 | -1.51 | 0.315 | -1.49 |
|  |  |  | FIX + capped target | 305 | -3.0 | 0.308 | -3.31 |
|  |  |  | FIX + real ticks + lab stop slippage + capped target | 305 | -4.85 | 0.266 | -5.25 |
| IWM | 646, 10.5 | 646, 10.5 (match) | base (lab rules) | 646 | 10.5 | 0.619 | 9.19 |
|  |  |  | target capped at target | 646 | 9.82 | 0.615 | 8.62 |
|  |  |  | lab stop slippage bps added | 646 | 7.78 | 0.562 | 6.8 |
|  |  |  | +1 cent on entry | 631 | 10.19 | 0.615 | 8.75 |
|  |  |  | +2 cents on entry | 631 | 9.5 | 0.591 | 8.16 |
|  |  |  | +3 cents on entry | 621 | 9.25 | 0.586 | 7.88 |
|  |  |  | double spread | 646 | 9.85 | 0.607 | 8.63 |
|  |  |  | real ticks (cents x adjustment factor) | 651 | 10.5 | 0.624 | 9.25 |
|  |  |  | real ticks + lab stop slippage + capped target | 651 | 7.11 | 0.547 | 6.28 |
|  |  |  | no cent frictions (tick, slip, spread = 0) | 702 | 13.54 | 0.685 | 12.35 |
|  |  |  | FIX: skip trades whose stop is on the profit side | 348 | -3.33 | 0.342 | -3.11 |
|  |  |  | FIX + capped target | 348 | -4.6 | 0.333 | -4.55 |
|  |  |  | FIX + real ticks + lab stop slippage + capped target | 349 | -7.05 | 0.298 | -6.84 |
| GLD | 743, 4.56 | 743, 4.56 (match) | base (lab rules) | 743 | 4.56 | 0.55 | 7.21 |
|  |  |  | target capped at target | 743 | 4.2 | 0.522 | 6.66 |
|  |  |  | lab stop slippage bps added | 743 | 1.84 | 0.452 | 2.91 |
|  |  |  | +1 cent on entry | 718 | 4.2 | 0.542 | 6.46 |
|  |  |  | +2 cents on entry | 695 | 3.87 | 0.521 | 5.8 |
|  |  |  | +3 cents on entry | 682 | 3.42 | 0.499 | 5.05 |
|  |  |  | double spread | 743 | 1.98 | 0.445 | 3.13 |
|  |  |  | real ticks (cents x adjustment factor) | 805 | 8.71 | 0.732 | 14.55 |
|  |  |  | real ticks + lab stop slippage + capped target | 805 | 5.6 | 0.6 | 9.36 |
|  |  |  | no cent frictions (tick, slip, spread = 0) | 841 | 8.72 | 0.73 | 14.96 |
|  |  |  | FIX: skip trades whose stop is on the profit side | 375 | -3.75 | 0.285 | -7.72 |
|  |  |  | FIX + capped target | 375 | -4.46 | 0.229 | -9.98 |
|  |  |  | FIX + real ticks + lab stop slippage + capped target | 370 | -2.89 | 0.346 | -6.17 |
| UNG | 578, 19.52 | 578, 19.52 (match) | base (lab rules) | 578 | 19.52 | 0.623 | 8.3 |
|  |  |  | target capped at target | 578 | 17.94 | 0.614 | 7.69 |
|  |  |  | lab stop slippage bps added | 578 | 10.44 | 0.517 | 4.43 |
|  |  |  | +1 cent on entry | 555 | 18.7 | 0.616 | 7.67 |
|  |  |  | +2 cents on entry | 553 | 17.06 | 0.599 | 7.0 |
|  |  |  | +3 cents on entry | 544 | 16.03 | 0.581 | 6.51 |
|  |  |  | double spread | 578 | 17.57 | 0.595 | 7.46 |
|  |  |  | real ticks (cents x adjustment factor) | 605 | 21.87 | 0.653 | 9.58 |
|  |  |  | real ticks + lab stop slippage + capped target | 605 | 11.11 | 0.512 | 4.91 |
|  |  |  | no cent frictions (tick, slip, spread = 0) | 703 | 25.09 | 0.68 | 11.9 |
|  |  |  | FIX: skip trades whose stop is on the profit side | 294 | -5.76 | 0.35 | -3.23 |
|  |  |  | FIX + capped target | 294 | -8.89 | 0.333 | -5.89 |
|  |  |  | FIX + real ticks + lab stop slippage + capped target | 303 | -14.65 | 0.284 | -9.41 |

## Effective tick factor (adjusted price step / $0.01) by year

A factor of 4 means the data's prices are 4x the traded prices (a 1-for-4 reverse split adjusted back): the lab's $0.01 ticks and $0.005 half-spread are then a quarter of the real ones.

- SPY: 2016 1.0 (1.0-1.0), 2017 1.0 (1.0-1.0), 2018 1.0 (1.0-1.0), 2019 1.0 (1.0-1.0), 2020 1.0 (1.0-1.0), 2021 1.0 (1.0-1.0), 2022 1.0 (1.0-1.0), 2023 1.0 (1.0-1.0), 2024 1.0 (1.0-1.0)
- QQQ: 2016 1.0 (1.0-1.0), 2017 1.0 (1.0-1.0), 2018 1.0 (1.0-1.0), 2019 1.0 (1.0-1.0), 2020 1.0 (1.0-1.0), 2021 1.0 (1.0-1.0), 2022 1.0 (1.0-1.0), 2023 1.0 (1.0-1.0), 2024 1.0 (1.0-1.0)
- IWM: 2016 1.0 (1.0-1.0), 2017 1.0 (1.0-1.0), 2018 1.0 (1.0-1.0), 2019 1.0 (1.0-1.0), 2020 1.0 (1.0-1.0), 2021 1.0 (1.0-1.0), 2022 1.0 (1.0-1.0), 2023 1.0 (1.0-1.0), 2024 1.0 (1.0-1.0)
- GLD: 2016 0.05 (0.05-0.05), 2017 0.05 (0.05-0.05), 2018 0.06 (0.05-0.07), 2019 0.05 (0.04-0.06), 2020 0.05 (0.045-0.06), 2021 0.05 (0.05-0.06), 2022 0.05 (0.05-0.06), 2023 0.05 (0.04-0.05), 2024 0.05 (0.05-0.06)
- UNG: 2016 1.0 (1.0-1.0), 2017 1.0 (1.0-1.0), 2018 1.0 (1.0-1.0), 2019 1.0 (1.0-1.0), 2020 1.0 (1.0-1.0), 2021 1.0 (1.0-1.0), 2022 1.0 (1.0-1.0), 2023 1.0 (1.0-1.0), 2024 0.05 (0.04-1.0)

## Where the money comes from (base rules)

- SPY: STOP ON THE PROFIT SIDE OF THE ENTRY: 165 trades (47.1%), 15.57 bps a trade, win 0.952, 112.2% of all net bps; the other trades -1.51 bps a trade. By year: {'2016': 17, '2017': 14, '2018': 19, '2019': 27, '2020': 12, '2021': 24, '2022': 20, '2023': 17, '2024': 15}
- SPY: exits stop_entry_bar 73.4% (90.0% of net); stop_later 9.7% (-17.1% of net); target 11.1% (19.0% of net); target_beyond 5.4% (8.3% of net); close_1555 0.3% (-0.2% of net). Bonus from exiting beyond the target at a bar open: 119.6 bps (5.2% of net). Entry filled at a bar open: 0.0%. Open pair (yesterday's last bar + today's first): 22.9% of trades, 6.01 bps a trade vs 6.7 for the rest.
  - By volatility at the signal (20-bar average range in bps): low 6.18 bps -> net 0.8; mid 9.91 bps -> net 4.91; high 19.36 bps -> net 13.79
- QQQ: STOP ON THE PROFIT SIDE OF THE ENTRY: 227 trades (42.7%), 22.69 bps a trade, win 0.938, 109.8% of all net bps; the other trades -1.51 bps a trade. By year: {'2016': 19, '2017': 28, '2018': 24, '2019': 24, '2020': 17, '2021': 30, '2022': 32, '2023': 31, '2024': 22}
- QQQ: exits stop_entry_bar 71.6% (82.3% of net); stop_later 10.0% (-14.0% of net); target 10.2% (17.7% of net); target_beyond 8.3% (14.0% of net); close_1555 0.0% (0.0% of net). Bonus from exiting beyond the target at a bar open: 454.2 bps (9.7% of net). Entry filled at a bar open: 0.4%. Open pair (yesterday's last bar + today's first): 17.3% of trades, 7.77 bps a trade vs 9.03 for the rest.
  - By volatility at the signal (20-bar average range in bps): low 9.17 bps -> net 0.76; mid 13.91 bps -> net 5.64; high 24.67 bps -> net 19.98
- IWM: STOP ON THE PROFIT SIDE OF THE ENTRY: 298 trades (46.1%), 26.65 bps a trade, win 0.943, 117.1% of all net bps; the other trades -3.33 bps a trade. By year: {'2016': 23, '2017': 34, '2018': 29, '2019': 34, '2020': 27, '2021': 30, '2022': 31, '2023': 47, '2024': 43}
- IWM: exits stop_entry_bar 72.0% (90.5% of net); stop_later 9.1% (-17.6% of net); target 11.5% (15.9% of net); target_beyond 7.4% (11.2% of net); close_1555 0.0% (0.0% of net). Bonus from exiting beyond the target at a bar open: 439.6 bps (6.5% of net). Entry filled at a bar open: 1.1%. Open pair (yesterday's last bar + today's first): 12.8% of trades, 11.13 bps a trade vs 10.4 for the rest.
  - By volatility at the signal (20-bar average range in bps): low 11.88 bps -> net 5.67; mid 17.28 bps -> net 8.53; high 25.34 bps -> net 17.26
- GLD: STOP ON THE PROFIT SIDE OF THE ENTRY: 368 trades (49.5%), 13.03 bps a trade, win 0.821, 141.5% of all net bps; the other trades -3.75 bps a trade. By year: {'2016': 28, '2017': 18, '2018': 26, '2019': 49, '2020': 38, '2021': 51, '2022': 41, '2023': 65, '2024': 52}
- GLD: exits stop_entry_bar 74.0% (100.1% of net); stop_later 7.4% (-21.8% of net); target 10.5% (13.2% of net); target_beyond 7.7% (9.0% of net); close_1555 0.4% (-0.6% of net). Bonus from exiting beyond the target at a bar open: 264.7 bps (7.8% of net). Entry filled at a bar open: 1.6%. Open pair (yesterday's last bar + today's first): 7.5% of trades, 2.83 bps a trade vs 4.7 for the rest.
  - By volatility at the signal (20-bar average range in bps): low 6.02 bps -> net -0.77; mid 8.73 bps -> net 3.32; high 12.54 bps -> net 11.08
- UNG: STOP ON THE PROFIT SIDE OF THE ENTRY: 284 trades (49.1%), 45.7 bps a trade, win 0.905, 115.0% of all net bps; the other trades -5.76 bps a trade. By year: {'2016': 21, '2017': 21, '2018': 47, '2019': 49, '2020': 39, '2021': 31, '2022': 37, '2023': 14, '2024': 25}
- UNG: exits stop_entry_bar 69.9% (95.9% of net); stop_later 11.8% (-18.9% of net); target 10.0% (11.1% of net); target_beyond 7.8% (11.5% of net); close_1555 0.5% (0.3% of net). Bonus from exiting beyond the target at a bar open: 918.3 bps (8.1% of net). Entry filled at a bar open: 14.9%. Open pair (yesterday's last bar + today's first): 1.6% of trades, 15.54 bps a trade vs 19.59 for the rest.
  - By volatility at the signal (20-bar average range in bps): low 16.04 bps -> net 8.33; mid 28.59 bps -> net 16.8; high 48.29 bps -> net 33.31

## By year: price level, fixed-cent friction, volatility, result

| ETF | Year | Trades | Median adj. price | Fixed-cent friction bps | Median R20 bps | Gross | Net |
|---|---|---|---|---|---|---|---|
| SPY | 2016 | 38 | 179.29 | 1.66 | 9.49 | 2.51 | 1.95 |
| SPY | 2017 | 36 | 211.57 | 1.4 | 5.79 | 1.34 | 0.87 |
| SPY | 2018 | 32 | 241.9 | 1.24 | 9.68 | 8.76 | 8.34 |
| SPY | 2019 | 51 | 261.94 | 1.13 | 9.13 | 3.04 | 2.66 |
| SPY | 2020 | 36 | 298.5 | 1.0 | 15.54 | 10.03 | 9.7 |
| SPY | 2021 | 52 | 401.12 | 0.76 | 9.12 | 7.7 | 7.44 |
| SPY | 2022 | 35 | 381.62 | 0.78 | 19.78 | 17.46 | 17.19 |
| SPY | 2023 | 31 | 411.86 | 0.73 | 11.38 | 7.92 | 7.67 |
| SPY | 2024 | 39 | 528.09 | 0.56 | 8.94 | 5.44 | 5.25 |
| QQQ | 2016 | 42 | 102.54 | 2.87 | 11.84 | 6.51 | 5.56 |
| QQQ | 2017 | 68 | 132.38 | 2.29 | 8.93 | 1.28 | 0.51 |
| QQQ | 2018 | 54 | 160.16 | 1.85 | 12.6 | 7.43 | 6.81 |
| QQQ | 2019 | 63 | 178.48 | 1.66 | 11.18 | 5.89 | 5.34 |
| QQQ | 2020 | 48 | 242.59 | 1.24 | 18.51 | 3.76 | 3.35 |
| QQQ | 2021 | 72 | 343.38 | 0.88 | 14.16 | 12.17 | 11.88 |
| QQQ | 2022 | 63 | 293.22 | 1.01 | 27.6 | 26.21 | 25.87 |
| QQQ | 2023 | 63 | 352.0 | 0.89 | 16.59 | 13.04 | 12.75 |
| QQQ | 2024 | 59 | 457.46 | 0.64 | 13.54 | 4.77 | 4.56 |
| IWM | 2016 | 48 | 102.1 | 2.96 | 14.88 | 8.23 | 7.25 |
| IWM | 2017 | 71 | 124.26 | 2.37 | 11.88 | 9.57 | 8.78 |
| IWM | 2018 | 53 | 141.65 | 2.09 | 13.05 | 8.55 | 7.86 |
| IWM | 2019 | 74 | 140.99 | 2.11 | 13.58 | 11.71 | 11.0 |
| IWM | 2020 | 66 | 142.17 | 2.16 | 23.6 | 11.73 | 11.01 |
| IWM | 2021 | 76 | 208.56 | 1.43 | 20.49 | 12.49 | 12.02 |
| IWM | 2022 | 63 | 175.46 | 1.7 | 25.49 | 17.68 | 17.11 |
| IWM | 2023 | 99 | 175.88 | 1.72 | 19.16 | 11.24 | 10.66 |
| IWM | 2024 | 96 | 201.39 | 1.45 | 17.93 | 8.88 | 8.4 |
| GLD | 2016 | 53 | 120.03 | 5.04 | 9.21 | 7.16 | 3.8 |
| GLD | 2017 | 50 | 119.82 | 5.01 | 7.23 | 2.88 | -0.46 |
| GLD | 2018 | 56 | 119.69 | 5.0 | 5.99 | 3.21 | -0.12 |
| GLD | 2019 | 94 | 132.91 | 4.61 | 6.73 | 6.19 | 3.12 |
| GLD | 2020 | 74 | 166.95 | 3.64 | 11.62 | 10.45 | 8.03 |
| GLD | 2021 | 115 | 167.71 | 3.57 | 9.11 | 5.34 | 2.96 |
| GLD | 2022 | 88 | 168.19 | 3.58 | 10.71 | 8.77 | 6.38 |
| GLD | 2023 | 104 | 180.52 | 3.33 | 8.38 | 10.74 | 8.52 |
| GLD | 2024 | 109 | 220.57 | 2.75 | 8.6 | 6.81 | 4.98 |
| UNG | 2016 | 49 | 126.16 | 2.42 | 29.14 | 20.82 | 20.02 |
| UNG | 2017 | 45 | 107.36 | 2.72 | 25.8 | 16.35 | 15.44 |
| UNG | 2018 | 93 | 94.68 | 3.08 | 13.64 | 17.28 | 16.26 |
| UNG | 2019 | 86 | 84.42 | 3.52 | 19.64 | 18.18 | 17.0 |
| UNG | 2020 | 76 | 49.54 | 5.95 | 34.31 | 16.59 | 14.6 |
| UNG | 2021 | 70 | 49.32 | 6.12 | 24.59 | 16.2 | 14.16 |
| UNG | 2022 | 68 | 88.4 | 3.45 | 53.7 | 42.88 | 41.73 |
| UNG | 2023 | 33 | 27.97 | 10.07 | 46.39 | 25.16 | 21.8 |
| UNG | 2024 | 58 | 15.18 | 19.2 | 37.42 | 23.25 | 16.85 |

## The 75-of-78-bars filter

| ETF | Year | Sessions | 78 bars | 75-77 | Dropped (<75) | Dropped with bars to 14:55 | Trades the rule would take there | Their net bps |
|---|---|---|---|---|---|---|---|---|
| SPY | 2016 | 252 | 250 | 2 | 0 | 0 | 0 | 0 |
| SPY | 2017 | 251 | 249 | 2 | 0 | 0 | 0 | 0 |
| SPY | 2018 | 251 | 249 | 2 | 0 | 0 | 0 | 0 |
| SPY | 2019 | 252 | 249 | 2 | 1 | 0 | 0 | 0 |
| SPY | 2020 | 253 | 247 | 6 | 0 | 0 | 0 | 0 |
| SPY | 2021 | 252 | 252 | 0 | 0 | 0 | 0 | 0 |
| SPY | 2022 | 251 | 250 | 1 | 0 | 0 | 0 | 0 |
| SPY | 2023 | 250 | 248 | 1 | 1 | 1 | 0 | 0 |
| SPY | 2024 | 252 | 249 | 3 | 0 | 0 | 0 | 0 |
| QQQ | 2016 | 252 | 249 | 1 | 2 | 1 | 0 | 0 |
| QQQ | 2017 | 251 | 249 | 1 | 1 | 1 | 1 | -5.5 |
| QQQ | 2018 | 251 | 248 | 1 | 2 | 2 | 0 | 0 |
| QQQ | 2019 | 252 | 249 | 0 | 3 | 2 | 2 | -7.1 |
| QQQ | 2020 | 253 | 247 | 5 | 1 | 1 | 1 | 4.0 |
| QQQ | 2021 | 252 | 252 | 0 | 0 | 0 | 0 | 0 |
| QQQ | 2022 | 251 | 250 | 0 | 1 | 0 | 0 | 0 |
| QQQ | 2023 | 250 | 248 | 0 | 2 | 1 | 1 | -4.4 |
| QQQ | 2024 | 252 | 250 | 2 | 0 | 0 | 0 | 0 |
| IWM | 2016 | 252 | 250 | 1 | 1 | 0 | 0 | 0 |
| IWM | 2017 | 251 | 249 | 0 | 2 | 1 | 1 | 2.6 |
| IWM | 2018 | 251 | 248 | 0 | 3 | 2 | 1 | 9.4 |
| IWM | 2019 | 252 | 249 | 0 | 3 | 2 | 2 | 29.5 |
| IWM | 2020 | 253 | 247 | 4 | 2 | 1 | 0 | 0 |
| IWM | 2021 | 252 | 251 | 1 | 0 | 0 | 0 | 0 |
| IWM | 2022 | 251 | 250 | 0 | 1 | 0 | 0 | 0 |
| IWM | 2023 | 250 | 248 | 0 | 2 | 1 | 1 | 37.4 |
| IWM | 2024 | 252 | 249 | 1 | 2 | 2 | 1 | 3.4 |
| GLD | 2016 | 252 | 250 | 1 | 1 | 0 | 0 | 0 |
| GLD | 2017 | 251 | 249 | 0 | 2 | 1 | 0 | 0 |
| GLD | 2018 | 251 | 248 | 0 | 3 | 0 | 1 | -5.8 |
| GLD | 2019 | 252 | 249 | 0 | 3 | 1 | 0 | 0 |
| GLD | 2020 | 253 | 247 | 4 | 2 | 1 | 1 | 15.3 |
| GLD | 2021 | 252 | 251 | 0 | 1 | 1 | 1 | -3.6 |
| GLD | 2022 | 251 | 250 | 0 | 1 | 0 | 0 | 0 |
| GLD | 2023 | 250 | 248 | 0 | 2 | 0 | 2 | 11.5 |
| GLD | 2024 | 252 | 249 | 0 | 3 | 2 | 1 | 0.6 |
| UNG | 2016 | 252 | 243 | 8 | 1 | 0 | 0 | 0 |
| UNG | 2017 | 251 | 236 | 13 | 2 | 1 | 0 | 0 |
| UNG | 2018 | 251 | 221 | 27 | 3 | 0 | 0 | 0 |
| UNG | 2019 | 252 | 235 | 14 | 3 | 0 | 0 | 0 |
| UNG | 2020 | 253 | 247 | 4 | 2 | 1 | 0 | 0 |
| UNG | 2021 | 252 | 232 | 19 | 1 | 1 | 0 | 0 |
| UNG | 2022 | 251 | 250 | 0 | 1 | 1 | 0 | 0 |
| UNG | 2023 | 250 | 248 | 1 | 1 | 1 | 0 | 0 |
| UNG | 2024 | 252 | 249 | 0 | 3 | 0 | 0 | 0 |

## 5-minute files against 1-minute files

### SPY

| Year | Bars | Median 5m/1m price scale | Min | Max | % bars no minutes | % close mismatch > 2 bp | % 5m high above minutes | % 5m low below minutes |
|---|---|---|---|---|---|---|---|---|
| 2016 | 19654 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2017 | 19575 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2018 | 19574 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2019 | 19640 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2020 | 19722 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2021 | 19656 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2022 | 19575 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2023 | 19492 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2024 | 19652 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |

- lab_replay: 350 trades, net 6.95 bps a trade (same trades on 5-min: 6.54), win 0.646, dropped {}; without profit-side stops {'n': 185, 'net_per_trade': -0.73}; by year 2016 +79, 2017 +29, 2018 +267, 2019 +131, 2020 +374, 2021 +415, 2022 +703, 2023 +211, 2024 +225
- lab_replay_minutes_rescaled_to_5min: 350 trades, net 6.95 bps a trade (same trades on 5-min: 6.54), win 0.646, dropped {}; without profit-side stops {'n': 185, 'net_per_trade': -0.73}; by year 2016 +79, 2017 +29, 2018 +267, 2019 +131, 2020 +374, 2021 +415, 2022 +703, 2023 +211, 2024 +225
- replay_rescaled_target_capped: 350 trades, net 6.9 bps a trade (same trades on 5-min: 6.54), win 0.643, dropped {}; without profit-side stops {'n': 185, 'net_per_trade': -0.84}; by year 2016 +76, 2017 +29, 2018 +265, 2019 +131, 2020 +374, 2021 +411, 2022 +699, 2023 +211, 2024 +218
- lab reported: {'trades': 350, 'net_per_trade': 7.0}

### QQQ

| Year | Bars | Median 5m/1m price scale | Min | Max | % bars no minutes | % close mismatch > 2 bp | % 5m high above minutes | % 5m low below minutes |
|---|---|---|---|---|---|---|---|---|
| 2016 | 19629 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2017 | 19565 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2018 | 19565 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2019 | 19627 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2020 | 19720 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2021 | 19656 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2022 | 19573 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2023 | 19490 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2024 | 19652 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |

- lab_replay: 532 trades, net 9.13 bps a trade (same trades on 5-min: 8.82), win 0.628, dropped {}; without profit-side stops {'n': 305, 'net_per_trade': -0.96}; by year 2016 +250, 2017 +129, 2018 +364, 2019 +351, 2020 +219, 2021 +908, 2022 +1573, 2023 +730, 2024 +335
- lab_replay_minutes_rescaled_to_5min: 532 trades, net 9.13 bps a trade (same trades on 5-min: 8.82), win 0.628, dropped {}; without profit-side stops {'n': 305, 'net_per_trade': -0.96}; by year 2016 +250, 2017 +129, 2018 +364, 2019 +351, 2020 +219, 2021 +908, 2022 +1573, 2023 +730, 2024 +335
- replay_rescaled_target_capped: 532 trades, net 9.01 bps a trade (same trades on 5-min: 8.82), win 0.624, dropped {}; without profit-side stops {'n': 305, 'net_per_trade': -1.16}; by year 2016 +241, 2017 +128, 2018 +362, 2019 +350, 2020 +210, 2021 +907, 2022 +1542, 2023 +722, 2024 +332
- lab reported: {'trades': 532, 'net_per_trade': 9.1}

### IWM

| Year | Bars | Median 5m/1m price scale | Min | Max | % bars no minutes | % close mismatch > 2 bp | % 5m high above minutes | % 5m low below minutes |
|---|---|---|---|---|---|---|---|---|
| 2016 | 19640 | 1.004057 | 1.004016 | 1.004103 | 0.0 | 100.0 | 12.281 | 15.932 |
| 2017 | 19537 | 1.004058 | 1.004015 | 1.004095 | 0.0 | 100.0 | 12.54 | 15.12 |
| 2018 | 19532 | 1.004057 | 1.004027 | 1.004089 | 0.0 | 100.0 | 15.226 | 13.803 |
| 2019 | 19602 | 1.004057 | 1.004021 | 1.004088 | 0.0 | 100.0 | 13.718 | 14.254 |
| 2020 | 19701 | 1.004056 | 1.004031 | 1.00408 | 0.0 | 100.0 | 15.045 | 12.984 |
| 2021 | 19655 | 1.004057 | 1.004038 | 1.004073 | 0.0 | 100.0 | 14.841 | 12.699 |
| 2022 | 19563 | 1.004057 | 1.00404 | 1.004076 | 0.0 | 100.0 | 13.285 | 13.75 |
| 2023 | 19474 | 1.004055 | 1.004037 | 1.00408 | 0.0 | 100.0 | 14.722 | 12.298 |
| 2024 | 19639 | 1.004057 | 1.004039 | 1.004076 | 0.0 | 100.0 | 13.697 | 13.31 |

- lab_replay: 337 trades, net 4.94 bps a trade (same trades on 5-min: 11.84), win 0.552, dropped {'no_entry_in_minutes': 309}; without profit-side stops {'n': 175, 'net_per_trade': 0.38}; by year 2016 -21, 2017 -6, 2018 +22, 2019 +180, 2020 +219, 2021 +305, 2022 +562, 2023 +201, 2024 +203
- lab_replay_minutes_rescaled_to_5min: 635 trades, net 11.09 bps a trade (same trades on 5-min: 10.2), win 0.66, dropped {'no_entry_in_minutes': 11}; without profit-side stops {'n': 346, 'net_per_trade': -1.73}; by year 2016 +372, 2017 +572, 2018 +362, 2019 +762, 2020 +822, 2021 +854, 2022 +1208, 2023 +1281, 2024 +809
- replay_rescaled_target_capped: 635 trades, net 10.91 bps a trade (same trades on 5-min: 10.2), win 0.657, dropped {'no_entry_in_minutes': 11}; without profit-side stops {'n': 346, 'net_per_trade': -2.06}; by year 2016 +369, 2017 +564, 2018 +348, 2019 +753, 2020 +817, 2021 +846, 2022 +1195, 2023 +1242, 2024 +792
- lab reported: {'trades': 337, 'net_per_trade': 4.9}

