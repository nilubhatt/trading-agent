# Ask Al: Trading range days price action

- URL: https://www.brookstradingcourse.com/ask-al/trading-range-days-price-action/
- Date: March 6, 2016
- Citation id: "Brooks site, Ask Al: Trading range days price action"
- Read as text on the public site, Dec 16 2026. Bar numbers refer to a chart not shown.

## Questions and Al's answers

**Q1. Why expect bar 49 to test the 47 low after a micro double bottom?** [trading-ranges, scaling, orders, reversals]
On a trading range day he assumes breakouts will reverse, so you can buy below almost anything (and sell above almost anything) with a wide stop and scale in. A 10-point rally or a 4-5 bar plunge does not make it a trend day. He bought the bar 53 bull reversal expecting a return to the top, "Probably 70 percent chance". Big bounces during a sell-off point to a trading range day.

**Q2. Is fading measured-move targets good enough for a 1-point scalp?** [measured-moves, targets, trends, trading-ranges, scalping]
Context decides. MM targets are just another support/resistance like prior highs/lows and lines. Fading them is fine with supportive context but buying a limit at an MM target in a strong bear trend is a mistake. His priors: on a trend day "80 percent of reversals will fail"; on a trading range day "80 percent of breakouts will fail". He fades more readily in ranges and after climaxes.

**Q3. When would you hold a scalp for a swing?** [scalping, swing, trading-ranges, orders]
On a trading range day he scalps with limit orders: about 40 or more 1-point scalps were available that day; he takes many, some 2-point, with a high win rate. Repeated failed breakouts confirm the range.

**Q4. Exiting winners at breakeven and holding losers?** [trading-ranges, swing, scalping, reversals]
A range day keeps pretending to become a trend day, tempting a 10-20 point hold that rarely comes. He would only switch to swinging if the day clearly changed, e.g. a big bull bar closing on its high. Otherwise take 1-2 points; he prefers selling above bars and scaling in higher.

**Q5. Selling the close of the third bear bar with a wide stop, then reversing long.** [trading-ranges, stops, reversals, double-tops-bottoms]
"A little bit aggressive" since a double bottom had already formed; the wide stop was acceptable but too stressful for him. Inside a tight range within a range day he would not enter on stops; wait for a very strong breakout. Treat a range as a range until it is clearly wrong.

**Comment Q (J). Do you trade calendar spreads?** [markets-etfs-stocks, options]
Rarely (extra management). He trades ETFs, stocks and options on them (outright puts/calls or spreads); day trades mostly the Emini, with CL, bonds and Forex (EURUSD) as favourites. A beginner question from Shu (take only the best swing with stop entries?) had no reply.

## Ours (interpretation, not Brooks)
- The 80/80 priors are the clearest numbers here: they define the expected base rate for fades by day type. Our measurement step should check whether ETF 5-minute data shows anything close to 80% failure of range-day breakouts.
- Day-type switch "only on a big trend bar closing on its extreme" is codeable as the exit from range mode.

## Candidate rules
- Range-day limit fades with pre-budgeted scale-in: same as B40 (and F51 for the TR-day trigger). untested.
- QB2 (untested): measured-move target fade: on a day classified as trading range (F51 / F20 TR), place a limit fade at the first test of a measured-move projection of the day's leg (X12 projection), stop 1 x the signal bar's range beyond, 1R target; never on a day classified trend (F55 P1/P2).
- QB3 (untested): range-mode exit: once range mode is on, stay in it (no stop-entry breakouts, scalp targets only) until a trend bar >= 1.5 x R20 closes in its outer 10%; then allow with-trend swing targets (2R).
