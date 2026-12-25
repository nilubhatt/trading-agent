# Past-data test, 2026-12-25

Period: 2016-01-04 to 2026-12-24 (2761 sessions).

**The strategy is still the opening-range placeholder, so these figures test the machinery (data, rules, risk limits, logging), not a real trading edge.**

## Portfolio

- Net after spread and fees: $37,137 (37.1% of $100,000). SPY bought and held with $100,000: $334,424.
- Largest drop from a high: $7,668 (7.4%).
- Days with no trades at all: 593 of 2761.
- Trades: 4589, win rate 36%, average win $196, average loss $-96 (target at least $100 a win, risk about $100 a trade). Wins of $100 or more: 855. Losses worse than the $100 risk: 1100 (stop slippage and gaps).
- 1% daily loss stop fired on 0 days. 10% drawdown halt fired never.

## By ETF (buy-and-hold = $50,000 held for the whole period)

| ETF | Group | Net | Buy-and-hold | Trades | Win rate | Days sat out |
|---|---|---|---|---|---|---|
| GLD | commodities | $-242 | $111,374 | 5 | 20% | 20 |
| UNG | commodities | $-225 | $-46,390 | 18 | 39% | 23 |
| IWM | equity_index | $375 | $88,792 | 55 | 56% | 7 |
| QQQ | equity_index | $56,479 | $285,971 | 2223 | 40% | 15 |
| SPY | equity_index | $-554 | $167,212 | 44 | 41% | 43 |
| XLE | sectors | $-5,520 | $107,049 | 494 | 30% | 5 |
| XLF | sectors | $-8,788 | $100,913 | 938 | 29% | 10 |
| XLK | sectors | $-4,387 | $393,932 | 812 | 32% | 12 |

## By group

| Group | Net | Buy-and-hold | Trades |
|---|---|---|---|
| commodities | $-468 | $64,984 | 23 |
| equity_index | $56,300 | $541,975 | 2322 |
| sectors | $-18,695 | $601,894 | 2244 |

## By year

| Year | Net | SPY buy-and-hold ($100k) | Trades | Win rate | Flat days | Largest drop |
|---|---|---|---|---|---|---|
| 2016 | $-834 | $13,311 | 218 | 36% | 90 of 252 | $5,287 |
| 2017 | $917 | $20,899 | 162 | 36% | 114 of 251 | $3,255 |
| 2018 | $12,047 | $-5,267 | 281 | 38% | 74 of 251 | $1,460 |
| 2019 | $-944 | $33,341 | 225 | 39% | 84 of 252 | $2,257 |
| 2020 | $3,205 | $17,707 | 455 | 33% | 39 of 253 | $4,137 |
| 2021 | $13,109 | $28,218 | 403 | 43% | 52 of 252 | $1,761 |
| 2022 | $5,044 | $-18,407 | 791 | 31% | 6 of 251 | $4,257 |
| 2023 | $3,288 | $25,551 | 377 | 37% | 47 of 250 | $1,947 |
| 2024 | $2,021 | $25,703 | 415 | 38% | 43 of 252 | $4,102 |
| 2025 | $-1,262 | $17,043 | 520 | 36% | 39 of 250 | $3,057 |
| 2026 | $546 | $9,050 | 742 | 33% | 5 of 247 | $5,072 |

## Each year as a fresh $100,000 account

The 10% drawdown halt ends the whole-period run for good, as it would live, so each year is also replayed on its own from a fresh account. This is where every year gets tested.

Years with a profit: 8 of 11. Years that beat SPY buy-and-hold: 2 of 11.

