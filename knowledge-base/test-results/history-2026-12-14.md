# Past-data test, 2026-12-14

Period: 2016-01-04 to 2026-12-11 (2752 sessions).

**The strategy is still the opening-range placeholder, so these figures test the machinery (data, rules, risk limits, logging), not a real trading edge.**

## Portfolio

- Net after spread and fees: $-9,318 (-9.3% of $100,000). SPY bought and held with $100,000: $314,363.
- Largest drop from a high: $9,906 (9.8%).
- Days with no trades at all: 2686 of 2752.
- Trades: 497, win rate 28%, average win $81, average loss $-57 (target at least $100 a win, risk about $100 a trade). Wins of $100 or more: 33. Losses worse than the $100 risk: 2 (stop slippage and gaps).
- 1% daily loss stop fired on 0 days. 10% drawdown halt fired on 2016-04-14T13:55:00+00:00; as live, trading then stays off until you reset it, so later years show no trades.

## By ETF (buy-and-hold = $50,000 held for the whole period)

| ETF | Group | Net | Buy-and-hold | Trades | Win rate | Days sat out |
|---|---|---|---|---|---|---|
| GLD | commodities | $-1,487 | $115,205 | 62 | 24% | 6 |
| UNG | commodities | $-590 | $-45,989 | 60 | 22% | 5 |
| IWM | equity_index | $-1,108 | $86,322 | 63 | 29% | 5 |
| QQQ | equity_index | $-762 | $266,680 | 64 | 31% | 6 |
| SPY | equity_index | $-531 | $157,181 | 62 | 29% | 5 |
| XLE | sectors | $-1,337 | $98,636 | 64 | 30% | 5 |
| XLF | sectors | $-1,350 | $95,862 | 60 | 32% | 5 |
| XLK | sectors | $-2,154 | $364,586 | 62 | 26% | 6 |

## By group

| Group | Net | Buy-and-hold | Trades |
|---|---|---|---|
| commodities | $-2,076 | $69,216 | 122 |
| equity_index | $-2,401 | $510,183 | 189 |
| sectors | $-4,841 | $559,084 | 186 |

## By year

| Year | Net | SPY buy-and-hold ($100k) | Trades | Win rate | Flat days | Largest drop |
|---|---|---|---|---|---|---|
| 2016 | $-9,318 | $13,311 | 497 | 28% | 186 of 252 | $9,906 |
| 2017 | $0 | $20,899 | 0 | n/a | 251 of 251 | $0 |
| 2018 | $0 | $-5,267 | 0 | n/a | 251 of 251 | $0 |
| 2019 | $0 | $33,341 | 0 | n/a | 252 of 252 | $0 |
| 2020 | $0 | $17,707 | 0 | n/a | 253 of 253 | $0 |
| 2021 | $0 | $28,218 | 0 | n/a | 252 of 252 | $0 |
| 2022 | $0 | $-18,407 | 0 | n/a | 251 of 251 | $0 |
| 2023 | $0 | $25,551 | 0 | n/a | 250 of 250 | $0 |
| 2024 | $0 | $25,703 | 0 | n/a | 252 of 252 | $0 |
| 2025 | $0 | $17,043 | 0 | n/a | 250 of 250 | $0 |
| 2026 | $0 | $3,676 | 0 | n/a | 238 of 238 | $0 |

## Each year as a fresh $100,000 account

The 10% drawdown halt ends the whole-period run for good, as it would live, so each year is also replayed on its own from a fresh account. This is where every year gets tested.

Years with a profit: 0 of 11. Years that beat SPY buy-and-hold: 1 of 11.

| Year | Net | SPY buy-and-hold | Equity index | Sectors | Commodities | Trades | Win rate | Days sat out | 1% day stops | 10% halt | Largest drop |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | $-9,318 | $13,311 | $-2,401 | $-4,841 | $-2,076 | 497 | 28% | 186 of 252 | 0 | 2016-04-14 | $9,906 |
| 2017 | $-10,013 | $20,899 | $-720 | $-7,032 | $-2,261 | 561 | 26% | 175 of 251 | 0 | 2017-04-28 | $10,013 |
| 2018 | $-10,074 | $-5,267 | $-931 | $-5,694 | $-3,449 | 654 | 29% | 162 of 251 | 0 | 2018-05-16 | $10,074 |
| 2019 | $-9,721 | $33,341 | $-3,634 | $-3,883 | $-2,204 | 536 | 30% | 181 of 252 | 0 | 2019-04-22 | $9,792 |
| 2020 | $-9,993 | $17,707 | $-3,163 | $-5,280 | $-1,550 | 1241 | 32% | 87 of 253 | 0 | 2020-09-03 | $9,993 |
| 2021 | $-9,637 | $28,218 | $4,551 | $-9,387 | $-4,802 | 1802 | 35% | 11 of 252 | 0 | 2021-12-22 | $9,827 |
| 2022 | $-9,772 | $-18,407 | $-2,572 | $-5,444 | $-1,756 | 983 | 31% | 122 of 251 | 0 | 2022-07-15 | $10,170 |
| 2023 | $-10,044 | $25,551 | $-662 | $-4,912 | $-4,470 | 1586 | 34% | 45 of 250 | 0 | 2023-11-01 | $10,044 |
| 2024 | $-9,831 | $25,703 | $-435 | $-6,450 | $-2,945 | 1142 | 31% | 100 of 252 | 0 | 2024-08-15 | $9,896 |
| 2025 | $-9,766 | $17,043 | $-907 | $-7,360 | $-1,500 | 1501 | 32% | 47 of 250 | 0 | 2025-10-30 | $9,859 |
| 2026 | $-8,058 | $3,676 | $593 | $-6,169 | $-2,482 | 1252 | 32% | 71 of 238 | 0 | 2026-09-09 | $9,576 |

## Invariants (checked on every trade)

- 22 problems found. First ones: XLK 2016-01-11T16:20:00+00:00: risk $110.11 above the $100 budget; XLE 2016-01-25T14:55:00+00:00: risk $106.10 above the $100 budget; GLD 2016-01-26T15:05:00+00:00: risk $108.28 above the $100 budget; XLF 2016-01-29T16:10:00+00:00: risk $117.11 above the $100 budget; XLF 2016-02-09T15:40:00+00:00: risk $106.65 above the $100 budget

## Replay check (past sessions rebuilt from their logged inputs)

- 20 of 20 sample sessions came out identical (367 decisions compared). Days: 2016-09-27, 2017-08-16, 2018-05-08, 2018-05-10, 2019-08-21, 2020-03-02, 2020-04-20, 2020-09-01, 2021-01-07, 2021-11-26, 2022-05-06, 2022-09-01, 2022-12-02, 2023-11-02, 2023-12-28, 2024-04-19, 2024-05-29, 2024-10-02, 2025-08-04, 2026-02-27.

## Random entries (last two years, same stops, sizing and risk gate)

| Group | Strategy net | Random median | Share of random runs beaten | Runs |
|---|---|---|---|---|
| equity_index | $-1,352 | $-7,660 | 90% | 100 |
| sectors | $-9,041 | $-9,612 | 82% | 100 |
| commodities | $-5,638 | $-8,261 | 92% | 100 |

A change only goes live if it beats random entries in at least 95% of runs, wins in at least 70% of years, and passes the overfitting checks (see knowledge-base/rules/decision-loop.md).
