# Lesson 10 — Live Session 7: Risk Management and Hedging (1:02:06)

Source: ArcisFX Swing Trading Blueprint, live session over a Google Doc handout ("Risk Management and Hedging") plus one annotated gold daily chart. Notes from on-screen frames only.

## Core principles
- **Risk per trade:** no more than 1–2% of the account. He says this leaves room for hedging without large losses.
- **Position sizing with the hedge in mind:** size the position so a hedge can be added and still keep a balanced position.

## His main idea: hedge instead of using stop losses
- "Hedging over stop losses: the smarter approach." Instead of a stop, when price nears a key support/resistance he opens an opposite position (a hedge) to ride out a retracement, then removes it.
- **Partial hedge:** a smaller opposite position; keeps some upside while cutting risk.
- **Full hedge:** equal and opposite; for very volatile markets or major economic announcements; freezes the position until removed.
- **When to exit the hedge:** once the market stabilises after the volatile period/event; once the original direction is confirmed (breakout, continuation); or exit both if new technical/fundamental information changes the setup.
- Psychological reasons he gives: avoids "stop hunts" (a dip that just hits stops before continuing), more confidence to hold, less emotional reaction.
- Suited markets: forex (correlated pairs), commodities (gold, silver, oil; or a correlated asset such as USD for oil), indices (hedge S&P 500 / NASDAQ with correlated assets or ETFs), cross-asset (e.g. gold or USD against stock exposure).

## Worked example on screen (gold daily, 2024)
- Long +1 at a pullback to the MA in an uptrend.
- Hedge −1 (a short) at resistance as price stalls.
- Un-hedge (take profit on the short, +1) and long +1 again on the pullback bounce.
- Final take profit "+2 (+1) = +3" units in total.

## Practical steps (partly seen)
- Set entry and exit conditions for the hedge in advance; adjust partial vs. full exposure to your confidence and volatility.
- Psychological checkpoint: note how the hedge affected your patience/anxiety.
- Homework: practise full and partial hedges on a demo account; review trades where a hedge was needed or missed; journal how hedging changed decisions.

## Codable intraday (for the agent)
- 1–2% risk per trade: our $100 per trade on $100k is 0.1%, well inside his range.
- **Most of this does not fit our rules.** Holding a long and a short at the same time in the same ETF isn't possible in one Alpaca account (positions net), and our risk gate needs a hard stop on every trade. A hedge has no fixed maximum loss.
- Usable parts: scale out / re-enter around key levels (sell part at resistance, re-add on the pullback) is the same profit logic without a simultaneous opposite position, and fits our trailing-stop design. Also: cut size or stand aside into major news (matches lesson 9's calendar filter).

## Swing / multi-day content and conflicts (flag for Nil)
- Hedging instead of stops is a multi-day swing technique and directly conflicts with our hard-coded $100 max risk per trade and the risk gate. I recommend not using it, but it's Nil's call. Partial profit-taking at resistance is the intraday-compatible piece.

## Not captured
- Spoken commentary; part of the "practical steps" section.
