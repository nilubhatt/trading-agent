# Lesson 24 — Advanced Candlestick Trading (1:25:56)

Source: ArcisFX Swing Trading Blueprint, a live session. He walks through two written documents ("The 7 Steps of the Swing Trading Blueprint" and "Advanced Candlestick Trading Techniques"), then live TradingView charts. Notes from on-screen frames only; this is one of the best-captured lessons because the documents are on screen.

Side note seen on screen: his separate community site has a "Video Transcripts" post with text transcripts of the course videos, and a Nison PDF download. That site is not this Circle course; reading it would need Nil's say-so and access (see README).

## The 7 Steps of the Swing Trading Blueprint (the method in one list)
1. **Define the medium-term trend.** 20/50/100/200 SMA on higher timeframes (daily, weekly) to filter noise; a rising set of MAs = uptrend, falling = downtrend. Use trend lines, channels and S/R zones to say whether the market is trending, ranging or reversing. Swings last "a few days to weeks".
2. **Identify entry and exit points.** Key zones: S/R where price reversed or consolidated before; Fibonacci 38.2/50/61.8/78.6 as pullback areas. **Round numbers** (e.g. 800, 80, 8 depending on price) act as magnets and potential exits, especially when the market shows exhaustion near them.
3. **Define the entry signal (trigger).** Candlestick patterns (engulfing, hammer family, inverted hammer, hanging man, piercing, morning/evening star); indicators (Stochastic, RSI, MACD; RSI divergence for reversals, MACD crossovers to confirm); **5/13 MA crossover on the hourly chart** for precise timing within the higher-timeframe trend; **Bollinger "third pierce"** with SD set to 2.5 or 3; **BOPB** — after a breakout from a pattern (triangle, wedge), wait for the pullback to the breakout level, then enter.
4. **Manage risk and position sizing.** Risk 1–2% of the account per trade. **Use stop-loss orders**, placed just beyond critical levels (S/R zones or candle wicks). If the market moves against you, hedge (opposite trade) or adjust stops; as a trade moves in your favour, **move stops to breakeven or trail them to lock in profit.**
5. **Handle psychological triggers (FOMO, FUD).** Routines, breathing, a trading journal; written rules for entry and exit.
6. **Trade management and exit strategy.** (Heading highlighted; body not captured.)
7. **Monitoring and adjusting to market conditions.** (Heading highlighted; body not captured.) His handwritten note on the slide: "Draw your lines".

**Ed Seykota's "Whipsaw Song" rules** (he plays the song): 1) cut losses quickly — don't hold losers hoping they'll come back; 2) let profits run — ride the trend while it moves your way; 3) risk management is key — protect capital, risk only what you can afford; 4) adapt to market conditions; 5) trading is about discipline.

## Advanced candlestick techniques (document)
- **Piercing / Dark Cloud Cover:** two-candle reversals at trend extremes. Piercing = at the bottom of a downtrend, a strong green candle closing more than halfway into the prior red candle. Dark cloud = at the top of an uptrend, a red candle covering more than half the prior green candle. Example: AUDUSD.
- **Hanging man / hammer with Fibonacci:** a hanging man at the top, or a hammer at the bottom, is stronger when it lands on a 38.2/50/61.8% retracement. Examples: AUDUSD 1H hammers at a low (boxed), a long-wick rejection candle at a high.
- **Triple tops/bottoms in candle terms** (from Nison): three mountain top, three Buddha top (head-and-shoulders form), and their inverted bottoms — three river bottom / inverted three Buddha — signalling buyers regaining control.
- **Core steps for trading any candlestick pattern:**
  1. Identify the pattern **at a key level** (support, resistance, Fib retracement).
  2. Validate with confluence: volume, S/R, moving averages, key levels.
  3. Enter with precision: a BOPB entry, or wait for a retracement to a significant level.
  4. Set stops beyond recent highs/lows; set realistic targets from the pattern's strength and market context.
- **Homework:** mark three instances of each pattern across markets; study at least two failed patterns and why they failed (weak volume, wrong context); journal each pattern's results.

## Live charts
Gold 4H and daily, BTC 4H and daily, silver daily, platinum daily: MAs, trend lines, demand zones (green), supply zones (red), and circled pullback touches. BTC daily: a falling trend line broken, then higher lows each touching the rising MAs (circled) inside a rising channel.

## Codable intraday (for the agent)
- **The candlestick rule set is directly codable:** pattern detected *only* at a key level (prior-day high/low, VWAP, round number, Fib of the morning range) + one confluence (MA or volume) → enter on the candle close or a BOPB retest → stop beyond the pattern's wick → trailing stop once ahead. This matches our $100 stop / trailing-stop design.
- **Round-number magnets** (e.g. SPY at whole/5-dollar levels) as targets or reaction levels.
- **Breakeven then trail** is exactly step 4 here — supports our trailing-stop rule.
- 5/13 crossover on a short timeframe aligned with the higher-timeframe MA trend.

## Swing / multi-day content (flag for Nil)
- Trend defined on daily/weekly, swings held days to weeks.
- Note: this written method **does use stop-losses** (beyond levels or wicks) and breakeven/trailing stops, with hedging as an alternative — less in conflict with our hard stops than lessons 10 and 22 suggested.

## Not captured
- Speech; bodies of steps 6 and 7; some pattern exhibits.
