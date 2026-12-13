# Chapter 8: The Magic Doji

Source: Nison, *Japanese Candlestick Charting Techniques* (1991), pp. 149-164 (extracted text lines ~3887-4313). Chapter motto, roughly: a doji warns of "sudden danger".

- A doji is a session whose open and close are equal or nearly equal; Nison treats it as a distinct trend-change warning, strong enough to get its own chapter (p. 149).
- Doji are far more reliable at **tops** than at bottoms. In an uptrend, indecision is enough to end the move; in a downtrend the market can keep falling "of its own weight", so bottom doji need extra confirmation (pp. 150-152).
- A doji only matters where doji are **rare** on that chart. Nison warns that charts under 30 minutes produce too many doji or near-doji to be meaningful, except in very active markets such as bond and S&P futures (p. 150). This bears directly on our 5-minute bars.
- The most potent doji are the one after a long white candle in a mature rally, the long-legged doji / rickshaw man, and the gravestone doji. All three are mainly top signals (pp. 150-161).
- The high/low area of a doji at a turning point can later act as support or resistance, intraday too (Exhibit 8.18 is a 60-minute chart) (pp. 161-162).
- Confirmation by the next candle(s) raises the odds. How long to wait is a risk/reward trade-off: waiting means less risk but a smaller remaining move (p. 152).

Missing figures: almost all exhibit charts (8.4-8.21) came through only as axis fragments or captions. The notes below depend on Nison's prose descriptions. Exhibit 8.17 (doji week as support, doji star as resistance) has no chart at all in the extraction. In the extraction the running header on p. 151 reads "Continuation Patterns"; this is an artifact.

---

