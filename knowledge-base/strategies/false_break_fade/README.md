# false_break_fade: fade a failed break of a key level

**Status:** new, off everywhere. Must pass the full past-data test (knowledge-base/test-results/strategies-*.md) and then paper trade in the shadow lane before Nil can sign it on.

**Common to all course strategies:** intraday only, flat by 15:55 ET; long or short; the engine sizes each trade so a stop-out loses about $100 after spread and fees (UNG at half size); breakeven and trailing stop as in ../../trade-management/exits.md, so winners can run past $100; the stop is never closer than `min_stop_atr` ATRs; the 1% day stop, 10% drawdown halt and sit-out rule apply unchanged. Levels use only today's bars and the prior regular sessions, so the past-data test and live trading see the same inputs. Blueprint leverage, hedging and averaging down are not used (Nil's rule: flat by close, hard stops).

**Idea:** a poke beyond yesterday's high or low (or the opening range) that closes straight back inside traps breakout traders; price tends to run the other way.

**Source:** ArcisFX Swing Trading Blueprint lessons 7 (stop hunts), 21 (false breakouts), 25 (traps at key levels).

**Rules**
- Levels: prior day high/low (`use_prior_day`) and the opening range high/low of the first `or_bars` 5-minute bars (`use_opening_range`, default 6 = 30 minutes).
- From inside, a bar reaches beyond the level by at least `poke_atr` ATRs (0.1).
- Within `confirm_bars` bars (3) a bar closes back inside: short after a poke above, long after a poke below.
- Initial stop: beyond the poke's extreme by `stop_buffer_atr` (0.2 ATR).
- Invalid (exit early, `exit_on_reclaim`): a close back beyond the level by `reclaim_atr` (0.25 ATR).
- At most `max_trades_per_symbol` (1) per ETF per day.

**Worth tuning:** confirm_bars, poke_atr, which levels.
**Open questions:** the course trades this on daily/4-hour charts; on 5-minute bars it may be noise. The test will say.
