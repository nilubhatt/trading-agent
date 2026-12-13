# Chapter 12: Candlesticks with Retracement Levels

Source: Nison (1991), pp. 209-214 (extracted text lines 5344-5504). Chapter epigraph: "All things come to those who wait." Part Two ("The Rule of Multiple Technical Techniques"). Exhibits 12.1-12.6 are charts. Their text came through only as fragments (axis numbers, a few labels), so these notes rely on Nison's written descriptions of the charts. The exact bar shapes could not be checked.

- Markets rarely move in a straight line. After a leg they usually give back part of it before the trend resumes. The levels most traders watch are **38%, 50% and 62%** of the prior leg. 38.2% and 61.8% come from Fibonacci ratios, and 50% is the one most widely watched because Gann, Elliott and Dow followers all use it (p. 209).
- Method: compute the retracement level of the last swing, then **wait for a candle reversal signal at or near that level** before acting. The level says *where* to look, and the candle says *whether* the turn is happening (pp. 209-210).
- "Near" is loose in his examples. Gold topped within $5 of a $464 level (~1%). Crude topped within 10 ticks of a 50% bounce. Gold came within $0.50 of completing an engulfing pattern at a level (pp. 210-211).
- **Use the larger swing when the smaller one is invalidated.** Once gold broke a two-year resistance line and built a double bottom, he expected the 50% retracement of the small swing to give way. The 50% retracement of the *whole* decline became the relevant resistance, where a harami and hanging man then formed (pp. 210-211).
- A candle signal on **two timeframes at the same retracement level** is "rare" and significant. A daily hammer at crude's 50% level coincided with a hammer on the first hour of that same day (p. 214).
- Retracement levels coinciding with old support/resistance (change of polarity) add weight (soybeans, p. 214).

### 50% retracement as resistance + bearish candle (bearish, combination)
- **Rules (Nison):** In a downtrend, measure the last decline from swing high A to swing low B. Resistance is B + 0.5 × (A − B). When a rally reaches that area, look for a bearish candle indicator to confirm the resistance. His examples (gold, weekly, pp. 209-211):
  - A bearish engulfing pattern formed with its high $5 above the $464 level.
  - A near-miss bearish engulfing ($0.50 short of qualifying) formed at a $430 level.
  - A harami plus hanging man formed near the 50% of the larger move, followed weeks later by another hanging man at the same high.
  - Crude, daily (Exh. 12.4, p. 211): a dark-cloud cover topped a minor rally with its high within 10 ticks of a 50% bounce of the prior down-leg.
- **What it signals:** The bounce is over and the prior downtrend should resume.
- **Confirmation he asks for:** The candle signal itself is the confirmation of the level. For the hanging man, the general Ch. 4 rule still applies: it needs a weaker following session.
- **Entry, stop and exit guidance he gives:** None given in this chapter. The examples only describe that "the market began its next leg lower".
- **Codable for our intraday ETF bot:** Yes.
  - Swings: detect them with a zigzag on 5-minute closes, swing threshold `swing_k = 1.5 × ATR(14)` on 5-min bars (or `0.3%` of price for SPY/QQQ, `0.5%` for UNG/XLE).
  - Level: for a down swing A→B, `L50 = B + 0.5 × (A − B)`.
  - Zone: `[L50 − tol, L50 + tol]` with `tol = 0.25 × ATR(14)`.
  - Trigger: a bar's high enters the zone and one of these closes within `n_wait = 3` bars: bearish engulfing (body-based, see glossary), dark-cloud cover, shooting star, or harami after a long white bar. Use a hanging man only with a next-bar lower close.
  - Entry: short at the close of the signal bar, or at the next bar's open.
  - Stop: `max(signal pattern high, zone top) + 0.1 × ATR`. Shares = `floor(100 / (stop − entry))`.
  - Exit: first target the swing low B (a retest), then trail by the highest high of the last 3 bars, or `1.0 × ATR`. Flat at 15:55 ET.
  - Adaptation: 5-minute bars rarely gap, so require the engulfing bar's *body* to cover the prior body rather than requiring an open above the prior close/high.
- **Discretionary parts:** Choosing which swing to measure (minor vs larger), how near is "near", and accepting near-miss patterns.

### 50% retracement as support + bullish candle (bullish, combination)
- **Rules (Nison):** After a rally from low A to high B, support is A + 0.5 × (B − A), and you look for a bullish candle signal there. Examples:
  - Crude oil, daily: a piercing pattern formed slightly below the 50% level of the A-B rally, followed by a minor rally (p. 211).
  - Crude, Oct 1990: on the sell-off from a $21.70 rally, a daily hammer formed with its low at $28.30, below the $29.05 level, and the market then rallied more than $5 (p. 214).
