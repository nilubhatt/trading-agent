# Lesson 19 — Swing Trading Blueprint 2nd Live Session Pre-Record 3 (27:19)

Source: ArcisFX Swing Trading Blueprint. Continues the "Full Script: Video 2" PDF (sections III.2–III.4: moving averages, Bollinger Bands, Fibonacci), with EURUSD daily/weekly charts. Notes from on-screen frames only.

## III.2 Moving averages
- **20, 50, 100, 200 SMA** as dynamic S/R and trend.
  - 20 SMA: short-term trades. 50 SMA: smooths noise for mid-term trends. 100 SMA: strong S/R in larger moves. 200 SMA: long-term standard; institutions rely on it.
- **Entry timing: short-term MA crossover, e.g. 5/13 on the 1-hour chart,** to time entries for trades based on the daily chart. Confirm with a candlestick pattern that lines up with the crossover.

## III.3 Bollinger Bands
- Chart: EURUSD daily 2021–2023 with Bollinger Bands overlaid (blue shaded), price walking down the lower band in the 2022 downtrend.
- **Key strategies:**
  - **Mean reversion:** price at the upper or lower band → expect a move back to the middle band.
  - **Breakout squeeze:** narrow bands often come before a breakout.
  - **3rd pierce reversal:** a third touch of a band may signal a reversal; widening to **2.5 or 3 standard deviations** gives extreme overbought/oversold signals.
- Don't rely on band touches alone; confirm with price action, patterns or divergence. Stops beyond the bands to avoid being stopped by minor volatility.
- Homework: test 2, 2.5 and 3 deviations; study failed touches.

## III.4 Fibonacci retracements
- **38.2%:** shallow; used in strong trends — a pullback that only reaches 38.2% means the trend will likely continue strongly.
- **50%:** not a Fibonacci ratio, but one of the most frequent retracement levels.
- **61.8% (golden ratio / "golden pocket"):** iconic but **often overcrowded with orders; expect fake-outs or sharp reversals.**
- **78.6% ("last chance"):** often marks a significant reversal; a strong reaction is likely.
- Overcrowded levels like 61.8% can deceive; confirm with other indicators. Stops near the Fib levels (or hedges).
- Charts: EURUSD weekly 2023–24 retracement from the 1.1216 high to the 1.0447 low with the shaded Fib zones; EURUSD daily 2021 retracement where the rally stalled in the 0.618–0.786 zone before a long decline.

## Codable intraday (for the agent)
- **EMA/SMA 5/13 crossover on the entry timeframe + candle confirmation, in the direction of the 20/50/100/200 SMA trend** — a clean rule set to backtest on 5m with 1H trend.
- **Bollinger rules:** mean reversion to the middle band (good for UNG and choppy days); squeeze breakout (bandwidth percentile low → trade the break); 3rd pierce at 2.5 SD. All codable.
- **Fib pullback entries:** in a strong trend, buy the 38.2–50% pullback; treat 61.8 as a fake-out-prone level (wait for confirmation); 78.6 as a reversal zone with a tight invalidation just beyond it.

## Swing / multi-day content (flag for Nil)
- Daily/weekly examples, but all three tools are timeframe-neutral.

## Not captured
- Spoken commentary; the Fib homework items.
