# Scalping series: #01 Rules for scalping

- URL: https://www.brookstradingcourse.com/trading-strategies/rules-for-scalping/
- Date: February 21, 2021. Author: Al Brooks (posted by BTC Admin). Category: Trading Strategies.
- Citation id: **Brooks site, article: Scalping series: #01 Rules for scalping**
- Read: as text on the public site, Dec 16 2026, with the WebFetch tool (a digest of the full video
  transcript on the page; numbers kept as given). The 28:05 video was not seen.
- Status: read.

## Brooks (our paraphrase)
- Examples use a 2-minute chart with a 10-bar EMA (instead of his usual 20-bar EMA) when scalping.
- A scalp is a quick profit, often entered and exited within one bar.
- **Minimum scalp**: never less than **1 point** in the Emini, **10 pips** in Forex, **10 cents** in stocks.
  Scalping for 1 tick loses money.
- A scalp's reward is about **half** an average bar and its risk about **one** average bar. With risk
  twice the reward you must win **67%** just to break even before commissions and mistakes; he says you
  really need **70%+**, and a great scalper can win **90%**.
- He claims institutions do about **95%** of Emini volume and HFT firms about **75%**, often scalping 1–3
  ticks with sizes and infrastructure retail traders cannot copy.
- Stop entries follow the trend: below the moving average, sell 1 tick below a bear bar closing on its
  low; scale into shorts while price stays below that bar or an ii. Mirror above the average.
- **Most traders should swing trade.** Trader's equation: win rate × average win must beat loss rate ×
  average loss. Scalpers need > 70% (good ones 80–90%); swing traders can profit at **30–40%** because
  rewards are much larger than risks.
- Closed charts look easier than live trading: signal bars change in their last seconds (his
  jackrabbit analogy: a statue vs a running animal).
- Stop-order traders bet a breakout continues; limit-order traders bet it fails, buying or selling at
  the extreme of a reversal bar, often with wide stops and scaling in (e.g. buy at a bar's low and add
  1–4 points lower).
- **Beginners should use stop orders and not scale in**; limit orders with scale-ins and wide stops lose
  too much for most people.
- Every trade has risk, reward and probability; you usually get good risk/reward with poor probability
  or the reverse. Scalpers raise probability by scaling in and wide (or no) stops, which raises risk;
  professionals trade very small to survive that.
- One big panicked loss (about 13–14 points after three big bear bars) wipes out six or seven 2-point
  scalps.
- 1-minute and even 2-minute charts leave too little time to decide; small 2–4 point stops still add
  up ("a thousand papercuts").
- Scalping and swing patterns are the same, so scalping practice builds pattern recognition and helps
  exit swings that don't go far. Treat scalping as a small-size hobby; a swing career is the main focus.
  Two hours of his scalps made about 18 points (about $900 per contract).

## Ours
- This page is the basis for measurement #7 (scalp viability) and for rules.md conflict 2 (target
  size): with reward 0.5 × bar and risk 1 × bar, break-even is 67% before costs, so ETF scalps start in a
  deep hole. His 10-cent stock minimum is already in rules.md (PTS).
- "Beginners: stop orders, no scaling in" supports our default stop entries and the pre-budgeted-only
  scale-in rule (conflicts 7 and 11).
- He uses a 10-bar EMA only for scalping; rules.md keeps the 20-bar EMA.

## Candidate rules (untested)
**A9. With-trend stop-entry scalp at Brooks's geometry.** Untested; expected to fail costs, kept only as
a direct test of his arithmetic.
- Basis (Brooks): below the moving average, sell 1 tick below a bear bar closing on its low; scalp ≈ half
  a bar, risk ≈ one bar, needs ≥ 67–70% wins.
- Rule (bear side): close below the EMA; a good bear signal bar closing below the EMA → sell stop 1 tick
  below its low. Stop: entry + 1.0 × R20 (O, "risk about one average bar"). Target: entry − 0.5 × R20,
  never less than $0.10 (B). One open trade per ETF.
- Mirror above the EMA. Gated by measurement #7 (run only where p* ≤ 70%). Report the win rate against
  his 67% break-even. Overlap: the entry is the stop-entry form of B41 / B8; the exit is X32a-like.
