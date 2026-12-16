# climax_range_fade (paper orders for learning; Nil's choice Dec 16 2026)

**Status:** off until Nil signs it on. Paper only. Expected to lose a little.

**Why it exists.** Research lead Q60f_5 looked like our first passer, then failed its independent
review: the research engine had booked fills past their own stop as wins. With that fixed it loses
1.5 to 5.8 basis points a trade (0.015-0.058%) on SPY, QQQ, IWM, GLD and UNG over 2016-2024
(knowledge-base/research/reviews/climax-range-review-2026-12-16.md). Nil chose to run it on Alpaca
paper anyway ("Paper orders"), to learn how a fast fade like this fills live.

**Source.** Al Brooks's climax pair (two big opposite bars form a range that is often tested and
faded); own research rule Q60f.

**Rule** (5-minute bars, today's session)
1. Average range = mean high-low of today's last 20 bars (the engine's warmed-up ATR before 20 bars).
2. Climax pair: two bars in a row, both with range >= 2x the average range at the bar two before the
   second one, bodies in opposite directions. Only the day's first pair counts.
3. Signal, in the 2nd to 24th bar after the pair, first bar that is:
   a good bear bar (body >= 40% of range, close in the lower third) whose high is >= pair high - 0.25
   average range: SELL; or a good bull bar (mirror) whose low is <= pair low + 0.25 average range: BUY.
   Bars starting after 14:55 are never used. At most one signal a day.
4. Entry: market, right after the signal bar closes. Stop: 1 cent past that end of the pair.
   Skip if the pair's middle is not ahead of the signal bar's close.
5. Exit: when a bar touches the pair's middle (closed at the next price), or the engine's stop,
   breakeven/trail moves, or flat by 15:55.

**Engine rules on top (unchanged):** $100 risk sizing with the fill buffer, the minimum stop
distance, the sit-out rule, the multi-day trend filter where its group has it on, at most one trade per
ETF at a time, and the hard risk gate (1% day stop, 10% drawdown halt). A stop on the wrong side of
the entry is refused (the case that fooled the research test).

**Where it runs (proposed):** instead of orb_placeholder on SPY, QQQ, IWM (equity_index) and UNG,
GLD (commodities); orb_placeholder stays on XLK, XLF, XLE (sectors). Its trades show under the
strategy name climax_range_fade in every report and review.

**Nothing to tune.** It has no settings the nightly review can change.

**What to expect.** Signals are rare: about one every three to four sessions per ETF, so roughly one
to two trades a day across the five ETFs. With $100 risk a trade, the backtest suggests a small loss
over time; any single day is mostly noise. Judge it after 50 trades: how often live fills differ from
the bar prices, and whether the loss is in line with the backtest.
