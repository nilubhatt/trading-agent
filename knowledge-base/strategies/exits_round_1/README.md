# Exits round 1: targets and stops for the entries that beat random (pre-registered Dec 22 2026)

Written and committed BEFORE any result of this round. Nothing below changes after a result; a fail is final.

## Why

Nil, Dec 22: "with all the brooks lessons and our own research we should be able to come to a strategy that
works for us.. we need adjust the targets the stop losses and remember it is a very boring exercise but we are
not chasing the unicorn". Several entries beat random entries but failed on the luck checks with their first
exits. This round asks one question: with the same entries, does a plain, pre-chosen stop and target pair,
picked on earlier years only, hold up on later years it was not picked from?

Entries that did no better than random do not get this round (they have no edge for exits to keep).

## Entry sets (fixed; their entry rules do not change)

1. **NBB**: noise-band breakout, band_vwap version (strategies/noise_band.py), SPY and QQQ. Entries exactly as
   the live engine took them in run 50226784513's setup (half-hour checks 10:00-15:00). Beat random in 100% of
   draws with its own trailing exit (+$11,886 over 2016-2024). R = entry price minus its first stop
   (max(Upper band, VWAP) for longs).
2. **B9A**: Brooks confluence (exactly one of wedge, micro double, double, expanding triangle) on 60-minute
   bars, QQQ (research/brooks.py rule B9a, scan form: the first signal of the day, entered at the open of the
   next 60-minute bar). Beat random in 100% of draws held to 15:55 (lead B9as_60|QQQ, Dec 14, 8/9 years,
   deflated Sharpe 0.64). R = distance from entry to the signal's own protective stop (Sig.stop).
3. **Any candidate of the Dec 21 list** (opening_ema60_double ... open_fade_late) whose rule version beat random
   entries in at least 95% of draws on 2016-2024, with R = its own first stop distance. Decided by that rule
   alone; if none did, there is no third set.

## What is measured first (reported, decides nothing)

For every entry: the most favourable and most adverse move before 15:55 (MFE, MAE), in R and in % of price,
by fund and by entry time (09:30-10:30, 10:30-12:00, 12:00-14:00, 14:00-15:55), and the share of entries that
reach +1R, +2R before -1R. Set beside what Brooks teaches (knowledge-base/sme catalog): 1R targets only when
the odds are 60% or better, otherwise 2R or a measured move (13A); stops beyond the last major swing, wide stop
with small size in a strong trend (14A, 14C); hold swings, don't exit on one opposite bar (13A, 14C); tighten
to breakeven after a weak entry bar (15A, candidate); stop-entry scalps don't pay in tight ranges (18D).

## The stop and target pairs (8, all counted as trials)

R is each entry's own first stop distance. Size: risk 0.05% of the account on the pair's stop distance
(Nil, Dec 18), whole shares, $50,000 notional cap, one fresh $100,000 account a year.

| Pair | Stop | Target | Other | Brooks's reason |
|---|---|---|---|---|
| E0 | the entry's own exit (NBB: its band/VWAP trail; B9A: none, hold to 15:55) | none | | baseline as first tested |
| E1 | 1R | 1R | | scalp: pays only at 60%+ odds |
| E2 | 1R | 2R | | the default when odds are 40-50% |
| E3 | 1R | none, 15:55 | | hold the swing |
| E4 | 1R | 2R | stop to entry + 1 cent once a bar's high (low) reaches +1R | tighten after follow-through fails |
| E5 | 1R | 1R | out at the open 6 bars (30 min) after entry | a scalp must work quickly |
| E6 | 2R | 2R | | wide stop, small size, higher odds |
| E7 | 0.5R | 1R | | tight stop: lower odds, same reward |

No 0.025%/0.05% fixed-percent pair here: the trend-day thread is testing that on its repeat rule.

## How exits are simulated (one research simulator for all pairs)

5-minute regular-hours bars, 2016-2024 only (2025-2026 stays locked). Entry at the entry bar's open plus half
the spread. Stop: filled at the stop price less the stop slippage in the lab cost model (universe.costs_for),
or at the bar's open if it opens through the stop. Target: filled at the target only when a bar trades 1 cent
through it. A bar that touches both counts as the stop. Time exit and 15:55 exit at that bar's open less half
the spread. Fees: SEC fee and FINRA TAF on sells. E0 for NBB uses the live engine's own trades as they were.
Not modelled in the simulator (the live engine has them): the 1% daily stop, the fill-drift and cost-share
lessons, and the one-index-bet limit for trades the new exits keep open longer; the report says so.

## Walk-forward choice (the only tuning)

For each entry set separately, for each test year 2019-2024: pick the pair with the highest net dollars over
all earlier design years (2016 up to the year before; ties go to the lower-numbered pair). If no pair made
money on the earlier years, that test year trades nothing (net 0, not an up year). The unseen-year record is
the six test years strung together.

## Pass rules (each entry set on its own, on the unseen years 2019-2024)

1. Net profit after all costs.
2. Made money in at least 70% of the 6 unseen years (5 of 6).
3. Beat random entries in at least 95% of 200 draws: same number of trades per year, a random design day of
   that year, a random entry bar in the set's entry window (NBB 10:00-15:00, B9A 10:30-15:30, others their own
   window), a random way, the same pair's exits with the same R in % of price, same costs.
4. Deflated Sharpe at least 0.95 on the unseen daily P&L, counting every trial in trials.jsonl plus 8 per set.
5. PBO across the 8 pairs (daily P&L, 2016-2024) under 0.2.
6. Random-walk gate: the whole procedure on the random walk with jumping daily volatility must NOT beat random
   entries in 95% of draws.
7. At least 300 unseen-year trades.

Also reported for each set: dollars a year on the unseen years, years up, share of green days (of days with a
trade), worst drop (largest fall of the unseen-year running total), the pair picked each year, and whether it
meets the combined desk's joining test (net > 0 and beat random 95%).

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper only on Nil's signature.
Nothing live changes in this round. A fail is final for that set's exits: no re-tuning of these pairs.

## Result (Dec 22 2026, run 50956717170): no entry set passed

On the unseen years 2019-2024, with the pair picked each year from earlier years only:
- **NBB** (noise-band breakout, SPY/QQQ): $1,768 a year ($10,609, 1,142 trades), up in 4 of 6 years, 42% of trading days green, worst drop -$1,838, beat random 100%, deflated Sharpe 0.34. Failed years up and deflated Sharpe. From 2021 the pick was E3 (1R stop, hold to 15:55), which was also the best pair over 2016-2024 ($14,759 vs $11,886 for its own trail).
- **B9A** (Brooks hourly confluence, QQQ): $861 a year ($5,167, 644 trades), up in 5 of 6 years, 54% green days, worst drop -$1,336, beat random 100%, deflated Sharpe 0.13, PBO 0.26. Failed deflated Sharpe and PBO. Its own exit (no stop, hold to 15:55) stayed best.
- No Dec 21 candidate beat random, so there was no third set.

What it shows: on both entry sets, holding to the close beat every fixed target (1R, 2R, breakeven, 30-minute scalp, wide or tight stops); the 1R scalp won 53-55% of the time but made the least. Noise-band entries made most of their move early: QQQ entries before 10:30 reached +1R before -1R 59% of the time, after 14:00 only 47%. Both sets meet the combined desk's joining test (net > 0 and beat random 95% on unseen years). Full report: knowledge-base/research/patterns/exits-round-1-v1-2026-12-22.md. These pairs are not re-tuned.
