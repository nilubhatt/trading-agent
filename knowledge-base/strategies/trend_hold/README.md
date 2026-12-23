# Hold the funds only in an up-trend, with the QQQ pair on top (pre-registered Dec 23 2026, before any run)

Why: every rule we tested made its money, if any, from the funds rising, and SPY bought and held made far more
than any of them (swing_trend result, Dec 23). Nil, Dec 23: "Then we need to find out what is" (the missing
piece). This tests owning the funds while they rise and stepping aside when they don't, with the QQQ pair (live on
paper since Dec 22) on top. History only: nothing live changes, nothing is deployed, 2025-2026 stay locked.

## Data

All eight ETFs, 5-minute bars, split and dividend adjusted (dividends are in the price), 2016-2024. A day's
decision uses completed sessions plus that day's 15:55 price; trades fill at the 15:55 open plus half the spread.

## The up-trend (the same definition the swing test used, unchanged)

15:55 price above the 100-day average of daily closes, and that average higher than twenty sessions earlier.

## Configurations (4)

- **H8:** each of the eight ETFs gets $12,500. Buy at the 15:55 open when it is in an up-trend and not held; sell at
  the 15:55 open on the first day it no longer is. No leverage, no shorts, no stop (the exit is the trend check).
- **HS:** SPY alone with the whole $100,000, same rule.
- **H8 + pair** and **HS + pair:** the same, plus the QQQ pair's trades exactly as in its research test
  (knowledge-base/strategies/qqq_pair, $50 risk, intraday). Its trades need intraday buying power on top of the
  holdings (a margin account allows it); that is stated, not modelled.

## Costs and gaps

Half the spread on each fill, SEC/FINRA fees on sells; overnight gaps are simply part of holding (no stop to be
jumped). Not modelled: margin interest (none: no leverage), taxes.

## Benchmarks

SPY bought and held with $100,000 from the same first day; each part alone (H8, HS, the pair).

## Pass rules (each configuration)

1. Net profit after costs.
2. Up in at least 7 of the 9 years (the first year starts when the 100-day average exists).
3. Beat random holding in at least 95% of 200 draws: for each holding spell, the same fund, the same number of
   days, a random start in the same year.
4. Deflated Sharpe at least 0.95 on daily P&L, counting every trial in trials.jsonl plus these 4.
5. PBO under 0.2 across the 4 configurations.
6. Random-walk gate: H8 on the random walk must NOT beat random holding in 95% of draws.
7. At least 300 trades (in-and-out round trips plus pair trades).

Reported as well: dollars a year, years up, share of green days, worst drop, each of 2018, 2020 and 2022 (result and
worst drop inside the year), whether the 10% drawdown stop ($10,000 from the high) would have been hit and when,
and the comparison with SPY buy-and-hold in dollars, at equal exposure and at equal worst drop.

A pass earns 3 independent reviewers, then one vault run, then Nil's decision (holding overnight would also change
the live rule "flat by the close", which is his call). A fail is final for these rules.
