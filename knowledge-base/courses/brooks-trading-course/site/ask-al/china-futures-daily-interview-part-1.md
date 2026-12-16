# Ask Al: China Futures Daily Q&A Part 1
- URL: https://www.brookstradingcourse.com/ask-al/china-futures-daily-interview-part-1/
- Date: May 21, 2017 (27:06 audio with transcript; Q1–Q7)
- Citation id: "Brooks site, Ask Al: China Futures Daily Q&A Part 1"
- Read as text (transcript) on the public site, Dec 16 2026. Paraphrase below.

## Questions and Al's answers
**Q1. Why leave eye surgery for trading?** [beginners, indicators, scalping, swing, timeframes]
- About 10 years of losing while following books; the turn came when he dropped all indicators, traded
  5-minute bars and ignored news.
- Emini day session = 81 five-minute bars. He sees about 40 reasonable setups a day for 1-point scalps,
  about 20 for 2-point scalps, and two to five for 4-point trades. A swing = at least 4 points, at
  least 2 legs, at least 10 bars. 3–4 points a day, consistently, is a good living with size.

**Q2. How did you build your system?** [trends, channels, trading-ranges, breakouts, risk]
- A system needs entry, stop, target, and probability: the Trader's Equation (probability × reward >
  (1 − probability) × risk). "Risk-reward is meaningless unless you also think about probability."
- On about 90% of bars the probability of a profitable buy or sell is 40–60%. About 10% of bars are
  strong breakouts: trade only with them, accept a bigger stop, often take a relatively small profit.
- Tight bull channel: only buy (tight bear: only sell). Broad bull channel: sell new highs, buy
  pullbacks. Broad bear channel: buy new lows, sell rallies to about 50% of the prior down leg. Trading
  range: buy low, sell high, scalp.

**Q3. How is your book different?** [indicators, beginners] Read price directly; indicators derive from
price; no "noise" in algo-dominated markets; judge buying vs selling pressure.

**Q4. Trend move vs range move?** [trends, trading-ranges, breakouts, measured-moves]
- Every bar is a trend bar or a (one-bar) trading range. About 90% of the time the market is probing in
  a channel or range; about 10% of bars are fast breakouts. Breakout targets by measured moves: leg 1 =
  leg 2, breakout height, prior range height, gaps (broadly defined).

**Q5. Combining trend analysis with rules?** [trends, channels, swing, timeframes]
- Most traders should swing. At most two trends on a chart (one up, one down); other moves are swings.
  A very tight 5-minute channel is a 15-minute breakout, so trade it like a breakout. "if the channel
  might be tight, only trade in the direction of the trend." Test: would a bear who sold a prior high
  from 3 or 4 bars earlier have lost? If yes, the channel is tight; only buy.

**Q6. Tight stops, early entries, second entries?** [stops, reversals, trading-ranges, scaling]
- Tight stop: better risk/reward, lower probability; wide stop: the reverse; both can work. In ranges the
  market often breaks support/resistance before reversing. After a strong leg reverses, wait for a
  second entry (e.g. micro double top/bottom). When unsure where a broad channel or range turns: small
  first entry, wide stop (often beyond a measured-move projection), scale in. Not for beginners.

**Q7. Money management; adding to positions?** [risk, scaling, reversals]
- No more than 2% of the account on any trade, scale-ins included; if it cannot fit, skip or go smaller.
- Bigger size only when highly confident: usually a second or third entry after earlier strong signals
  failed, e.g. the market reversing down two or three times at very important (combined) resistance with
  strong selling pressure, a strong sell signal bar and a magnet below. Then no scale-in; stop just
  above the signal bar.

## Ours (interpretation for 5-minute ETF code)
- Q2's channel/phase rules are exactly F55 (direction by phase); Q2's 10%-of-bars figure is a measurable
  claim: share of bars in P1 should be ~10%.
- Q5 gives an alternative, testable definition of a tight channel (would a fade of a recent swing high
  have lost?), different from our P2 thresholds.
- Q1's swing definition (≥ 2 legs, ≥ 10 bars) supports X60 and the 2-hour holds of X65.
- Q7 says sizing should scale with confluence/second entries; our fixed $100 risk ignores this.

## Candidate rules
- Direction by phase (tight: with-trend only; broad: fade extremes; range: scalp): same as F55.
- Second entry after a failed first: same as B90 / B14.
- **QA6 (untested). "Would the fade have lost?" tight-channel test.** At each bar in a bull leg: for each
  k = 1 swing high of the last 3–4 bars (B), simulate a short 1 tick below it with stop above it; if
  every such short would have been stopped (price went above its high) within 3 bars (O), mark the
  channel tight → allow buys only (F55 P2 gate). Compare with the P2 definition. Basis Q5.
- **QA7 (untested; sizing variant).** Risk $100 only on second/third entries at the same level (B9 score
  ≥ 2, or the second+ reversal within 0.5 × R20 (O) of the same high/low); risk $50 on first entries.
  Same stop (signal bar). Basis Q7. Overlaps B9, B90.
