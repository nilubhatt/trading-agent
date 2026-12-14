# breakout_retest: break, pull back to the level, go

**Status:** new, off everywhere. Must pass the full past-data test (knowledge-base/test-results/strategies-*.md) and then paper trade in the shadow lane before Nil can sign it on.

**Common to all course strategies:** intraday only, flat by 15:55 ET; long or short; the engine sizes each trade so a stop-out loses about $100 after spread and fees (UNG at half size); breakeven and trailing stop as in ../../trade-management/exits.md, so winners can run past $100; the stop is never closer than `min_stop_atr` ATRs; the 1% day stop, 10% drawdown halt and sit-out rule apply unchanged. Levels use only today's bars and the prior regular sessions, so the past-data test and live trading see the same inputs. Blueprint leverage, hedging and averaging down are not used (Nil's rule: flat by close, hard stops).

**Idea:** a real breakout comes back to test the broken level, holds it, and continues (break-out pull-back, BOPB).

**Source:** Blueprint lessons 20 (breakouts) and 24 (break and retest).

**Rules**
- Levels: prior day high/low and opening-range high/low (as false_break_fade).
- Breakout: a close beyond the level by `break_atr` (0.2 ATR) from inside.
- Within `max_wait_bars` (12) a bar comes back within `retest_atr` (0.3 ATR) of the level and closes in the breakout direction without closing back through; with `use_vwap_filter`, longs only above VWAP and shorts below.
- Initial stop: beyond the lower of the retest bar and the level by `stop_buffer_atr` (0.3 ATR) (mirror for shorts).
- Invalid: a close `fail_atr` (0.25 ATR) back through the level.
- At most 1 per ETF per day.

**Worth tuning:** retest_atr, max_wait_bars.
