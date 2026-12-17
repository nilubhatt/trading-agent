# Choppy-day sit-out filter: test plan (written Dec 17 2026, before any result)

**Nil, Dec 17 2026, in his words:** "it is important to sit out on a very volatile day unless we know it
is not volatile. It is just going one way." He said "Yes of course" to building it as a filter and
testing it on the history before it goes live.

## The filter (code: `src/trading_agent/chop.py`, hook in `engine.py`, off by default)

Uses only bars already closed today, recomputed on every bar.

1. **Wild day:** today's range so far is at least **1.5x** the ETF's usual range by the same time of
   day (average of the last 10 sessions). Same time of day, not the quiet-day rule's square-root pace,
   because the first half hour is always busier: the square-root pace would call most mornings wild.
2. **Too early:** on a wild day, no entries until **6 bars** (30 minutes) show what kind of day it is
   ("sit out unless we know").
3. **One-way** (Brooks's tight channel / trend from the open) needs all three:
   - efficiency of today's closes (net move / total path) **>= 0.5** (a random walk of 12 bars
     averages about 0.3);
   - last close in the **outer third** of the day's range on the side of the move (small pullback);
   - closes crossed the middle of the day's range **at most 2 times**.
4. **Choppy** (Brooks's trading range: keeps reversing through its middle) = wild and not one-way: no
   new entries while it stays that way.

Settings are in `groups.<g>.sit_out.*` with the quiet-day ones: human-only (sign-params), the nightly
review can't change them. Thresholds were set from Brooks's definitions and the random-walk
arithmetic above, not fitted to the data, and they are not changed after a failure.

## The test (`research/chop_test.py`, workflow "pattern research", action `chop`)

Design years 2016-2024 only; the locked 2025-2026 years are not read.

**Part A, the day types** (no strategy): label each ETF-day at 10:30, then measure the rest of the
day (efficiency, middle crossings, ends as a Brooks trend day, morning direction carried on). Same on
a random walk whose daily volatility jumps (wild days, but nothing to tell apart). The label carries
information only where the real one-way vs choppy gap is clearly bigger than the random walk's.

**Part B, the live setup** (signed settings v5: climax_range_fade on index + commodities,
orb_placeholder on sectors, with the Dec 16 lessons), one fresh $100,000 account a year, spread, fees
and stop slippage counted. Versions: `off`, `main` (as above), `with_move` (main, and on a wild one-way
day only entries with the move), `wider` (wild at 1.25x). Exactly these four; every one is reported.

**Pass rules** (each version, whole account and per group), all four:
1. net beats `off` over 2016-2024;
2. better or the same in at least 70% of the years where it changed anything;
3. beat random: the trades it removed lost more than the same number of trades removed at random from
   the `off` run (same group) in at least 95% of 200 draws;
4. probability of backtest overfitting across the four versions (daily P&L) under 0.2.

**Random-walk gate:** on the random walk, `main` must NOT beat random removals 95% of the time (on a
random walk every trade loses its costs, so removing trades always "helps"; the filter must not help
more than chance there).

A pass earns one run on the locked years (only on Nil's go-ahead), then paper trading only once Nil
signs `chop_filter: true` with sign-params. A failure is recorded here and the thresholds stay as written.

Results: `chop-filter-<date>.md` / `.json` in this folder.
