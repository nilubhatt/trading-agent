# Importance of institutional trading

- URL: https://www.brookstradingcourse.com/how-to-trade-manual/institutional-trading/
- Published: April 24, 2020 (metadata: last modified May 17, 2022). Author: Al Brooks.
- Citation id: **Brooks site, How To Trade Manual: Importance of institutional trading**
- Read as text on the public site (free chapter), Dec 16 2026.
- Status: read

## Brooks
- In every major market, no trade prints unless an institution takes each side. Both sides are
  assumed competent, so at almost any instant there is some way to make money buying or selling.
- Individuals are too small to move price; a retail order that seems to move the market almost never
  did. In stocks, institutions also trade blocks in dark pools and step onto the exchange when the
  exchange price drifts from theirs. Low visible volume on time and sales does not mean low real volume.
- He estimates 75% or more of trading is by computers. Every tick has a reason, and a reasonable trade
  exists on every bar. Many one-lot / 100-share prints are algorithms (HFT, scaling, hedging).
- Scaling example: buying 1 Emini each time price falls 1 tick, or every 3 seconds, builds about 300
  contracts in 15 minutes. Firms run a casino-like style of many small-edge trades.
- **Trader's Equation:** you can have good probability or good risk/reward, never both; otherwise no
  one would take the other side. High-probability methods (e.g. scaling into a short as price rises)
  pay small profits relative to risk and can carry large risk.
- At every moment both a long and a short can be structured with a positive Trader's Equation, even in
  strong trends. You can lose most trades and still profit if the winners are big enough.
- **Balance figures:** risking N ticks to make the same N ticks (reward not too big for the
  timeframe), assume a **40-60% chance of winning about 95% of the time**. The other **5%** are strong
  breakouts, where one side's probability is **above 60%**; such breakouts occur on **about 5% of
  bars**, and during them the chance the trend continues far is **often about 70%**.

## Ours (interpretation, not Brooks)
- The 40-60% claim is the null hypothesis our research already tests: measurement #15 (P(+X before
  -X)) should land near 50% on most bars; any setup must beat that after costs.
- The claim that about 5% of bars are strong breakouts is checkable: the share of 5-minute bars that start or sit in an
  SBO / P1 series (rules.md definitions). If our SBO definition flags far more or fewer than ~5% of
  bars, its thresholds disagree with Brooks's sense of "strong".
- His point that a trade exists in either direction at any instant is the reason to keep every setup mirrored (rules.md
  convention) and to report long and short results separately.
- Note: other pages say strong breakouts are about 10% of the time (landing page, fundamentals page)
  vs 5% here; rules.md conflict 10 already records 5% vs 5-10%.

## Candidate rules (all untested)
- No new rule. Measurements: same as **#15** (probability baseline) and **#11** (breakout follow-through).
- Suggested addition to #11 (a measurement, not a trial): report the share of bars inside an SBO/P1
  series per ETF, against Brooks's ~5%, and P(continuation to 2 x R20 before the series' start is
  broken), against his ~70%.
- The strong-breakout trade itself: **same as B41** (buy the close of a breakout with follow-through).
