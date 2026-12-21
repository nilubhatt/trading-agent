# Past-data test, 2026-12-21

Period: 2016-01-04 to 2026-12-18 (2757 sessions).

**The strategy is still the opening-range placeholder, so these figures test the machinery (data, rules, risk limits, logging), not a real trading edge.**

## Portfolio

- Net after spread and fees: $-9,816 (-9.8% of $100,000). SPY bought and held with $100,000: $327,257.
- Largest drop from a high: $9,975 (10.0%).
- Days with no trades at all: 2262 of 2757.
- Trades: 756, win rate 29%, average win $74, average loss $-48 (target at least $100 a win, risk about $100 a trade). Wins of $100 or more: 45. Losses worse than the $100 risk: 0 (stop slippage and gaps).
- 1% daily loss stop fired on 0 days. 10% drawdown halt fired on 2022-02-16T15:05:00+00:00; as live, trading then stays off until you reset it, so later years show no trades.

## By ETF (buy-and-hold = $50,000 held for the whole period)

| ETF | Group | Net | Buy-and-hold | Trades | Win rate | Days sat out |
|---|---|---|---|---|---|---|
| GLD | commodities | $0 | $111,946 | 0 | n/a | 17 |
| UNG | commodities | $-101 | $-46,376 | 11 | 46% | 14 |
| IWM | equity_index | $703 | $88,176 | 21 | 76% | 6 |
| QQQ | equity_index | $-577 | $285,180 | 38 | 40% | 10 |
| SPY | equity_index | $-400 | $163,629 | 30 | 40% | 25 |
| XLE | sectors | $-2,237 | $100,783 | 96 | 25% | 5 |
| XLF | sectors | $-5,554 | $96,964 | 418 | 26% | 8 |
| XLK | sectors | $-1,651 | $396,440 | 142 | 27% | 7 |

## By group

| Group | Net | Buy-and-hold | Trades |
|---|---|---|---|
| commodities | $-101 | $65,571 | 11 |
| equity_index | $-274 | $536,984 | 89 |
| sectors | $-9,442 | $594,187 | 656 |

## By year

| Year | Net | SPY buy-and-hold ($100k) | Trades | Win rate | Flat days | Largest drop |
|---|---|---|---|---|---|---|
| 2016 | $-899 | $13,311 | 49 | 24% | 212 of 252 | $1,057 |
| 2017 | $-47 | $20,899 | 20 | 45% | 233 of 251 | $193 |
| 2018 | $-1,799 | $-5,267 | 83 | 20% | 183 of 251 | $2,107 |
| 2019 | $-477 | $33,341 | 43 | 37% | 212 of 252 | $707 |
| 2020 | $-3,127 | $17,707 | 271 | 27% | 97 of 253 | $3,214 |
| 2021 | $-1,949 | $28,218 | 221 | 35% | 109 of 252 | $2,415 |
| 2022 | $-1,518 | $-18,407 | 69 | 23% | 221 of 251 | $1,750 |
| 2023 | $0 | $25,551 | 0 | n/a | 250 of 250 | $0 |
| 2024 | $0 | $25,703 | 0 | n/a | 252 of 252 | $0 |
| 2025 | $0 | $17,043 | 0 | n/a | 250 of 250 | $0 |
| 2026 | $0 | $7,251 | 0 | n/a | 243 of 243 | $0 |

## Each year as a fresh $100,000 account

The 10% drawdown halt ends the whole-period run for good, as it would live, so each year is also replayed on its own from a fresh account. This is where every year gets tested.

Years with a profit: 1 of 11. Years that beat SPY buy-and-hold: 2 of 11.

