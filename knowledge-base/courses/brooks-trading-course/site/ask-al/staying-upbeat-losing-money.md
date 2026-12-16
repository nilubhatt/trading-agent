# Ask Al: Staying upbeat losing money

- URL: https://www.brookstradingcourse.com/ask-al/staying-upbeat-losing-money/
- Date: March 20, 2016
- Citation id: "Brooks site, Ask Al: Staying upbeat losing money"
- Read as text on the public site, Dec 16 2026. Bar numbers refer to a chart not shown.

## Questions and Al's answers

**Q1. How to stay upbeat after nine straight losing years?** [psychology, stops, risk, scaling, scalping, swing]
He lost for about 10 years himself. Reviewing printed charts he saw a simple swing (buy a close, stop below the swing low) would work, then preferred taking many 1-point trades because it kept him engaged. Consistent losses are "almost certainly due to management and trade selection": traders buy too high or sell too low with stops that are too tight. Buying near a top or selling near a bottom needs a wide stop and a size small enough to bear it. Example: if you buy above bar 35, the right stop is below bar 18 (the swing low), not a few ticks under entry. Scale in once, only above a bull bar (bar 52) if a second leg down comes; do not add above a bear micro channel whose bull bar has a tail on top. Then raise the stop below the scale-in bar. Exit either at breakeven on the whole position, or breakeven on the first entry and profit on the second. He calls this high probability, even on volatile days.

## Ours (interpretation, not Brooks)
- For a bot the lesson is structural: stop at the swing extreme, size down to fit it, one pre-budgeted add only on a bull signal bar.
- The add filter (no add above a bull bar with a big top tail inside a bear micro channel) is codeable.

## Candidate rules
- Stop beyond the swing extreme instead of the signal bar: same as X10. untested.
- One pre-budgeted add with breakeven exit on the average: same as B40 with X31b. untested.
- QB1 (untested): scale-in filter: allow the single add only on a stop entry above a bull signal bar whose upper tail is < 25% of its range; skip the add if the prior 3+ bars form a bear micro channel (each high below the prior high).
