# Lesson 2 — Advanced Technical Analysis (26:03)

Coverage: chart walkthrough on TradingView (GBPUSD), 9 frames sampled. Charts seen; spoken
reasoning not captured. Lesson 30 has the same title and length (likely a repeat).

## What the charts show (his method, as drawn)
- Top-down analysis: weekly first, then daily, then 4-hour on the same instrument.
- Four moving averages on every chart: a fast green, a red, a black and a slow purple line
  (lengths not visible here; lesson 31 "My 4 Best Moving Averages" should name them).
  Trend read from price above/below the MAs and their order/slope.
- Fibonacci retracement of the big swing (0.382, 0.5, 0.618, 0.786 drawn) to find pullback zones.
- Trend channels: rising trendlines from swing lows, a parallel line across highs; a target
  circle where a pullback would meet the trendline and a Fib level (confluence zone).
- Market structure: zig-zag of swing highs/lows with "MSB" (market structure break) labels where
  price breaks a prior swing high/low; the broken level becomes a shaded "buy zone" to buy the
  retest.
- Lower panes on the 4-hour chart: RSI with its own moving average, and Stochastic RSI;
  used for overbought/oversold and turning points near the zones.

## Setups (inferred from drawings)
- Break-and-retest: after an MSB up, buy the first pullback into the broken level (demand zone),
  ideally where it lines up with a Fib level, trendline or MA; stop below the zone.
- Pullback-to-confluence in trend: in an up-trend (price above stacked MAs), wait for a pullback
  to the 0.5–0.618 area plus trendline, with Stoch RSI oversold, then enter long.

## Codable for an intraday ETF agent
- MSB detection on swing points, retest-of-broken-level entries, Fib pullback zones, MA stack
  trend filter, RSI / Stoch RSI as timing: all codable on 5–15 min bars.
- Top-down idea maps to: higher timeframe (daily/60-min) sets direction, 5–15 min times entries.

## Swing / multi-day (conflicts with flat-by-close)
- The examples are daily and 4-hour swings held days to weeks. Using them intraday means
  re-scaling to intraday bars; holding the 4-hour setups overnight would break flat-by-close.
