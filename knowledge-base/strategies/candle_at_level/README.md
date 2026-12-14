# candle_at_level: reversal candle at a key level with confluence

**Status:** new, off everywhere. Must pass the full past-data test (knowledge-base/test-results/strategies-*.md) and then paper trade in the shadow lane before Nil can sign it on.

**Common to all course strategies:** intraday only, flat by 15:55 ET; long or short; the engine sizes each trade so a stop-out loses about $100 after spread and fees (UNG at half size); breakeven and trailing stop as in ../../trade-management/exits.md, so winners can run past $100; the stop is never closer than `min_stop_atr` ATRs; the 1% day stop, 10% drawdown halt and sit-out rule apply unchanged. Levels use only today's bars and the prior regular sessions, so the past-data test and live trading see the same inputs. Blueprint leverage, hedging and averaging down are not used (Nil's rule: flat by close, hard stops).

**Idea:** a reversal candle where price meets a level after a real move, backed by volume or a second level, marks a turn.

**Source:** Blueprint lessons 17 (confluence), 24, 25; Nison, Japanese Candlestick Charting Techniques, ch. 4 (hammer, shooting star, engulfing), 9-10 (candles with support/resistance and volume).

**Rules**
- Levels: prior day high, low, close; opening-range high/low; VWAP (`use_vwap_level`).
- Move in: over the last `approach_bars` (6) bars price fell (or rose) at least `approach_atr` (1.5) ATRs into the level, and the candle's wick reaches within `touch_atr` (0.25 ATR) of it.
- Candle: bullish hammer, bullish engulfing or piercing line for longs at support; shooting star, bearish engulfing or dark cloud for shorts at resistance (shadow at least `wick_mult` bodies for hammers/stars).
- Confluence (`require_confluence`): volume at least `volume_mult` (1.3x) the last 12 bars' average, or a second level within `cluster_atr` (0.3 ATR).
- Initial stop: beyond the candle's wick by `stop_buffer_atr` (0.15 ATR).
- At most 2 per ETF per day.

**Worth tuning:** approach_atr, volume_mult.
