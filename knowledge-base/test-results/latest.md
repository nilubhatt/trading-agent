# Past-data test, 2026-12-24

Period: 2016-01-04 to 2026-12-23 (2760 sessions).

**The strategy is still the opening-range placeholder, so these figures test the machinery (data, rules, risk limits, logging), not a real trading edge.**

## Portfolio

- Net after spread and fees: $-5,320 (-5.3% of $100,000). SPY bought and held with $100,000: $331,460.
- Largest drop from a high: $9,615 (9.4%).
- Days with no trades at all: 592 of 2760.
- Trades: 4615, win rate 36%, average win $79, average loss $-46 (target at least $100 a win, risk about $100 a trade). Wins of $100 or more: 412. Losses worse than the $100 risk: 0 (stop slippage and gaps).
- 1% daily loss stop fired on 0 days. 10% drawdown halt fired never.

## By ETF (buy-and-hold = $50,000 held for the whole period)

| ETF | Group | Net | Buy-and-hold | Trades | Win rate | Days sat out |
|---|---|---|---|---|---|---|
| GLD | commodities | $-242 | $110,623 | 5 | 20% | 20 |
| UNG | commodities | $-225 | $-46,306 | 18 | 39% | 23 |
| IWM | equity_index | $33 | $88,171 | 66 | 50% | 7 |
| QQQ | equity_index | $14,325 | $284,898 | 2213 | 40% | 15 |
| SPY | equity_index | $-565 | $165,730 | 70 | 41% | 43 |
| XLE | sectors | $-5,520 | $105,445 | 494 | 30% | 5 |
| XLF | sectors | $-8,788 | $99,140 | 938 | 29% | 10 |
| XLK | sectors | $-4,338 | $393,146 | 811 | 32% | 12 |

## By group

| Group | Net | Buy-and-hold | Trades |
|---|---|---|---|
| commodities | $-468 | $64,317 | 23 |
| equity_index | $13,793 | $538,799 | 2349 |
| sectors | $-18,646 | $597,731 | 2243 |

## By year

| Year | Net | SPY buy-and-hold ($100k) | Trades | Win rate | Flat days | Largest drop |
|---|---|---|---|---|---|---|
| 2016 | $-971 | $13,311 | 220 | 35% | 90 of 252 | $1,611 |
| 2017 | $355 | $20,899 | 162 | 38% | 117 of 251 | $789 |
| 2018 | $1,723 | $-5,267 | 282 | 38% | 73 of 251 | $610 |
| 2019 | $-580 | $33,341 | 225 | 39% | 84 of 252 | $919 |
| 2020 | $-1,304 | $17,707 | 456 | 33% | 38 of 253 | $2,700 |
| 2021 | $2,181 | $28,218 | 406 | 43% | 52 of 252 | $976 |
| 2022 | $-3,592 | $-18,407 | 792 | 31% | 6 of 251 | $5,157 |
| 2023 | $373 | $25,551 | 379 | 37% | 47 of 250 | $978 |
| 2024 | $730 | $25,703 | 420 | 38% | 42 of 252 | $1,519 |
| 2025 | $-1,589 | $17,043 | 524 | 36% | 38 of 250 | $1,715 |
| 2026 | $-2,647 | $8,306 | 749 | 33% | 5 of 246 | $5,118 |

## Each year as a fresh $100,000 account

The 10% drawdown halt ends the whole-period run for good, as it would live, so each year is also replayed on its own from a fresh account. This is where every year gets tested.

Years with a profit: 5 of 11. Years that beat SPY buy-and-hold: 2 of 11.

