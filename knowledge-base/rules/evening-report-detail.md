# Standing rule: the evening report shows why, with the numbers

Set by Nil on Dec 14 2026, in his words:

- "Make sure the report is detailed as to what data points drove what decisions."
- "And what was the outcome of the review for both positive and negative trades."

## What every evening report must show

1. **Each trade, entry:** the strategy and the exact signal (trigger values and levels), the setup
   quality, the bar it fired on (open, high, low, close, volume), ATR and VWAP, the measured
   movement against the sit-out threshold, the morning bias and its inputs (direction, pre-market
   gap, expected volatility, any high-conviction reasons), the multi-day trend and the regime, and
   where the account stood against the daily stop.
2. **Each trade, size and risk:** shares, stop and its distance in ATR, dollars at risk against the
   budget, position size, the spread cost, and the fill against the expected price.
3. **Each trade, while open:** every stop move, with the rule that moved it (breakeven, gain locked,
   trailing) and the price and best price at that moment.
4. **Each trade, exit:** why it closed, the exit price, the best price reached and the best open gain,
   where the stop started and ended, and the result in R (net result divided by the risk taken).
5. **The review's verdict on every trade, winners and losers alike:** what drove it, what worked,
   what went wrong, and the lesson. A good decision can lose and a bad one can win, so the review
   judges the decision, not only the result.
6. **Every ETF's movement against the sit-out threshold**, traded or not. Sitting out is a valid
   result.
7. **Signals not taken:** each one blocked by a filter, the sizing check or the risk gate, with the
   reason and the data at the time.
8. **The overnight shadow:** which ETFs were high conviction and why (the news or driver behind it).
9. **Tonight's review:** each proposed change with its hypothesis and result, and the lessons kept.

## Where the data comes from

The report only uses what was recorded at the time: `data/trades/<day>.json` (each trade's
`decision`), `data/decisions/<day>.json`, `data/movement/<day>.json`, `data/premarket/<day>.json`
and `review/outcomes/<day>.json`. Per-trade reviews are also kept in
`knowledge-base/trade-reviews/<day>.md`. Code: `src/trading_agent/report/decisions.py`.

A change that drops any of these from the report needs Nil's say-so.
