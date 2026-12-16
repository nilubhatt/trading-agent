# Ask Al: Trading Stops in Tight Trading Ranges

- URL: https://www.brookstradingcourse.com/ask-al/trading-stops-in-tight-trading-ranges/
- Date: July 18, 2015
- Citation id: "Brooks site, Ask Al: Trading Stops in Tight Trading Ranges"
- Read as text on the public site, Dec 16 2026. Bar numbers refer to a chart not shown.

## Questions and Al's answers

**Q1. Bought the bar 10 low for 2 points, stopped for 6 ticks one tick under the bar 5 low. Bad trade?** [stops, trading-ranges, scaling, risk]
The logic was understandable, but a stop one tick below the range low is a classic mistake: in tight ranges the market is "gunning for stops" because institutions on both sides know it won't go far. He would put stops at least 4, 5 or 6 ticks below the low and would rather buy more at the low: buy the bar 10 low, add at the bar 5 low, stop about 2 points (or 6 ticks) beyond, sized for the contracts. Stops on the borders of a tight range are "always a losing strategy"; keep them at least 3, 4 or 5 ticks beyond the prior extreme, not 1 or 2. The bar 13 buy was the second reversal up (third to fifth counting all).

**Comment Q. With a 4-point target / 2-point stop, wait to buy above 25 or 28?** [stops, trends, risk, beginners]
The Emini went Always In Long by the bar 15 close; buying then was reasonable only if willing to risk below 13-14. If you can risk only 2 points, wait for a pullback (above 28-30); five consecutive bull bars closing near their highs show strong buyers. "Sometimes the best choices are not ones that a trader wants."

## Ours (interpretation, not Brooks)
- In a tight range, the "1 tick beyond" convention in rules.md is what Brooks calls a losing placement; stops should sit a buffer beyond the range extreme.
- The comment answer supports "if the right stop exceeds your risk budget, wait for a pullback rather than tighten the stop".

## Candidate rules
- Range-edge buy with an add at the low: same as B40 / B92. untested.
- QB23 (untested): stop buffer in tight ranges: while F81 is on (or for B92, B40), place the protective stop max(4 ticks, 0.3 x R20) beyond the range extreme instead of 1 tick.
- QB24 (untested): if the setup's correct stop (beyond the swing extreme) is more than 3 x R20 from entry, skip the signal and arm a pullback entry instead (stop entry above the first pullback's signal bar), never a tighter stop.