### Doji (general definition) (either, reversal, 1 candle)
- **Rules (Nison):** open and close are the same. A few ticks of difference still counts (his examples: a quarter cent in grains, a few 32nds in bonds) (pp. 149-150). For a near-doji he has no rigid rule. Judge it against recent bars: if many recent bodies are small, a near-doji means little. If the market is at an important junction, in the mature part of a move, or other technical signals are flashing, treat a near-doji as a doji. His reasoning is that heeding a false warning is cheaper than ignoring a real one (p. 150).
- **What it signals:** indecision; a possible trend change. It is part of the doji star (Ch. 5) and harami cross (Ch. 6).
- **Confirmation he asks for:** the chance of a reversal rises if the following candles confirm it (p. 150). Needed more for bottoms than tops.
- **Entry, stop and exit guidance he gives:** none given in general terms.
- **What makes it stronger or weaker:** stronger when doji are rare on that chart, at important junctions, late in a mature trend, or with other signals present. Weaker on charts full of doji, on charts under 30 minutes, in the middle of a trading band (the Oct 31 doji on Exhibit 8.5 was "unimportant" for this reason, p. 151), and in downtrends.
- **Codable for our intraday ETF bot:** Yes.
  - `body = abs(close-open)`, `range = high-low`.
  - `is_doji = range > 0 and body <= doji_frac * range`, with `doji_frac = 0.10` by default. Test 0.05-0.15.
  - Rarity filter (Nison's "only where doji are rare"): `doji_rate = count(is_doji over last rarity_lb bars) / rarity_lb`, and require `doji_rate <= max_doji_rate`. Defaults: `rarity_lb = 50`, `max_doji_rate = 0.10`. Compute it per symbol, since UNG and XLE will differ from SPY.
  - Meaningful-range filter, so tiny dead bars don't count as doji: `range >= min_range_atr * ATR(14)`, default 0.6. On 5-minute bars, open==close happens all the time in quiet lunchtime bars. Without this filter the signal is noise.
  - Near-doji upgrade: allow `doji_frac` up to 0.15 when a "junction" flag is true (at a level from Ch. 11, or the trend is extended, e.g. `abs(close - EMA20) >= 2*ATR`).
  - 5-minute adaptation: Nison's sub-30-minute warning applies, though SPY/QQQ are as active as the S&P futures he exempts. Run the same logic on 15- and 30-minute bars built from the 1-minute data, and compare. Skip the first bar of the session (the opening auction distorts open) unless testing it on purpose.
- **Discretionary parts:** whether a near-doji "counts"; what an "important junction" is; judging maturity of a trend.

### Doji at a top / doji after a long white candlestick (bearish, reversal, 2 candles)
- **Rules (Nison):** an uptrend, preferably extended or overbought. Then a doji appears, especially right after a long white candle (pp. 150, 154). The Exhibit 8.4 caption says the doji can be away from the prior candle (gapped) or inside it, so a gap is not required. The doji takes back the buyers' control shown by the long white day (p. 154). Stronger still after several long white candles. In Exhibit 8.7, doji 3 followed three long white candles and formed a harami cross (p. 153).
- **What it signals:** buyers have lost conviction; a top, or a shift from up to sideways (Exhibit 8.8, doji 1, p. 154).
- **Confirmation he asks for:** less confirmation is needed at tops than at bottoms (p. 152), but confirmation still raises success. His examples: a following hanging man and then a long black candle; the next session's long black candle; a next-day black candle that completes an evening doji star (pp. 152, 154). In Exhibit 8.7, the next day spiked higher intraday but sold off hard into the close. He reads that as confirmation (p. 153). In Exhibit 8.6, a white candle after the doji meant the doji was *not* confirmed.
- **Entry, stop and exit guidance he gives:** when doji 3 appeared after a strong uptrend, he says longs should protect themselves: take partial profits, raise stops, or sell calls. The strong uptrend argued *against* going short (p. 153). He gives no stop for a short entry.
- **What makes it stronger or weaker:** stronger after a long, extended rally; after several long white candles; when it also forms a harami cross or evening doji star; when confirmed by a black candle or a failed spike. Weaker if the next candle is white and higher.
- **Codable for our intraday ETF bot:** Yes.
  - Long white bar (bar t-1): `close > open and body >= long_mult * mean(body, 20) and body >= 0.6 * range`. Default `long_mult = 1.5`.
  - Uptrend: `close[t-1] > EMA(close, 20)` and `close[t-1] - min(low, trend_lb) >= trend_atr * ATR(14)`. Defaults `trend_lb = 12` bars (one hour), `trend_atr = 2.0`. Alternative: bar t-1 makes a new session high.
  - Bar t: `is_doji` (generic block above, rarity and range filters included). Allow it gapped or inside.
  - Confirmation bar t+1 (recommended; the default variant): `close[t+1] < open[t+1]` and `close[t+1] < low[t]` (strict) or `< (high[t]+low[t])/2` (loose).
  - Short entry: next bar's open after confirmation, or a stop order at `low[t] - tick`.
  - Stop: `max(high[t], high[t+1]) + buffer`, with `buffer = 0.1*ATR` or 2 ticks. Size = `floor(100 / (entry - stop))` shares.
  - Exit: trailing stop (e.g. chandelier `lowest_low_since_entry + 2*ATR`, or prior-bar high once 1R in profit). Flat by close.
  - Long-side variant (Nison's own use): tighten the trailing stop on an existing long to below `low[t]`.
  - 5-minute note: require the range filter. Optionally require the long white bar to be at least 1.5x the median 5-minute range for that time of day.
- **Discretionary parts:** "extended" or "overbought"; whether a white bar is "long"; choosing between protecting longs and shorting (he chooses protection in a strong uptrend).

### Doji in a downtrend / doji at bottoms (bullish, reversal, 1 candle)
- **Rules (Nison):** a doji after a decline. Nison says from experience these lose reversal potential. In Exhibit 8.5 bonds, doji 3-7 in the decline were not reversals. Only doji 8 and 9, forming a double bottom, turned the market (albeit temporarily) (pp. 151-152).
- **What it signals:** a balance of forces, but not enough on its own to stop a decline.
- **Confirmation he asks for:** more confirmation than at a top (p. 151). In his example the confirmation was a double bottom made by two doji.
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** stronger when it coincides with a retest of a prior low (double bottom). Weaker alone in a falling market.
- **Codable for our intraday ETF bot:** Partly. A downtrend doji should *not* be a standalone long trigger. Use it as a candidate only, and require one of these: (a) bullish confirmation, `close[t+1] > high[t]` with a white bar; or (b) `abs(low[t] - prior_swing_low) <= 0.1*ATR`, a double-bottom retest with prior swing low = lowest low of a pivot with `k=3` bars each side within the last 60 bars. Stop: `min(low[t], low[t+1]) - buffer`. Treat a downtrend doji with no confirmation as a *continuation/no-trade* filter (don't cover shorts on it).
- **Discretionary parts:** which retest qualifies as a double bottom.

### Long-legged doji (bearish at tops, reversal, 1 candle)
- **Rules (Nison):** a doji with one or two very long shadows (p. 151). The market pushed strongly one way and then the other within the session, then closed at or very near the open (p. 157). Nison counts near-doji ("close enough") as long-legged doji in his examples (Exhibits 8.12, 8.13). He calls it especially important at tops (p. 154).
- **What it signals:** the market has "lost its sense of direction" (p. 157); a top. Several such lines after a rally signal a tired market. Exhibit 8.12 sugar: a cluster of doji/near-doji and two rickshaw-man lines made a major top. Nison jokingly calls it the "falling chandelier" (p. 157).
- **Confirmation he asks for:** none specified beyond general doji confirmation. In Exhibit 8.14 gold, later long upper shadows near the same high confirmed the resistance it set (p. 158).
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** stronger when it also completes another pattern. Exhibit 8.13: harami plus tweezers top, a "confluence" (p. 158). Also stronger when several appear in a row after a rally, or when it is at a prior resistance (Ch. 11, Exhibit 8.18 and 11.7).
- **Codable for our intraday ETF bot:** Yes.
  - `is_doji` (allow `doji_frac` up to 0.15) and `range >= ll_range_mult * ATR(14)`, default 1.5.
  - At least one shadow long: `max(upper_shadow, lower_shadow) >= 0.4*range`, or both `>= 0.3*range`.
  - Context: uptrend as above, and/or `high[t]` within `0.15*ATR` of a resistance level (Ch. 11 levels).
  - Trigger short when `close[t+1] < low_of_body[t]` (or `< low[t]` for strict). Stop = `high[t] + buffer`. Wide ranges mean wide stops and few shares at $100 risk. Consider the strict trigger, or an entry on a retest of the body with stop above high.
- **Discretionary parts:** how long is "very long".

### Rickshaw man (bearish at tops / either, reversal, 1 candle)
- **Rules (Nison):** a long-legged doji whose open and close are in the **center** of the range (p. 157). In Exhibit 8.18 (soybeans, 60-minute) the real body was small enough to count as a doji.
- **What it signals:** same as the long-legged doji: irresolution and loss of direction. Exhibit 8.18: a rickshaw man in the first hour of the day, then another doji a few hours later. Together they marked the reversal and became significant resistance (p. 162).
- **Confirmation he asks for:** a second doji nearby added proof (p. 162).
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** same as the long-legged doji.
- **Codable for our intraday ETF bot:** Yes. Long-legged doji definition plus `abs((open+close)/2 - (high+low)/2) <= center_tol * range`, default `center_tol = 0.15`. Same trigger and stop. Also record `high[t]` as an intraday resistance level (see "Doji as support and resistance").
- **Discretionary parts:** none beyond the long-legged doji.

### High-wave line(s) (either, reversal, 1+ candles; a group is the pattern)
- **Rules (Nison):** a *non-doji* session with a small real body and very long upper and/or lower shadow. A **group** of high-wave candles is a reversal formation (p. 157).
- **What it signals:** loss of direction; a reversal.
- **Confirmation he asks for:** none stated.
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** a cluster is stronger than a single bar.
- **Codable for our intraday ETF bot:** Partly. `small_body = body <= 0.3*range and body > doji_frac*range`; `high_wave = small_body and (upper_shadow >= 0.35*range or lower_shadow >= 0.35*range) and range >= 1.2*ATR`. Pattern = at least 2 high-wave or long-legged bars in the last 4, after a trend of at least `trend_atr` ATR. Use it as a "trend exhaustion" flag that tightens trailing stops, rather than as a direct entry. As an entry, use a break of the cluster's low (after an uptrend) with stop above the cluster high.
- **Discretionary parts:** cluster size; whether it's a top or bottom.

### Gravestone doji (bearish, reversal, 1 candle)
- **Rules (Nison):** open and close at (or very near) the session's **low**, with a long upper shadow (p. 159). A very minor lower shadow does not void it (Exhibit 8.16, p. 161). It can occasionally occur at bottoms, but its strength is calling tops. Ideally the rally inside the bar reaches a new high for the move before collapsing back to the low (p. 159). It is a specific, more bearish version of the shooting star, with no real body instead of a small one (p. 161).
- **What it signals:** bulls tried to push on and failed completely; a top.
- **Confirmation he asks for:** not required in his text. In Exhibit 8.15 the gravestone coincided with a break of an uptrend support line. In Exhibit 8.16 it confirmed heavy supply at $41, where a stalled pattern had formed earlier (pp. 160-161).
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** the longer the upper shadow and the higher the price level, the more bearish (p. 159). Stronger at a new high for the move, at a prior resistance level, or on a break of an uptrend line.
- **Codable for our intraday ETF bot:** Yes.
  - `is_doji (doji_frac=0.1)`, `lower_shadow <= 0.1*range`, `upper_shadow >= 0.7*range`, `range >= 1.0*ATR(14)`.
  - Context: `high[t] >= max(high, 24 bars before t)` (new 2-hour high), or within `0.15*ATR` of a resistance level, after an uptrend.
  - Entry: short at the next bar's open, or on a break of `low[t]`.
  - Stop: `high[t] + buffer`. That is wide by construction, so prefer the break-of-low entry. Alternative tighter stop: `low[t] + 0.5*range`, which is a partial-retrace invalidation and needs a backtest.
  - Exit: trailing stop; flat by close.
  - Bottom variant ("can sometimes be found at bottoms"): don't code it, since Nison says its forte is tops.
- **Discretionary parts:** "higher price level"; whether a lower shadow is "very minor".

### Doji as support and resistance (either, technique, n/a)
- **Rules (Nison):** doji at significant tops or bottoms can become support or resistance zones (p. 161). Exhibit 8.17 (chart not extracted): the lower shadow of a doji week became support, and a doji-star top became resistance. Exhibit 8.18 (60-minute soybeans): two doji near an intraday high (a rickshaw man in the first hour, another doji a few hours later) became a significant resistance area (p. 162).
- **What it signals:** the extreme of a turning-point doji is a level the market remembers.
- **Confirmation he asks for:** none stated.
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** stronger when two doji cluster at the same extreme.
- **Codable for our intraday ETF bot:** Yes. When a doji (filtered as above) forms at a swing high (bar t is a pivot high, `k=2` bars each side), store `R = high[t]`; zone = `[max(open,close)[t], high[t]]`. At a swing low, store `S = low[t]`; zone = `[low[t], min(open,close)[t]]`. Keep levels for the rest of the session and optionally the next session. Feed them to the Ch. 11 level-test logic: a bearish candle at R means short, with stop `R + buffer`. Merge two doji extremes within `0.1*ATR` into one stronger level.
- **Discretionary parts:** "significant" top or bottom.

### Tri-star (either, reversal, 3 candles)
- **Rules (Nison):** three consecutive doji, with the middle one a doji star (gapped above the other two for a top, below for a bottom) (pp. 162-163). It is very rare. Nison says he had never seen an ideal one, but the variants he shows mattered. Exhibit 8.20 corn: two doji then a small-bodied candle started a 15-cent rally (tri-star bottom). Exhibit 8.21 Dow: three doji after a 170-point advance. The last two also made a tweezers top. The key requirement is three doji or near-doji.
- **What it signals:** major reversal.
- **Confirmation he asks for:** none stated.
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** a long prior move; gaps on the middle doji; added tweezers.
- **Codable for our intraday ETF bot:** Partly. `is_doji` (or `body <= 0.15*range`) on bars t-2, t-1, t; prior trend of at least `trend_atr` ATR. Ideal top: `min(open,close)[t-1] > max(open,close)[t-2]` and `> max(open,close)[t]`. Relaxed: the middle bar's high is the highest of the three. Entry on a break of the three-bar low (top) or high (bottom). Stop beyond the three-bar extreme. Expect very few signals. On 5-minute bars, three doji in a row are more often lunchtime dead air than a reversal, so the range filter is essential and it may be better tested on 15/30-minute bars.
- **Discretionary parts:** acceptance of variants (Nison's own examples are all imperfect).

---

## Ideas for strategies

1. **Doji-after-long-white fade at session highs (short).** On 5-minute bars (also run on 15-minute): a long white bar (body >= 1.5x 20-bar mean body) making a new session high, then a range-filtered, rare doji (`body <= 0.1*range`, `range >= 0.6*ATR`, doji rate over 50 bars <= 10%), then a black confirmation bar closing below the doji low. Short on the next open, stop above the two-bar high, $100 risk, chandelier trail at 2 ATR, flat by close. Variants: with and without confirmation, to test Nison's "less confirmation needed at tops".
2. **Top vs. bottom doji asymmetry test.** Same doji definition, both sides. Hypothesis from p. 151: unconfirmed doji after up-moves reverse more often than after down-moves. Measure the forward 6- and 12-bar return distribution per ETF. If it holds, only take long doji signals with a double-bottom retest (low within 0.1 ATR of a prior pivot low).
3. **Gravestone at resistance (short).** Gravestone (`lower_shadow <= 0.1*range`, `upper_shadow >= 0.7*range`, `range >= 1 ATR`) whose high tags prior-day high, opening-range high or a stored doji-resistance level (within 0.15 ATR). Enter on a break of the gravestone low. Stop above its high. Trail.
4. **Doji levels as intraday S/R.** Record the extremes of doji that form at 5-minute pivot highs/lows. Later in the session, take Ch. 11-style level-test trades (bearish candle at a doji-high level: short; bullish candle at a doji-low level: long), stop 0.1 ATR beyond the level. Compare against random levels to see whether doji extremes add value.