| Year | Net | SPY buy-and-hold | Equity index | Sectors | Commodities | Trades | Win rate | Days sat out | 1% day stops | 10% halt | Largest drop |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | $-899 | $13,311 | $-13 | $-894 | $8 | 49 | 24% | 212 of 252 | 0 | no | $1,057 |
| 2017 | $-42 | $20,899 | $-94 | $51 | $0 | 20 | 45% | 233 of 251 | 0 | no | $188 |
| 2018 | $-1,799 | $-5,267 | $-34 | $-1,765 | $0 | 83 | 20% | 183 of 251 | 0 | no | $2,107 |
| 2019 | $-673 | $33,341 | $-57 | $-616 | $0 | 39 | 33% | 216 of 252 | 0 | no | $707 |
| 2020 | $-3,127 | $17,707 | $-292 | $-2,695 | $-140 | 271 | 27% | 97 of 253 | 0 | no | $3,214 |
| 2021 | $-2,272 | $28,218 | $414 | $-2,710 | $23 | 215 | 34% | 112 of 252 | 0 | no | $2,415 |
| 2022 | $-6,044 | $-18,407 | $637 | $-6,596 | $-84 | 552 | 29% | 25 of 251 | 0 | no | $7,104 |
| 2023 | $-293 | $25,551 | $430 | $-683 | $-40 | 161 | 35% | 151 of 250 | 0 | no | $947 |
| 2024 | $477 | $25,703 | $-609 | $1,086 | $0 | 198 | 37% | 120 of 252 | 0 | no | $805 |
| 2025 | $-1,557 | $17,043 | $-567 | $-822 | $-169 | 302 | 36% | 82 of 250 | 0 | no | $1,879 |
| 2026 | $-3,930 | $7,251 | $-365 | $-3,491 | $-74 | 528 | 31% | 13 of 243 | 0 | no | $5,555 |

## Profit lock (Dec 16 lesson): on vs off

With the lock on, once the best open profit reaches 1x the risk budget the stop keeps half of it. Same years, same settings otherwise, each year a fresh account.

Total net with the lock: $-20,160; without: $-20,656. The lock did better in 6 of 11 years.

| Year | Net, lock on | Net, lock off | Largest drop, on | Largest drop, off | Win rate, on | Win rate, off |
|---|---|---|---|---|---|---|
| 2016 | $-899 | $-936 | $1,057 | $1,094 | 24% | 24% |
| 2017 | $-42 | $-42 | $188 | $188 | 45% | 45% |
| 2018 | $-1,799 | $-1,931 | $2,107 | $2,150 | 20% | 20% |
| 2019 | $-673 | $-673 | $707 | $707 | 33% | 33% |
| 2020 | $-3,127 | $-3,041 | $3,214 | $3,107 | 27% | 27% |
| 2021 | $-2,272 | $-2,241 | $2,415 | $2,312 | 34% | 34% |
| 2022 | $-6,044 | $-5,769 | $7,104 | $6,849 | 29% | 29% |
| 2023 | $-293 | $-314 | $947 | $961 | 35% | 35% |
| 2024 | $477 | $441 | $805 | $813 | 37% | 37% |
| 2025 | $-1,557 | $-2,138 | $1,879 | $2,380 | 36% | 36% |
| 2026 | $-3,930 | $-4,010 | $5,555 | $5,952 | 31% | 31% |

## Invariants (checked on every trade)

- All held: every trade risked no more than the per-trade budget, closed the same day, and no trade started after a daily stop or the drawdown halt.

## Replay check (past sessions rebuilt from their logged inputs)

- 20 of 20 sample sessions came out identical (62 decisions compared). Days: 2016-09-27, 2017-08-16, 2018-05-08, 2018-05-10, 2019-08-21, 2020-03-02, 2020-04-20, 2020-09-01, 2021-01-07, 2021-11-26, 2022-05-06, 2022-09-01, 2022-12-02, 2023-11-02, 2023-12-28, 2024-04-19, 2024-05-29, 2024-10-02, 2025-08-04, 2026-02-27.

## Random entries (last two years, same stops, sizing and risk gate)

| Group | Strategy net | Random median | Share of random runs beaten | Runs |
|---|---|---|---|---|
| equity_index | $-901 | $-470 | 26% | 100 |
| sectors | $-4,483 | $-1,319 | 0% | 100 |
| commodities | $-242 | $-119 | 34% | 100 |

A change only goes live if it beats random entries in at least 95% of runs, wins in at least 70% of years, and passes the overfitting checks (see knowledge-base/rules/decision-loop.md).