| Year | Net | SPY buy-and-hold | Equity index | Sectors | Commodities | Trades | Win rate | Days sat out | 1% day stops | 10% halt | Largest drop |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | $-971 | $13,311 | $-84 | $-894 | $8 | 220 | 35% | 90 of 252 | 0 | no | $1,611 |
| 2017 | $322 | $20,899 | $270 | $51 | $0 | 161 | 38% | 118 of 251 | 0 | no | $822 |
| 2018 | $1,450 | $-5,267 | $3,216 | $-1,765 | $0 | 277 | 37% | 77 of 251 | 0 | no | $610 |
| 2019 | $-780 | $33,341 | $-164 | $-616 | $0 | 215 | 38% | 90 of 252 | 0 | no | $916 |
| 2020 | $-1,346 | $17,707 | $1,489 | $-2,695 | $-140 | 449 | 33% | 44 of 253 | 0 | no | $2,700 |
| 2021 | $1,737 | $28,218 | $4,400 | $-2,686 | $23 | 392 | 43% | 57 of 252 | 0 | no | $976 |
| 2022 | $-3,858 | $-18,407 | $2,758 | $-6,531 | $-84 | 772 | 31% | 11 of 251 | 0 | no | $5,049 |
| 2023 | $522 | $25,551 | $1,245 | $-683 | $-40 | 360 | 38% | 53 of 250 | 0 | no | $958 |
| 2024 | $754 | $25,703 | $-348 | $1,101 | $0 | 404 | 38% | 50 of 252 | 0 | no | $1,489 |
| 2025 | $-1,289 | $17,043 | $-293 | $-826 | $-169 | 504 | 37% | 43 of 250 | 0 | no | $1,715 |
| 2026 | $-2,524 | $8,306 | $1,006 | $-3,457 | $-74 | 724 | 33% | 10 of 246 | 0 | no | $4,657 |

## Profit lock (Dec 16 lesson): on vs off

With the lock on, once the best open profit reaches 1x the risk budget the stop keeps half of it. Same years, same settings otherwise, each year a fresh account.

Total net with the lock: $-5,984; without: $-7,066. The lock did better in 7 of 11 years.

| Year | Net, lock on | Net, lock off | Largest drop, on | Largest drop, off | Win rate, on | Win rate, off |
|---|---|---|---|---|---|---|
| 2016 | $-971 | $-1,008 | $1,611 | $1,611 | 35% | 35% |
| 2017 | $322 | $322 | $822 | $822 | 38% | 38% |
| 2018 | $1,450 | $1,318 | $610 | $610 | 37% | 37% |
| 2019 | $-780 | $-780 | $916 | $916 | 38% | 38% |
| 2020 | $-1,346 | $-1,486 | $2,700 | $2,797 | 33% | 33% |
| 2021 | $1,737 | $1,769 | $976 | $952 | 43% | 43% |
| 2022 | $-3,858 | $-3,614 | $5,049 | $4,835 | 31% | 31% |
| 2023 | $522 | $501 | $958 | $938 | 38% | 38% |
| 2024 | $754 | $522 | $1,489 | $1,512 | 38% | 38% |
| 2025 | $-1,289 | $-1,875 | $1,715 | $1,923 | 37% | 37% |
| 2026 | $-2,524 | $-2,734 | $4,657 | $4,956 | 33% | 33% |

## Invariants (checked on every trade)

- 3 problems found. First ones: XLK 2024-10-03T14:15:00+00:00: risk $100.83 above the $100 budget; XLK 2024-12-27T15:10:00+00:00: risk $100.61 above the $100 budget; XLK 2025-02-27T14:55:00+00:00: risk $104.06 above the $100 budget

## Replay check (past sessions rebuilt from their logged inputs)

- 20 of 20 sample sessions came out identical (78 decisions compared). Days: 2016-09-27, 2017-08-16, 2018-05-08, 2018-05-10, 2019-08-21, 2020-03-02, 2020-04-20, 2020-09-01, 2021-01-07, 2021-11-26, 2022-05-06, 2022-09-01, 2022-12-02, 2023-11-02, 2023-12-28, 2024-04-19, 2024-05-29, 2024-10-02, 2025-08-04, 2026-02-27.

## Random entries (last two years, same stops, sizing and risk gate)

| Group | Strategy net | Random median | Share of random runs beaten | Runs |
|---|---|---|---|---|
| equity_index | $2 | $-2,819 | 96% | 100 |
| sectors | $-4,585 | $-1,276 | 0% | 100 |
| commodities | $-242 | $-113 | 37% | 100 |

A change only goes live if it beats random entries in at least 95% of runs, wins in at least 70% of years, and passes the overfitting checks (see knowledge-base/rules/decision-loop.md).
