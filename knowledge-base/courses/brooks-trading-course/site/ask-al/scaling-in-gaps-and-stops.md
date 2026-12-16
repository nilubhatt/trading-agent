# Ask Al: Scaling in, gaps, and stops

- URL: https://www.brookstradingcourse.com/ask-al/scaling-in-gaps-and-stops/
- Date: July 12, 2015
- Citation id: "Brooks site, Ask Al: Scaling in, gaps, and stops"
- Read as text on the public site, Dec 16 2026. Bar numbers refer to a chart not shown.

## Questions and Al's answers

**Q1. Bought the 36 low for 2 points, 5-point stop, added 2 points lower, exited the 41 close. Comment?** [scaling, stops, breakouts, climaxes, news, trends]
All acceptable, but buying new lows while gaps are still forming downward (a pullback high staying below an earlier broken low) has a much lower chance than buying after the gaps close. "The wider the stop, the less likely you get stopped out": a 10-point stop with a scale-in would have done great; 4-5 points is usually enough. Breakouts should shrink; this FOMC-day breakout grew, which is unusual; weak bulls were flushed, then strong bulls bought and bears stopped selling after consecutive sell climaxes, a wedge and two-sided trading before the report. He reviewed his own trades (several sells, buys; one late unfilled limit).

**Q2. Standard signal-bar stop or another stop for reversal buys?** [stops, scaling, reversals, trading-ranges]
Same as "Stop management & scaling in" Q1: stop one tick beyond the signal bar for most traders; or buy small above the signal bar, add at its low, wide stop, if confident and trading small. Both mathematically acceptable.

**Comment Q. How many limits go unfilled, and did traders sell below the 23 low after the strong 24 breakout bar?** [orders, breakouts]
No count. When a limit nearly fills but doesn't, he often chases with a new limit, then at market if that fails; he places limits where he expects a fill, which keeps him from being trapped. After the big bear breakout bar, traders sold above bars, sold the breakout test and sold the 50% pullback, all at about the same price.

## Ours (interpretation, not Brooks)
- Open gaps (measuring gaps) as a counter-trend block is codeable and not in rules.md as a filter.
- Execution note for paper fills: limit orders at the exact level often miss; our simulator should not assume fills on touch.

## Candidate rules
- Signal-bar stop vs add-at-low wide stop: same as B40 / conflict 1 in rules.md section 6. untested.
- QB25 (untested): open-gap filter: after a bear breakout, while the latest k = 2 swing high stays below the swing low that the breakout broke (gap open), block counter-trend buys (B13, B40, B92 longs); unblock once price trades above that broken low. Mirror for bull breakouts.
