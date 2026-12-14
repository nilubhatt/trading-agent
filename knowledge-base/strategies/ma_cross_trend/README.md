# ma_cross_trend: 5/13 EMA cross with the daily trend

**Status:** new, off everywhere. Must pass the full past-data test (knowledge-base/test-results/strategies-*.md) and then paper trade in the shadow lane before Nil can sign it on.

**Common to all course strategies:** intraday only, flat by 15:55 ET; long or short; the engine sizes each trade so a stop-out loses about $100 after spread and fees (UNG at half size); breakeven and trailing stop as in ../../trade-management/exits.md, so winners can run past $100; the stop is never closer than `min_stop_atr` ATRs; the 1% day stop, 10% drawdown halt and sit-out rule apply unchanged. Levels use only today's bars and the prior regular sessions, so the past-data test and live trading see the same inputs. Blueprint leverage, hedging and averaging down are not used (Nil's rule: flat by close, hard stops).

**Idea:** take intraday crosses only in the direction of the daily trend and the session (VWAP).

**Source:** Blueprint lessons 13 (moving averages), 19, 24.

**Rules**
- Daily trend: the last prior close above (below) the average of the last `trend_days` (5) prior closes is up (down).
- Intraday: `fast` (5) EMA crosses above `slow` (13) EMA on today's 5-minute closes, the bar closes bullish and above VWAP, and the daily trend is up: long (mirror short).
- Initial stop: beyond the extreme of the last `swing_bars` (6) bars by `stop_buffer_atr` (0.1 ATR).
- Invalid (`exit_on_cross_back`): the fast EMA crosses back.
- At most 2 per ETF per day.

**Worth tuning:** trend_days, fast/slow.
