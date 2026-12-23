# Swing holds with the bigger trend (pre-registered Dec 23 2026, before any run)

Why: Nil, Dec 23 2026: "its the 2nd week of regular trading and we haven't been able to lock on a strategy ..
the incremental wins shouldn't be this hard.. we are missing something", and, on testing 2-5 day holds in the
direction of the bigger trend with a few modest strategies together: "thats fine if we read the market right more
often than not and the stop loss kicks in even if we miss". Every intraday rule so far has failed; the index ETFs
trend over days, so this tests holding for days instead. History only: live trading stays flat by the close and
nothing here is signed, switched on or deployed.

## Data and years

All eight ETFs (SPY, QQQ, IWM, XLK, XLF, XLE, GLD, UNG), 5-minute bars, split and dividend adjusted (so dividends
are in the price for longs and shorts alike), 2016-2024. 2025-2026 stay locked. Daily values are built from the
5-minute bars of each regular session.

## No look-ahead

A signal uses completed earlier sessions plus today's price at 15:55 ET (the open of the last 5-minute bar).
Entries fill at that 15:55 open plus half the spread. Nothing reads the 16:00 close of the signal day.

## The bigger trend (all three strategies)

- 100-day average of daily closes (SMA100), and SMA100 twenty sessions earlier.
- Up-trend: today's 15:55 price above SMA100 and SMA100 higher than twenty sessions ago. Down-trend: the mirror.
  Longs only in an up-trend, shorts only in a down-trend.

## The three strategies (fixed numbers, nothing tuned)

ATR = 14-day average true range of completed daily bars.

- **A, pullback in the trend:** RSI(2) of daily closes (today's 15:55 price as the last value) below 10 in an
  up-trend: long; above 90 in a down-trend: short. Exit at 15:55 on the first day from the second session on
  when the 15:55 price is back above (long) / below (short) the 5-day average, or at 15:55 of the 5th session
  after entry. Stop 2.5 ATR from entry.
- **B, breakout with the trend:** 15:55 price above the highest daily close of the prior 20 sessions in an
  up-trend: long; below the lowest in a down-trend: short. Exit at 15:55 of the 5th session after entry. Stop
  2 ATR from entry.
- **C, quiet day in the trend:** today's range to 15:55 the narrowest of the last 7 sessions (NR7) in an
  up-trend: long; in a down-trend: short. Exit at 15:55 of the 3rd session after entry. Stop 2 ATR from entry.

One position per ETF per strategy at a time (the three run side by side as separate sleeves). Holds are 2-5
sessions except when the stop trades.

## The stop overnight

The stop is checked on every 5-minute bar after entry. When a session opens beyond the stop, the trade exits at
that open (the gap fill), not at the stop; otherwise at the stop minus the usual stop slippage. Reported: how
often a stop filled at an open beyond it, and the worst loss as a multiple of the planned risk.

## Size

Risk 0.05% of a $100,000 account ($50) per trade, $50,000 notional cap. Two sizes, both reported:
- **Plan:** shares = $50 / stop distance.
- **Gap-allowed:** shares = $50 / (stop distance + that ETF's 95th-percentile overnight gap over the prior 250
  sessions), so a typical bad gap still costs about $50.

## Costs

Half the spread on each fill, SEC/FINRA fees on sells, stop slippage, and a borrow fee on shorts for each
calendar day held: 0.3% a year (SPY, QQQ, IWM, XLK, XLF, XLE), 0.5% (GLD), 2% (UNG). Not included: margin
interest on longs (none needed at these sizes) and hard-to-borrow recalls.

## Pass rules (each strategy at plan size, and the three together)

1. Net profit after all costs, 2016-2024.
2. Up in at least 7 of the 9 years (70%).
3. Beat random entries in at least 95% of 200 draws: the same number of trades per ETF per year, the same side
   (so the trend's drift is in the random trades too), a random entry day in that year, the same exit kind
   (same hold rule and same ATR stop).
4. Deflated Sharpe at least 0.95 on daily P&L, counting every trial in trials.jsonl plus the 8 here
   (A, B, C, together, each at both sizes).
5. PBO under 0.2 across those 8 configurations.
6. Random-walk gate: the same procedure on the random walk must NOT beat random entries in 95% of draws.
7. At least 300 trades.

Reported as well: dollars a year, years up, share of green days (days holding a position), worst drop, how often
the trade's direction was right over the hold and the average win vs average loss, long and short apart, against
SPY buy-and-hold and against holding the same ETF long for the same days, and whether the three together are
steadier (daily P&L spread, worst drop, years up) than each alone.

A pass earns 3 independent reviewers, then one vault run, then a decision by Nil. A fail is final for these rules.

## Result (Dec 23 2026, run 51211416199): nothing passed; final for these rules

At plan size ($50 risk), 2016-2024: all three together $599 a year ($5,394, 3,087 trades), up in 8 of 9 years, 53%
of held days green, worst drop -$1,277; A $75 a year (4/9), B $371 (7/9), C $153 (5/9). Every one FAILED beat-random
(0-36% against random entries on the same side) and deflated Sharpe (0.00-0.05); PBO 0.03 and the random-walk gate
were fine. The trades read the direction right 55% of the time over the hold (longs 56%, shorts 50%), with average
win $25 vs loss $27, but holding the same ETFs long on the same days made about the same ($5,418 vs $5,286 for the
longs): the profit is the market's upward drift, not timing. Shorts made $107 in total. Overnight: 97 of 427 stops
(23%) filled at an open beyond the stop; worst loss 1.96x the planned risk ($94 on $50). Sizing for the gap cut the
worst loss to $65 and the profit to $379 a year. SPY buy-and-hold with $100,000 made $237,596 over the same years.
Together vs alone: more years up (8/9) than any one alone, but not a better return per dollar of worst drop than B
alone. Full report: knowledge-base/research/patterns/swing-trend-2026-12-23.md.
