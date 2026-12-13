# Lesson 5 — Candlestick Patterns: Best Trade Setups (31:04)

Coverage: chart walkthrough (GBPUSD and EURUSD daily, 2022 down-trend), 9 frames. He marks each
good candle signal with a thumbs-up; the spoken grading is not captured.

## What the charts show
- Daily charts with the 20 (green), 50 (red), 100 (black) and 200 (purple) moving averages
  (lesson 3 names 20/50/200 as the levels).
- In a clear down-trend (price below falling MAs), the marked signals are reversal candles
  (rank-1 patterns from lesson 3: engulfing, dark cloud cover, shaven head) that form when a
  rally touches the 20 or 50 MA from below, or when price hits a horizontal level.
- Bottom marks also appear at lows (piercing/hammer-type candles) for counter-trend bounces.

## Setup: trend-pullback candle at the moving average
1. Trend filter: price and 20 MA below 50 MA (down-trend) or above (up-trend).
2. Wait for price to pull back into the 20 or 50 MA (or a horizontal S/R line).
3. Enter on a rank-1 reversal candle that closes back in the trend direction at that level.
4. Stop beyond the candle's extreme / the MA; target the next swing level.

## Codable for an intraday ETF agent
- Fully codable: MA-stack trend filter, "touch of 20/50 MA" condition, candle-pattern detector,
  stop at candle high/low. Works long or short on 5/15 min bars for SPY, QQQ, IWM, sector ETFs, GLD, UNG.

## Swing / multi-day
- Examples are daily-bar trades lasting days to weeks. Intraday use means the same logic on
  intraday bars, exiting by the close.
