# Exits round 1: stop and target pairs for entries that beat random (2026-12-22)

Design years 2016-2024 (2025-2026 locked, not read). Pairs picked walk-forward on earlier years only; judged on the unseen years 2019-2024. Risk 0.05% of the account ($50 on $100,000) on each pair's stop, $50,000 notional cap, spread, fees and stop slippage. Rules written first: knowledge-base/strategies/exits_round_1/README.md. Not modelled in this simulator: the 1% daily stop, the fill-drift and cost-share lessons and the one-index-bet limit for trades held longer.

Third entry sets from the Dec 21 candidates (beat random 95%+): none.

## Verdict on the unseen years

| Entry set | $ a year | Net | Trades | Years up | Green days | Worst drop | Beat random | Deflated Sharpe | PBO | Random-walk gate | Desk bar | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NBB | $1,768 | $10,609 | 1142 | 4/6 | 42% | -$1,838 | 100% | 0.34 | 0.00 | ok | yes | no |
| B9A | $861 | $5,167 | 644 | 5/6 | 54% | -$1,336 | 100% | 0.13 | 0.26 | ok | yes | no |

## NBB: 1597 entries

Checks: net ok, years FAIL, beat_random ok, deflated_sharpe FAIL, pbo ok, min_trades ok, random_walk_gate ok.

Pair picked each unseen year (best net on the years before): 2019 E0, 2020 E0, 2021 E3, 2022 E3, 2023 E3, 2024 E3.

| Year | Unseen-year net |
|---|---|
| 2019 | -$29 |
| 2020 | $1,075 |
| 2021 | $5,302 |
| 2022 | $4,150 |
| 2023 | $329 |
| 2024 | -$219 |

All pairs on all design years (for reference; the choice above used only earlier years):

| Pair | Net 2016-2024 | Trades | Win rate |
|---|---|---|---|
| E0 | $11,886 | 1597 | 35% |
| E1 | $2,656 | 1597 | 55% |
| E2 | $7,803 | 1597 | 43% |
| E3 | $14,759 | 1597 | 37% |
| E4 | $5,190 | 1597 | 34% |
| E5 | $1,861 | 1597 | 53% |
| E6 | $3,692 | 1597 | 55% |
| E7 | $2,384 | 1597 | 39% |

How far price went after entry (medians; R = the entry's own first stop distance):

| Fund, entry time | Entries | Best move (R) | Worst move (R) | Best move (%) | Worst move (%) | +1R before -1R | +2R before -1R |
|---|---|---|---|---|---|---|---|
| QQQ 09:30-10:30 | 281 | 2.3 | 1.62 | 0.6 | 0.4 | 59% | 40% |
| QQQ 10:30-12:00 | 413 | 1.75 | 1.32 | 0.51 | 0.39 | 52% | 33% |
| QQQ 12:00-14:00 | 262 | 1.39 | 1.29 | 0.36 | 0.31 | 50% | 26% |
| QQQ 14:00-15:55 | 152 | 1.03 | 0.72 | 0.27 | 0.21 | 47% | 21% |
| SPY 09:30-10:30 | 75 | 1.91 | 2.33 | 0.42 | 0.47 | 45% | 31% |
| SPY 10:30-12:00 | 176 | 1.77 | 1.82 | 0.39 | 0.31 | 50% | 31% |
| SPY 12:00-14:00 | 143 | 1.54 | 1.34 | 0.29 | 0.25 | 50% | 26% |
| SPY 14:00-15:55 | 95 | 0.98 | 1.1 | 0.2 | 0.23 | 40% | 20% |

## B9A: 1127 entries

Checks: net ok, years ok, beat_random ok, deflated_sharpe FAIL, pbo FAIL, min_trades ok, random_walk_gate ok.

Pair picked each unseen year (best net on the years before): 2019 none, 2020 E0, 2021 E0, 2022 E0, 2023 E0, 2024 E0.

| Year | Unseen-year net |
|---|---|
| 2019 | $0 |
| 2020 | $1,907 |
| 2021 | $840 |
| 2022 | $1,090 |
| 2023 | $151 |
| 2024 | $1,179 |

All pairs on all design years (for reference; the choice above used only earlier years):

| Pair | Net 2016-2024 | Trades | Win rate |
|---|---|---|---|
| E0 | $5,850 | 1127 | 51% |
| E1 | $2,649 | 1127 | 53% |
| E2 | $3,634 | 1127 | 48% |
| E3 | $5,427 | 1127 | 48% |
| E4 | $3,855 | 1127 | 45% |
| E5 | -$196 | 1127 | 49% |
| E6 | $2,125 | 1127 | 52% |
| E7 | $3,588 | 1127 | 42% |

How far price went after entry (medians; R = the entry's own first stop distance):

| Fund, entry time | Entries | Best move (R) | Worst move (R) | Best move (%) | Worst move (%) | +1R before -1R | +2R before -1R |
|---|---|---|---|---|---|---|---|
| QQQ 10:30-12:00 | 689 | 0.72 | 0.55 | 0.43 | 0.34 | 33% | 8% |
| QQQ 12:00-14:00 | 331 | 0.78 | 0.75 | 0.29 | 0.27 | 38% | 11% |
| QQQ 14:00-15:55 | 107 | 0.56 | 0.54 | 0.23 | 0.21 | 26% | 9% |

## Random-walk gate

| Entry set | Trades | Net | Beat random | OK |
|---|---|---|---|---|
| NBB | 816 | -$1,256 | 39% | yes |
| B9A | 257 | $580 | 65% | yes |

E0's random draws: for NBB a 1R stop and the trade's own holding time (its trailing exit can't be replayed on random entries); for B9A no stop, held to 15:55 as first tested.