| Year | Net | SPY buy-and-hold | Equity index | Sectors | Commodities | Trades | Win rate | Days sat out | 1% day stops | 10% halt | Largest drop |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | $-834 | $13,311 | $53 | $-894 | $8 | 218 | 36% | 90 of 252 | 0 | no | $5,287 |
| 2017 | $822 | $20,899 | $771 | $51 | $0 | 159 | 36% | 117 of 251 | 0 | no | $3,255 |
| 2018 | $10,951 | $-5,267 | $12,716 | $-1,765 | $0 | 276 | 37% | 78 of 251 | 0 | no | $1,460 |
| 2019 | $-1,156 | $33,341 | $-540 | $-616 | $0 | 215 | 38% | 90 of 252 | 0 | no | $2,245 |
| 2020 | $3,000 | $17,707 | $5,835 | $-2,695 | $-140 | 448 | 33% | 45 of 253 | 0 | no | $4,137 |
| 2021 | $12,299 | $28,218 | $14,962 | $-2,686 | $23 | 389 | 42% | 57 of 252 | 0 | no | $1,761 |
| 2022 | $4,120 | $-18,407 | $10,735 | $-6,531 | $-84 | 771 | 31% | 11 of 251 | 0 | no | $3,821 |
| 2023 | $3,864 | $25,551 | $4,587 | $-683 | $-40 | 358 | 38% | 53 of 250 | 0 | no | $1,947 |
| 2024 | $1,894 | $25,703 | $792 | $1,101 | $0 | 399 | 38% | 51 of 252 | 0 | no | $3,996 |
| 2025 | $-934 | $17,043 | $61 | $-826 | $-169 | 500 | 37% | 44 of 250 | 0 | no | $3,057 |
| 2026 | $1,362 | $9,050 | $4,942 | $-3,506 | $-74 | 717 | 33% | 10 of 247 | 0 | no | $3,837 |

## Profit lock (Dec 16 lesson): on vs off

With the lock on, once the best open profit reaches 1x the risk budget the stop keeps half of it. Same years, same settings otherwise, each year a fresh account.

Total net with the lock: $35,386; without: $32,269. The lock did better in 8 of 11 years.

| Year | Net, lock on | Net, lock off | Largest drop, on | Largest drop, off | Win rate, on | Win rate, off |
|---|---|---|---|---|---|---|
| 2016 | $-834 | $-870 | $5,287 | $5,287 | 36% | 36% |
| 2017 | $822 | $822 | $3,255 | $3,255 | 36% | 36% |
| 2018 | $10,951 | $10,819 | $1,460 | $1,483 | 37% | 37% |
| 2019 | $-1,156 | $-1,156 | $2,245 | $2,245 | 38% | 38% |
| 2020 | $3,000 | $2,168 | $4,137 | $4,926 | 33% | 33% |
| 2021 | $12,299 | $12,330 | $1,761 | $1,822 | 42% | 42% |
| 2022 | $4,120 | $4,099 | $3,821 | $3,844 | 31% | 31% |
| 2023 | $3,864 | $3,843 | $1,947 | $1,927 | 38% | 38% |
| 2024 | $1,894 | $925 | $3,996 | $4,019 | 38% | 38% |
| 2025 | $-934 | $-1,521 | $3,057 | $3,228 | 37% | 37% |
| 2026 | $1,362 | $810 | $3,837 | $3,603 | 33% | 33% |

## Invariants (checked on every trade)

- 2221 problems found. First ones: QQQ 2016-01-12T16:30:00+00:00: risk $190.35 above the $100 budget; QQQ 2016-01-13T15:30:00+00:00: risk $192.46 above the $100 budget; QQQ 2016-01-20T18:30:00+00:00: risk $186.98 above the $100 budget; QQQ 2016-01-21T19:30:00+00:00: risk $189.39 above the $100 budget; QQQ 2016-01-22T15:30:00+00:00: risk $186.55 above the $100 budget

## Replay check (past sessions rebuilt from their logged inputs)

- 20 of 20 sample sessions came out identical (78 decisions compared). Days: 2016-09-27, 2017-08-16, 2018-05-08, 2018-05-10, 2019-08-21, 2020-03-02, 2020-04-20, 2020-09-01, 2021-01-07, 2021-11-26, 2022-05-06, 2022-09-01, 2022-12-02, 2023-11-02, 2023-12-28, 2024-04-19, 2024-05-29, 2024-10-02, 2025-08-04, 2026-02-27.

## Random entries (last two years, same stops, sizing and risk gate)

| Group | Strategy net | Random median | Share of random runs beaten | Runs |
|---|---|---|---|---|
| equity_index | $3,269 | $-2,198 | 100% | 100 |
| sectors | $-4,552 | $-1,649 | 1% | 100 |
| commodities | $-242 | $-146 | 37% | 100 |

A change only goes live if it beats random entries in at least 95% of runs, wins in at least 70% of years, and passes the overfitting checks (see knowledge-base/rules/decision-loop.md).
