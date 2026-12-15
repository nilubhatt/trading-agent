# Past-data test, 2026-12-15

Period: 2016-01-04 to 2026-12-14 (2753 sessions).

**The strategy is still the opening-range placeholder, so these figures test the machinery (data, rules, risk limits, logging), not a real trading edge.**

## Portfolio

- Net after spread and fees: $-9,070 (-9.1% of $100,000). SPY bought and held with $100,000: $309,705.
- Largest drop from a high: $10,026 (9.9%).
- Days with no trades at all: 2676 of 2753.
- Trades: 582, win rate 26%, average win $83, average loss $-51 (target at least $100 a win, risk about $100 a trade). Wins of $100 or more: 39. Losses worse than the $100 risk: 0 (stop slippage and gaps).
- 1% daily loss stop fired on 0 days. 10% drawdown halt fired on 2016-04-29T14:30:00+00:00; as live, trading then stays off until you reset it, so later years show no trades.

## By ETF (buy-and-hold = $50,000 held for the whole period)

| ETF | Group | Net | Buy-and-hold | Trades | Win rate | Days sat out |
|---|---|---|---|---|---|---|
| GLD | commodities | $-1,515 | $112,610 | 72 | 22% | 6 |
| UNG | commodities | $-655 | $-46,078 | 71 | 21% | 5 |
| IWM | equity_index | $-514 | $85,131 | 74 | 34% | 5 |
| QQQ | equity_index | $-1,148 | $262,432 | 75 | 28% | 6 |
| SPY | equity_index | $-772 | $154,852 | 72 | 28% | 5 |
| XLE | sectors | $-1,271 | $97,271 | 74 | 30% | 5 |
| XLF | sectors | $-1,240 | $94,197 | 71 | 25% | 5 |
| XLK | sectors | $-1,955 | $356,934 | 73 | 23% | 6 |

## By group

| Group | Net | Buy-and-hold | Trades |
|---|---|---|---|
| commodities | $-2,170 | $66,533 | 143 |
| equity_index | $-2,434 | $502,415 | 221 |
| sectors | $-4,466 | $548,402 | 218 |

## By year

| Year | Net | SPY buy-and-hold ($100k) | Trades | Win rate | Flat days | Largest drop |
|---|---|---|---|---|---|---|
| 2016 | $-9,070 | $13,311 | 582 | 26% | 175 of 252 | $10,026 |
| 2017 | $0 | $20,899 | 0 | n/a | 251 of 251 | $0 |
| 2018 | $0 | $-5,267 | 0 | n/a | 251 of 251 | $0 |
| 2019 | $0 | $33,341 | 0 | n/a | 252 of 252 | $0 |
| 2020 | $0 | $17,707 | 0 | n/a | 253 of 253 | $0 |
| 2021 | $0 | $28,218 | 0 | n/a | 252 of 252 | $0 |
| 2022 | $0 | $-18,407 | 0 | n/a | 251 of 251 | $0 |
| 2023 | $0 | $25,551 | 0 | n/a | 250 of 250 | $0 |
| 2024 | $0 | $25,703 | 0 | n/a | 252 of 252 | $0 |
| 2025 | $0 | $17,043 | 0 | n/a | 250 of 250 | $0 |
| 2026 | $0 | $2,510 | 0 | n/a | 239 of 239 | $0 |

## Each year as a fresh $100,000 account

The 10% drawdown halt ends the whole-period run for good, as it would live, so each year is also replayed on its own from a fresh account. This is where every year gets tested.

Years with a profit: 0 of 11. Years that beat SPY buy-and-hold: 1 of 11.

| Year | Net | SPY buy-and-hold | Equity index | Sectors | Commodities | Trades | Win rate | Days sat out | 1% day stops | 10% halt | Largest drop |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | $-9,070 | $13,311 | $-2,434 | $-4,466 | $-2,170 | 582 | 26% | 175 of 252 | 0 | 2016-04-29 | $10,026 |
| 2017 | $-10,001 | $20,899 | $-1,218 | $-6,176 | $-2,607 | 611 | 24% | 168 of 251 | 0 | 2017-05-09 | $10,001 |
| 2018 | $-9,922 | $-5,267 | $-778 | $-5,309 | $-3,835 | 782 | 28% | 145 of 251 | 0 | 2018-06-11 | $9,922 |
| 2019 | $-9,771 | $33,341 | $-2,512 | $-4,675 | $-2,583 | 840 | 30% | 141 of 252 | 0 | 2019-06-18 | $9,796 |
| 2020 | $-9,953 | $17,707 | $-2,690 | $-6,141 | $-1,123 | 1367 | 30% | 70 of 253 | 0 | 2020-09-29 | $9,953 |
| 2021 | $-8,878 | $28,218 | $4,275 | $-8,709 | $-4,444 | 1845 | 33% | 5 of 252 | 0 | 2021-12-31 | $9,559 |
| 2022 | $-9,600 | $-18,407 | $-2,130 | $-5,708 | $-1,761 | 1022 | 30% | 117 of 251 | 0 | 2022-07-22 | $9,901 |
| 2023 | $-10,011 | $25,551 | $-685 | $-4,191 | $-5,135 | 1677 | 32% | 32 of 250 | 0 | 2023-11-20 | $10,011 |
| 2024 | $-9,892 | $25,703 | $-918 | $-5,694 | $-3,281 | 1466 | 31% | 57 of 252 | 0 | 2024-10-16 | $9,892 |
| 2025 | $-9,794 | $17,043 | $-3,027 | $-5,371 | $-1,396 | 1789 | 31% | 8 of 250 | 0 | 2025-12-26 | $9,878 |
| 2026 | $-8,017 | $2,510 | $-526 | $-5,139 | $-2,352 | 1438 | 31% | 47 of 239 | 0 | 2026-10-14 | $9,641 |

## Invariants (checked on every trade)

- 1 problems found. First ones: IWM 2016-03-29T13:55:00+00:00: risk $102.33 above the $100 budget

## Replay check (past sessions rebuilt from their logged inputs)

- 20 of 20 sample sessions came out identical (358 decisions compared). Days: 2016-09-27, 2017-08-16, 2018-05-08, 2018-05-10, 2019-08-21, 2020-03-02, 2020-04-20, 2020-09-01, 2021-01-07, 2021-11-26, 2022-05-06, 2022-09-01, 2022-12-02, 2023-11-02, 2023-12-28, 2024-04-19, 2024-05-29, 2024-10-02, 2025-08-04, 2026-02-27.

## Random entries (last two years, same stops, sizing and risk gate)

| Group | Strategy net | Random median | Share of random runs beaten | Runs |
|---|---|---|---|---|
| equity_index | $-2,048 | $-6,817 | 93% | 100 |
| sectors | $-9,880 | $-9,887 | 54% | 100 |
| commodities | $-5,095 | $-7,179 | 88% | 100 |

A change only goes live if it beats random entries in at least 95% of runs, wins in at least 70% of years, and passes the overfitting checks (see knowledge-base/rules/decision-loop.md).
