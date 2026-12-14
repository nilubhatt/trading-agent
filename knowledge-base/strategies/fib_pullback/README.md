# fib_pullback: buy the 38-62% pullback in a strong day

**Status:** new, off everywhere. Must pass the full past-data test (knowledge-base/test-results/strategies-*.md) and then paper trade in the shadow lane before Nil can sign it on.

**Common to all course strategies:** intraday only, flat by 15:55 ET; long or short; the engine sizes each trade so a stop-out loses about $100 after spread and fees (UNG at half size); breakeven and trailing stop as in ../../trade-management/exits.md, so winners can run past $100; the stop is never closer than `min_stop_atr` ATRs; the 1% day stop, 10% drawdown halt and sit-out rule apply unchanged. Levels use only today's bars and the prior regular sessions, so the past-data test and live trading see the same inputs. Blueprint leverage, hedging and averaging down are not used (Nil's rule: flat by close, hard stops).

**Idea:** after a strong move, the first pullback into the 38.2-61.8% retracement often resumes the move.

**Source:** Blueprint lessons 19 (trend structure) and 30 (Fibonacci).

**Rules**
- Impulse: today's low to high (for longs; high to low for shorts) at least `impulse_atr` (4) ATRs, with the high made after the low.
- At least `min_bars_after_extreme` (2) bars after the high, the pullback's low reaches the zone between `zone_shallow` (38.2%) and `zone_deep` (61.8%).
- Entry: a bullish bar closing above the prior bar's high (mirror for shorts).
- Initial stop: beyond the 78.6% level by `stop_buffer_atr` (0.2 ATR).
- Invalid: a close beyond 78.6%.
- At most 1 per ETF per day.

**Worth tuning:** impulse_atr, zone edges.
