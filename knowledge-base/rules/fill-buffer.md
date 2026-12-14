# Fill buffer: risk stays within the budget at the fill

**Nil's decision, Dec 14, 2026:** "Add the buffer".

## Why
The past-data test (knowledge-base/test-results/history-2026-12-14.md) found that about 4% of
trades risked $106-117 against the $100 budget. The size was set from the signal bar's close,
but the order filled at the next price, which was sometimes further from the stop.

## The rule
- Sizing assumes the entry fills worse than expected by max(0.15 x 5-minute ATR, $0.02) a share.
- So a fill that much worse still loses at most the budget if the stop is hit.
- The constants live in `src/trading_agent/sizing.py` (ENTRY_SLIP_ATR, ENTRY_SLIP_MIN_USD).
  They are code, not settings: the nightly review cannot change them.
- Every trade's sizing details record the buffer and the risk if the fill came in that much worse.
- The past-data check now flags any trade whose risk at the fill is over the budget (+$0.50
  for rounding), not only those over 5%.

## Cost
Trades get smaller. On test data the planned risk fell from about $93 to about $85 a trade.

## Check
The overnight past-data run (2016 to now) re-checks every trade's risk at the fill. If some
still exceed $100, raise ENTRY_SLIP_ATR, one step at a time, and record it here.
