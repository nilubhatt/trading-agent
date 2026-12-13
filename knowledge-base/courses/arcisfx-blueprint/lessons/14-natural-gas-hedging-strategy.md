# Lesson 14 — Natural Gas Hedging Strategy (8:06)

Source: ArcisFX Swing Trading Blueprint, short promo-style video (BlackBull/TradingView banner) on natural gas futures, Dec 2023, 1H–4H chart. It has burned-in captions, but only 2–3 words show at a time, so the spoken explanation can't be read from frames. Notes from on-screen frames only.

## What's on screen
- Three-step rule shown as an overlay when a trade goes against you:
  1. **Pause the trade** (by hedging, not closing it).
  2. **Re-evaluate.**
  3. **Trade in the clear direction.**
- Chart: natural gas in a downtrend under the four MAs, price breaking down through a green demand zone (about 2.69–2.86) with a red resistance line above (~2.99) and support below (~2.50).
- He marks the green zone as the "hedging zone": a long was taken in the zone ("original position taken"); when price breaks below, a short hedge is opened at the bottom of the zone (red arrow), with a long trigger at the top of the zone (green arrow).
- Scenarios drawn: price rallies back up through the zone (lift the hedge, keep the long, target the upper resistance), or price chops inside the zone (trade between the two triggers) before choosing a direction.

## Codable intraday (for the agent)
- The two-trigger idea (a zone with a breakout trigger above and below, trade whichever breaks) is codable as a range-breakout / straddle-style entry without holding both sides at once.
- The "pause and re-evaluate" idea itself is a hedge in place of a stop, so it conflicts with our hard $100 stop (see lesson 10).

## Swing / multi-day content (flag for Nil)
- Holding a long and a hedging short through a multi-day natural gas move is swing-only and needs both sides open at once. Not usable under our rules as is.

## Not captured
- The spoken explanation (captions too fragmented to read from sampled frames).
