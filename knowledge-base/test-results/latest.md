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

## Invariants (checked on every trade)

- 22 problems found. First ones: XLK 2016-01-11T16:20:00+00:00: risk $110.11 above the $100 budget; XLE 2016-01-25T14:55:00+00:00: risk $106.10 above the $100 budget; GLD 2016-01-26T15:05:00+00:00: risk $108.28 above the $100 budget; XLF 2016-01-29T16:10:00+00:00: risk $117.11 above the $100 budget; XLF 2016-02-09T15:40:00+00:00: risk $106.65 above the $100 budget

## Replay check (past sessions rebuilt from their logged inputs)

- 20 of 20 sample sessions came out identical (367 decisions compared). Days: 2016-09-27, 2017-08-16, 2018-05-08, 2018-05-10, 2019-08-21, 2020-03-02, 2020-04-20, 2020-09-01, 2021-01-07, 2021-11-26, 2022-05-06, 2022-09-01, 2022-12-02, 2023-11-02, 2023-12-28, 2024-04-19, 2024-05-29, 2024-10-02, 2025-08-04, 2026-02-27.

## Random entries (last two years, same stops, sizing and risk gate)

| Group | Strategy net | Random median | Share of random runs beaten | Runs |
|---|---|---|---|---|
| equity_index | $-1,352 | $-6,234 | 88% | 49 |
| sectors | $-9,041 | $-9,646 | 85% | 55 |
| commodities | $-5,638 | $-8,351 | 93% | 69 |

A change only goes live if it beats random entries in at least 95% of runs, wins in at least 70% of years, and passes the overfitting checks (see knowledge-base/rules/decision-loop.md).
