# bollinger_third_pierce: fade the third push outside the band

**Status:** new, off everywhere. Must pass the full past-data test (knowledge-base/test-results/strategies-*.md) and then paper trade in the shadow lane before Nil can sign it on.

**Common to all course strategies:** intraday only, flat by 15:55 ET; long or short; the engine sizes each trade so a stop-out loses about $100 after spread and fees (UNG at half size); breakeven and trailing stop as in ../../trade-management/exits.md, so winners can run past $100; the stop is never closer than `min_stop_atr` ATRs; the 1% day stop, 10% drawdown halt and sit-out rule apply unchanged. Levels use only today's bars and the prior regular sessions, so the past-data test and live trading see the same inputs. Blueprint leverage, hedging and averaging down are not used (Nil's rule: flat by close, hard stops).

**Idea:** a third push outside the Bollinger band, each further than the last, that closes back inside is an exhausted move.

**Source:** Blueprint lessons 8 (Bollinger), 17, 19, 21 (triple spike).

**Rules**
- Bands: `bb_bars` (20) 5-minute closes of today, `bb_sd` (2.5) standard deviations, not counting the current bar.
- A pierce episode starts when a bar's high closes or trades above the upper band (low below the lower band); with `require_further`, each pierce must reach beyond the last. A close back at the middle band resets the count.
- On pierce number `pierces` (3), a bearish close back inside the band: short (mirror long at the lower band).
- Initial stop: beyond that pierce's extreme by `stop_buffer_atr` (0.2 ATR).
- At most 1 per ETF per day.

**Worth tuning:** bb_sd, pierces.
