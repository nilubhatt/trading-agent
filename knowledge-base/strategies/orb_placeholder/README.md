# orb_placeholder: opening-range breakout (PLACEHOLDER)

**Status:** placeholder. It exists to prove the pipeline end to end. It is not the strategy
we intend to trade. Real strategies will come from the course and book notes in
`knowledge-base/courses/` and `knowledge-base/books/`.

**Idea:** the first minutes of the session set a range; a close beyond it often starts a move.

**Rules**
- Opening range: high and low of the first `range_minutes` (default 15).
- Long when a 5-minute bar closes above the range high by `breakout_buffer_atr` ATRs; short
  when it closes below the low by the same buffer. With `use_vwap_filter`, longs only above
  VWAP and shorts only below.
- Initial stop `stop_atr_mult` ATRs from the signal bar's close (default 1.5), sized so a
  hit loses about $100 after spread and fees.
- Exits: the stop; the breakeven and trailing stop (see ../../trade-management/exits.md); price closing back inside the
  range (setup no longer valid); 15:55 ET flatten.
- At most `max_trades_per_symbol` trades per ETF per day (default 1).

**Source:** generic textbook setup.
