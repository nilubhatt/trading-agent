# Lesson 7 — Live Session 4: Advanced Chart Patterns (46:07)

Source: ArcisFX Swing Trading Blueprint, live session. He walks through a written handout ("Advanced Chart Pattern Trading Lesson", ~13 pages) and then shows live charts (S&P 500 weekly, gold daily, energy names: URA, natural gas 4H, UEC, Brent, WTI). Notes from on-screen frames only (no captions); spoken commentary not captured.

## Key ideas
- Goal of the handout: common and lesser-known chart patterns, how to trade each, and psychological traps such as false breakouts.
- Every pattern in the handout has the same shape: definition, a chart, a "Trading Strategy" line, and homework (find examples on your own charts).
- Charts in the handout all show price with one short moving average (red line) used as a trend guide.

## Patterns and the trading rule given for each
| Pattern | What it is | Entry rule shown | Stop / notes |
|---|---|---|---|
| Double top / double bottom | Two peaks (or troughs) at a similar level; failure to break signals reversal | Breakout of the neckline after the second peak/trough | Stop above/below the second peak/trough |
| Cup and handle | Rounded base then a small pullback "handle" | Enter on the breakout above the handle's resistance | — |
| Flag / pennant | Sharp move (pole) then a small channel or converging triangle; continuation | Breakout in the direction of the pole | Homework: spot on several timeframes |
| Ascending / descending triangle | Flat resistance with higher lows (bullish), or flat support with lower highs (bearish) | Breakout of the flat side | — |
| Head and shoulders / inverse | Three peaks (troughs), middle one extreme, neckline under/over them | Break of the neckline | Inverse version at the bottom of a downtrend is bullish |
| Megaphone (broadening) | Higher highs and lower lows, expanding | Trade the breakout after the third touch of a boundary | Most common in volatile markets |
| Rising / falling wedge | Converging channel sloping up (rising, usually bearish) or down (falling, usually bullish) | Break of the wedge against its slope | — |
| Bump and run | Sharp, unsustainable rise or fall ("bump") then reversal back to the prior trend | Enter after the bump as the reversal starts | — |
| False breakout (trap) | Price pokes through a level then falls back inside | Trade the opposite direction once the failure confirms | Homework asks what the psychological driver was |

## Live chart part
- S&P 500 weekly: long falling channel (2022) broken upward, then a rising channel into 2024; demand zones (green) and the four MAs from lesson 2.
- Gold daily: rising channel with green demand zones after each break; pullbacks into the zone and the green MA.
- Energy: natural gas 4H in a falling channel with supply zones (red) above; WTI daily with an arrow marking a rejection at resistance.

## Codable intraday (for the agent)
- Most of these are detectable on 5m/15m bars with swing-point logic: double top/bottom (two pivots within a tolerance + neckline break), triangles (flat side + converging pivots), flags (impulse leg + small counter channel), wedges, and false breakouts (close back inside a level within N bars).
- Clear, codable rules given: entry on neckline/boundary break; stop beyond the second peak/trough (double top/bottom). These map onto our $100 stop + trailing stop.
- False-breakout fade is especially useful intraday around the opening range and prior-day high/low.
- Megaphone "third touch" is vaguer; lower priority.
- No targets, sizes or confirmation filters were shown on screen; we must define them ourselves and test.

## Swing / multi-day content (flag for Nil)
- The examples are daily and 4H forex and index charts held for days to weeks. The patterns themselves are timeframe-neutral, so this lesson conflicts little with flat-by-close as long as we detect them on intraday bars.

## Not captured
- Spoken commentary and any Q&A in the live session.
