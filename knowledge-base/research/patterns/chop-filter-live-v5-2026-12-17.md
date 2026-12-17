# Choppy-day sit-out filter: history test (2026-12-17)

Design years 2016-2024 (the locked 2025-2026 years were not read). Live setup as signed (settings v5), one fresh $100,000 account a year, spread, fees and stop slippage counted. Plan and pass rules: knowledge-base/research/patterns/chop-filter-plan.md.

## Verdict

No version passed every check for the whole account.

## Whole account and per group

| Group | Off net | Version | Net | Change | Years better | Removed trades | Beat random | PBO | Pass |
|---|---|---|---|---|---|---|---|---|---|
| all | -$14,673 (1588 tr) | main | -$12,347 | $2,326 | 7/9 | 236 (-$3,391) | 91% | 0.88 | no |
| all | -$14,673 (1588 tr) | with_move | -$12,347 | $2,326 | 7/9 | 236 (-$3,391) | 91% | 0.88 | no |
| all | -$14,673 (1588 tr) | wider | -$12,147 | $2,526 | 7/9 | 417 (-$4,366) | 67% | 0.88 | no |
| equity_index | $384 (143 tr) | main | $379 | -$5 | 6/9 | 24 ($86) | 41% | 0.98 | no |
| equity_index | $384 (143 tr) | with_move | $379 | -$5 | 6/9 | 24 ($86) | 41% | 0.98 | no |
| equity_index | $384 (143 tr) | wider | $124 | -$260 | 6/9 | 38 ($266) | 30% | 0.98 | no |
| sectors | -$14,822 (1428 tr) | main | -$12,629 | $2,193 | 6/9 | 205 (-$3,340) | 90% | 0.78 | no |
| sectors | -$14,822 (1428 tr) | with_move | -$12,629 | $2,193 | 6/9 | 205 (-$3,340) | 90% | 0.78 | no |
| sectors | -$14,822 (1428 tr) | wider | -$12,280 | $2,542 | 6/9 | 367 (-$4,388) | 70% | 0.78 | no |
| commodities | -$234 (17 tr) | main | -$97 | $138 | 3/3 | 7 (-$138) | 78% | 0.17 | no |
| commodities | -$234 (17 tr) | with_move | -$97 | $138 | 3/3 | 7 (-$138) | 78% | 0.17 | no |
| commodities | -$234 (17 tr) | wider | $10 | $244 | 3/4 | 12 (-$244) | 96% | 0.17 | yes |

## Change by year (whole account, main version)

| Year | Change |
|---|---|
| 2016 | $193 |
| 2017 | $51 |
| 2018 | $265 |
| 2019 | $79 |
| 2020 | $1,156 |
| 2021 | $684 |
| 2022 | -$612 |
| 2023 | -$3 |
| 2024 | $512 |

## What the 10:30 label says about the rest of the day

| Data | Day type | Days | Rest-of-day efficiency | Middle crossings | Ends as trend day | Morning direction carried on | Move with morning (bps) |
|---|---|---|---|---|---|---|---|
| real | ordinary | 15831 | 0.13 | 3.0 | 46% | 51% | 0.6 |
| real | one-way | 1015 | 0.12 | 1.6 | 46% | 51% | -1.0 |
| real | choppy | 1131 | 0.13 | 2.9 | 49% | 52% | 8.2 |
| random walk | ordinary | 4896 | 0.12 | 4.1 | 48% | 50% | 1.7 |
| random walk | one-way | 314 | 0.13 | 3.0 | 51% | 54% | 41.2 |
| random walk | choppy | 750 | 0.12 | 3.7 | 48% | 52% | 2.1 |

## Random-walk gate

On a random walk with jumping daily volatility (-$8,614 filter off, -$7,312 main), the main version removed 338 trades and beat random removals 12% of the time: no false edge (good).

Entries the filter turned away (whole run): {'off': 0, 'main': 23641, 'with_move': 23694, 'wider': 51713}.

