# Trading ranges – areas of confusion

- URL: https://www.brookstradingcourse.com/how-to-trade-manual/trading-ranges/
- Published: October 25, 2020. Author: Al Brooks.
- Citation id: **Brooks site, How To Trade Manual: Trading ranges – areas of confusion**
- Read as text on the public site (free chapter), Dec 16 2026. Four chart images (EURUSD daily range,
  "vacuum effect", ES tight range, ES tight range then trend resumption) were not seen; the text gives
  no bar numbers for them.
- Status: read

## Brooks
- A trading range is an "area of confusion": the market probes up and down to find a fair price both
  sides accept. Most rallies and sell-offs inside it fail. Eventually a breakout succeeds and a new
  range forms.
- Cycle: a trend starts with a breakout; pullbacks turn it into a channel; more two-sided trading
  turns that into a range; each range holds the seed of the next trend. Reading buying/selling pressure
  helps anticipate which breakout will work.
- **Once a pullback grows beyond 20 bars, it loses most or all of the prior trend's influence; the
  chance of reversal then equals the chance of resumption.**
- **In a range, trade only BLSHS: buy low, sell high, scalp.** Buying low = taking profit on a short or
  going long; selling high = taking profit on a long or going short.
- **Avoid the middle third** of the range.
- Strong legs inside a range tempt traders to buy high or sell low; they act like a vacuum that pulls
  price to the edge and then lacks follow-through. **80% of breakout attempts up and down fail.**
- **Broad ranges:** enter with stops (sell at the top, buy at the bottom); or fade with limit orders
  (sell limit above prior highs, buy limit below prior lows); or sell strong bull closes at the top /
  buy strong bear closes near the bottom, since those breakout attempts fail 80% of the time.
- **Tight ranges:** most traders should not trade them. Experienced traders may scalp with limits:
  buy below bars in the bottom third and scale in lower; sell above bars in the top third and scale in
  higher. If the range is too tight, e.g. only about **twice the height of a scalp**, wait for the
  breakout.
- Very tight ranges (many 1-tick bars) can still break out hard; his ES example broke out at 1 p.m. on
  77,000 contracts. A tight range is a breakout-mode setup: a breakout and swing are likely either way.
  In the example it was a trend resumption down (the prior bear trend resumed), though a reversal up
  was also possible.
- The page gives **no stop placement or numeric targets** for range trades.

## Ours (interpretation, not Brooks)
- "Range" = rules.md phase **P4** (≥ 20 bars since the last trend extreme without a new one). Its
  bounds (O): highest high and lowest low since the P4 count started, including that extreme; thirds
  of that height Hr. "Broad" (O) = Hr ≥ 3 x R20; narrower or TTR-on = "tight".
- Brooks's 20-bar statement is the basis already used for P4 and for measurement #16.
- Stops and targets in HM4-HM7 are ours (O); Brooks names only entries and the 80% figure. Gate HM4-HM6 on
  measurement **#10** (range breakout attempts fail ~80%) per ETF.
- "Scalp" is not sized here. Since our 1R targets may not clear ETF costs (#7), HM4-HM6 use the range
  middle as the target, which is usually larger than 1R in a broad range.

## Candidate rules (all untested)
- **Middle-third filter: same as F80** (in P4, no buys above the lower third, no sells below the upper
  third).
- **Pullback > 20 bars = P4: same as the P4 phase definition / F55b**; no new rule.
- **HM4. Sell the strong bull close at the range top (untested).** P4, broad range. A good bull trend
  bar with range ≥ 1.0 x R20 (O) closes in the top third of the range or no more than 0.5 x R20 (O)
  above its high → sell at that close. Stop: 1 tick above max(bar high, range high) + 0.25 x R20 (O).
  Target: range midpoint (O); variants 1R, 2R. Max 2 a day per ETF (O). Mirror: buy a strong bear
  close at the bottom. Overlaps B60, B42; vulnerable to X30 (surprise bar against). Gated by #10.
- **HM5. Limit fade above the prior swing high (untested).** P4, broad range, price in the top third:
  sell limit 1 tick above the most recent confirmed k = 2 swing high inside the range, live 6 bars (O).
  Stop: range high + 0.5 x R20 (O). Target: range midpoint (O); variant 1R. HM5b (B: scale in higher, tight-range advice):
  a second unit 0.5 x R20 (O) higher, both sharing the stop, total ≤ $100 from it (pre-budgeted). Mirror
  below the prior swing low. Overlaps B40 (opening TR form, same mechanics), F80. Gated by #10 and #7.
- **HM6. Stop-entry reversal at the range edge (untested).** P4, broad range: a good bear signal bar
  whose high is in the top third → sell stop 1 tick below it; stop 1 tick above it (B defaults).
  Target: range midpoint (O); skip if < 1R away; variant 2R. Mirror at the bottom. Nearest existing:
  B13 (opening, 18-bar edges) and the P4 leg of F55b; HM6 is the all-day form.
- **HM7. Tight-range breakout, either side (untested).** A TTR (rules.md) on for ≥ 12 bars (O), before
  15:00: OCO buy/sell stops 1 tick beyond the TTR high/low; stop 1 tick beyond the other side; target
  2R (B swing); variant TTR height x 2 (O). One per TTR. HM7b (his example): only the side of the
  20-bar EMA slope before the TTR began (trend resumption). Consistent with F81 (no entries inside a
  TTR). Overlaps B11 (opening breakout mode), B7.
