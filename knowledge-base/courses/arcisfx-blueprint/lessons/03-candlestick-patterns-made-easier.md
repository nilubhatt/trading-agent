# Lesson 3 — Candlestick Patterns Made Easy(er) (52:33)

Coverage: slide lesson, 20 frames sampled; slides seen well. Spoken detail between slides not captured.

## Key ideas
- For each pattern ask: what does it look like, how probable is it, and how big is the stop
  (risk) it needs.
- Patterns only count at a chart level. Timeframes he uses them on: 5 min, 15 min, 1 hour,
  4 hour, 1 day, 1 week.
- Chart levels that qualify a pattern: support/resistance lines (hourly, daily, weekly),
  trend lines (hourly, daily, weekly), moving averages 20, 50 and 200, and Fibonacci levels
  38.2, 50 (written as "59" on the slide, almost certainly 50), 61.8 and 78.6.

## Patterns and his grading (slide labels)
| Pattern | Shape | Probability / stop |
|---|---|---|
| Dark Cloud Cover (DCC) | up candle, then down candle opening above and closing deep into it | high prob / bigger stop |
| Piercing pattern | mirror of DCC at a low | high prob / bigger stop |
| Engulfing | second body engulfs the first | high |
| Shaven head | full body, no wick at one end | medium prob / tighter stop |
| Hammer / gravestone (shaven-head versions) | small body at one end, long wick | lower prob |
| Doji star | open ≈ close, cross | lower prob |
| One up / one down (1U/1D) | long lower wick candle then long upper wick candle | medium prob / medium stop |
| Tweezer | matching highs or lows | medium |
| Dragonfly, spike high/low | long single wick | lower |
| 3 step | up, small down, up | medium prob / smaller stop |

## His ranking table (rank, probability /10, risk /10, overall)
- Rank 1: DCC 8/6 = 14; Piercing 8/6 = 14; Engulfing 9/5 = 14; Shaven head 6/8 = 14.
- Rank 2: Hammer/gravestone 5/8 = 13.
- Rank 3: Star 4/8 = 12.
- Rank 4: 1U/1D 6/5 = 11; Tweezer 6/5 = 11.
- Rank 5: Dragonfly 5/5 = 10; Spike high/low 5/5 = 10; 3 step 4/6 = 10.
(Risk score: higher = smaller stop needed, as read from the table.)

## Rules usable by the agent
- Trade a reversal candle only when it forms at a qualifying level (S/R, trend line, 20/50/200 MA,
  Fib 38.2/50/61.8/78.6). A pattern in open space is ignored.
- Prefer rank-1 patterns (engulfing, DCC, piercing, shaven head). Stop beyond the pattern's
  extreme; DCC/piercing need wider stops, so size down.
- All of these are codable from OHLC on 5 and 15 minute bars for the ETF list.

## Swing / multi-day
- Same patterns on 4H/daily/weekly are swing signals; intraday use is the 5/15 min versions only.