- **What it signals:** The pullback has ended. The rally should resume.
- **Confirmation he asks for:** The bullish candle at the level.
- **Entry, stop and exit guidance he gives:** None given. He notes the hourly rally later ran out of force at a **hanging man** (an exit cue).
- **Codable for our intraday ETF bot:** Yes. Mirror the bearish version:
  - Level: `L50 = A + 0.5 × (B − A)` for an up swing A→B.
  - Trigger: hammer (lower shadow ≥ 2 × body, upper shadow ≤ 0.25 × range), bullish engulfing, piercing (close above the midpoint of the prior black body) or bullish harami, inside the zone ± `0.25 × ATR`.
  - Allow the low to pierce the level, as both of his examples did (low below the level, close back above it).
  - Stop: `min(pattern low, zone bottom) − 0.1 × ATR`.
  - Exit: target the prior swing high B. Take an early exit on a bearish candle (hanging man with lower next close, bearish engulfing), or trail.
- **Discretionary parts:** Same as above. He also judges context (whether the market is still in an overall uptrend).

### 62% (and 38%) Fibonacci retracement + change of polarity + harami (bullish, combination)
- **Rules (Nison):** In soybeans, a 61.8% retracement of rally A-B fell at $5.97. That was also old resistance from Jan-Feb at $5.95, which had now become support. On the pullback, two sessions formed a **harami** right at that level, and a later retest in mid-April also held (p. 214).
- **What it signals:** A strong support cluster (Fibonacci level plus polarity) and a candle saying the minor downmove is over.
- **Confirmation he asks for:** The harami, plus the successful retest.
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Yes.
  - Levels: compute L38, L50 and L62 for the last swing.
  - Confluence flag: a level is within `tol_conf = 0.2 × ATR` of a prior-session pivot (yesterday's high/low/close, the opening-range high/low, or an earlier intraday swing extreme that has been broken and flipped).
  - Trigger: harami (prior body ≥ `1.2 × ATR(14)` or ≥ `1.5 ×` the 20-bar average body, current body inside it and ≤ `0.5 ×` the prior body) at a confluence level.
  - Entry: on the close of the next bar if it holds above the harami low.
  - Stop: below `min(harami low, L62) − 0.1 × ATR`.
- **Discretionary parts:** Which old levels count, and whether the 38% or 62% should be favoured in a given trend strength. He does not say when each applies.

### Choosing the swing: escalate to the larger move's retracement (either, rule)
- **Rules (Nison):** If price has already decisively broken a major resistance or built a base (e.g. broke a two-year trendline and made a double bottom), don't expect the small swing's 50% to hold. Instead use the 50% of the entire larger move (pp. 210-211).
- **What it signals:** Which level is likely to act as the real barrier.
- **Confirmation he asks for:** A bearish candle at the larger-move level (a harami and hanging man there).
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Partly.
  - Keep two swing degrees: minor (`swing_k = 1.5 × ATR`) and major (`swing_k = 4 × ATR`, or the session high/low).
  - If price closes beyond the minor L50 by more than `0.5 × ATR`, and has broken the prior session high/low or a trendline, deactivate the minor levels and watch the major-swing L50 instead.
- **Discretionary parts:** Judging "major" resistance or a base. He leans on long-term trendlines and double bottoms visible only on the weekly chart.

### Same signal on two timeframes at a retracement (either, combination)
- **Rules (Nison):** At crude's 50% retracement, the daily candle was a hammer *and* the first hourly bar of that day was also a hammer. He calls this rare and significant. The hourly rally later ended at an hourly hanging man (p. 214).
- **What it signals:** A high-conviction reversal at the level.
- **Confirmation he asks for:** None beyond the two hammers.
- **Entry, stop and exit guidance he gives:** None given. The hourly hanging man is described as where the rally lost force.
- **Codable for our intraday ETF bot:** Yes, scaled down.
  - Timeframes: 5-minute bars, plus 30-minute bars built from the same 1-minute data.
  - Signal: at the retracement zone, a 5-min hammer whose bar also completes a 30-min bar that is a hammer (or the 30-min bar so far has a lower shadow ≥ 2 × body).
  - Alternative: use the first 30-min bar of the session as the "first hour" analogue, plus a 5-min hammer within it.
  - Stop below the 30-min low. Exit on a 5-min hanging man confirmed by a lower close, or trail.
- **Discretionary parts:** He treats it as an observation, not a rule. There is no sample size.

## Ideas for strategies
1. **Retracement-zone reversal (core test).** Intraday zigzag swings on 5-min bars. At the 38.2/50/61.8 zone (± 0.25 ATR), enter on a body-based engulfing, piercing/dark-cloud, hammer/shooting star or harami in the counter-pullback direction. Stop beyond the pattern extreme. Target a retest of the swing extreme, then trail 1 ATR. Compare each level separately, and compare against the same patterns taken anywhere (no level filter) to measure what the level adds.
2. **Confluence score.** Add +1 for each of: the Fibonacci level coincides with a prior-day high/low/close or opening-range level; the candle signal appears on both 5-min and 30-min bars; the pattern bar's volume is ≥ 1.5× its time-of-day average. Test whether expectancy rises with the score.
3. **Swing escalation.** When the minor-swing 50% is decisively broken, switch to the major-swing (session-level) 50% and only trade signals there. Compare against always using the minor swing.
4. **Near-miss tolerance study.** Nison accepts patterns within a hair of qualifying at a level. Run strict vs relaxed pattern definitions, applied only at retracement levels, to see whether the level lets looser patterns work.
