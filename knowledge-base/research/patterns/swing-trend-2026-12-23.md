# Swing holds with the bigger trend (2-5 days, three strategies) (2026-12-23)

All eight ETFs, 5-minute bars (split and dividend adjusted), design years only (2025-2026 locked, not read). Rules written first: knowledge-base/strategies/swing_trend/README.md. Entries at the 15:55 open; stops on every 5-minute bar; a session that opens beyond the stop exits at that open. Risk $50 (0.05% of $100,000) per trade, $50,000 notional cap, spread, fees, stop slippage and short borrow. History only: nothing live changes.

## Verdict

Nothing passed.

Deflated Sharpe counts 3548 trials; PBO across the 8 configurations 0.03 (needs under 0.2). Random-walk gate: ok (beat random 10%).

| Plan size | $ a year | Net | Trades | Years up | Green days | Worst drop | Right over the hold | Avg win / loss | Beat random | Deflated Sharpe | Passed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A pullback | $75 | $679 | 571 | 4/9 | 50% | -$782 | 54% | $18 / -$27 | 36% | 0.00 | no |
| B breakout | $371 | $3,339 | 1025 | 7/9 | 52% | -$618 | 56% | $33 / -$31 | 3% | 0.05 | no |
| C quiet day | $153 | $1,376 | 1491 | 5/9 | 51% | -$814 | 54% | $22 / -$23 | 3% | 0.00 | no |
| All three together | $599 | $5,394 | 3087 | 8/9 | 53% | -$1,277 | 55% | $25 / -$27 | 0% | 0.04 | no |

Failed checks: A pullback: years, beat_random, deflated_sharpe; B breakout: beat_random, deflated_sharpe; C quiet day: years, beat_random, deflated_sharpe; All three together: beat_random, deflated_sharpe

## The stop overnight

| | Stops | Of which at an open beyond the stop | Worst loss | Worst loss in planned risk | Worst gap fill in planned risk |
|---|---|---|---|---|---|
| A pullback, plan size | 76 | 15 | -$78 | -1.59R | -1.59R |
| A pullback, gap-allowed size | 76 | 15 | -$53 | -1.59R | -1.59R |
| B breakout, plan size | 202 | 48 | -$94 | -1.96R | -1.96R |
| B breakout, gap-allowed size | 202 | 48 | -$65 | -1.96R | -1.96R |
| C quiet day, plan size | 149 | 34 | -$86 | -1.71R | -1.71R |
| C quiet day, gap-allowed size | 149 | 34 | -$55 | -1.71R | -1.71R |
| All three together, plan size | 427 | 97 | -$94 | -1.96R | -1.96R |
| All three together, gap-allowed size | 427 | 97 | -$65 | -1.96R | -1.96R |

| Gap-allowed size | $ a year | Years up | Worst drop |
|---|---|---|---|
| A pullback | $48 | 4/9 | -$555 |
| B breakout | $232 | 7/9 | -$327 |
| C quiet day | $99 | 7/9 | -$530 |
| All three together | $379 | 8/9 | -$786 |

## Long and short apart (plan size)

| | Long trades | Long net | Long right | Holding the ETF long on those days | Short trades | Short net | Short right |
|---|---|---|---|---|---|---|---|
| A pullback | 383 | $349 | 56% | $368 | 188 | $330 | 52% |
| B breakout | 806 | $3,143 | 58% | $3,195 | 219 | $196 | 47% |
| C quiet day | 1074 | $1,794 | 55% | $1,855 | 417 | -$419 | 51% |
| All three together | 2263 | $5,286 | 56% | $5,418 | 824 | $107 | 50% |

## Against holding

SPY buy-and-hold with the whole $100,000: $237,596 over these years. Holding each traded ETF long on the same days and size as all three together: $5,202. Short borrow paid: $83.

| Year | All three together | A | B | C | SPY buy-and-hold ($100,000) |
|---|---|---|---|---|---|
| 2016 | $87 | -$6 | -$44 | $137 | $13,311 |
| 2017 | $893 | $456 | $497 | -$60 | $20,899 |
| 2018 | $1,895 | -$85 | $1,260 | $720 | -$5,267 |
| 2019 | -$548 | -$399 | $326 | -$474 | $33,341 |
| 2020 | $897 | $105 | $220 | $572 | $17,707 |
| 2021 | $785 | $305 | -$113 | $593 | $28,218 |
| 2022 | $312 | -$75 | $83 | $305 | -$18,407 |
| 2023 | $650 | -$151 | $840 | -$39 | $25,551 |
| 2024 | $420 | $529 | $270 | -$379 | $25,703 |

## Together vs alone (plan size)

| | Daily P&L spread | Worst drop | Years up |
|---|---|---|---|
| A pullback | $21 | -$782 | 4/9 |
| B breakout | $36 | -$618 | 7/9 |
| C quiet day | $31 | -$814 | 5/9 |
| All three together | $63 | -$1,277 | 8/9 |
