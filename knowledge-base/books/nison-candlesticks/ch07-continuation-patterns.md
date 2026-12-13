# Chapter 7: Continuation Patterns

Source: Steve Nison, *Japanese Candlestick Charting Techniques* (1991), Chapter 7, book pages 119-148 (extracted text lines 3165-3886). Notes are paraphrased; short phrases in quotes are Nison's.

- "Times to buy, times to sell, and times to rest": most patterns here are a **pause** before the prior trend resumes (p. 119).
- The **window** (gap between one session's range and the next) is the central idea: markets move in the direction of the window, **corrections tend to go back to the window**, and the window acts as **support/resistance**. A trend is voided only when the window is closed **and** pressure continues afterwards (p. 119-120).
- Windows out of a congestion zone or at new highs deserve special attention; old resistance plus a window gives "dual" support (p. 122).
- **Exhaustion counts:** after about **eight to ten record highs/lows** without a real correction, or after **three windows** in one direction, a turn is likely, especially if a reversal candle appears (p. 128-129).
- **Trend first:** a bullish pattern against a major downtrend is a reason to cover shorts, not to buy (p. 124-125). And **wait until a pattern is complete (or confirmed) before acting** (p. 142-143).
- Advance block and stalled patterns are for **protecting or exiting longs, not for shorting** (p. 144).

Missing figures: all pattern diagrams (Exhibits 7.1-7.2, 7.14-7.15, 7.17-7.18, 7.22-7.23, 7.25-7.26, 7.36-7.38, 7.42) and chart examples came through only as captions or axis debris. The tasuki gap, gapping plays, side-by-side white lines and separating lines are described briefly in the text and lean on their diagrams; ambiguities are flagged below.

## Common conventions used in the "Codable" drafts (ours, not Nison's)

Same as the Chapter 5 notes: 5-minute bars, `ATR = ATR(14)`, `body`, `range`, `bodyTop`, `bodyBot`, `long_body`, `small_body`, `doji`, `uptrend/downtrend(t, L=6, m=1.5)`. Risk sized to $100, minimum stop distance `0.25*ATR`, flat by 15:55 ET.

**The window problem intraday.** A true window (`L[t] > H[t-1]` up, `H[t] < L[t-1]` down) is rare between 5-minute bars except in news spikes. Three practical substitutes:
1. **Overnight window:** today's first-bar low above yesterday's high (or first-bar high below yesterday's low). This is the literal Nison window on a daily scale, and its edges (yesterday's high/low and today's opening extreme) become support/resistance for the session.
2. **Partial overnight gap:** today's open beyond yesterday's close but inside yesterday's range; use yesterday's close as the "window" edge (weaker; not Nison's definition).
3. **Intraday micro-window (relaxed):** `L[t] > H[t-2]` (a one-bar "skip" gap, i.e. bar `t-1` is a wide trend bar that leaves a hole between bars `t-2` and `t`), or a 1-minute-bar window inside the 5-minute bar. Label these as relaxed in any backtest.

---

### Window (either, continuation, 2 candles)
- **Shape rules (Nison):** a gap between the prior session's extreme and the current session's extreme: in an uptrend, no overlap between the prior upper shadow and today's lower shadow; in a downtrend, between the prior lower shadow and today's upper shadow (p. 119-120). "Closing the window" = filling the gap.
- **What it signals:** continuation in the window's direction; the window becomes support (rising window) or resistance (falling window) (p. 120).
- **Confirmation he asks for:** none to act on the window; for invalidation, the window must be closed **and** the pressure must continue after the close (p. 120). A window from a low-price congestion area, especially made with a small black candle, can mark a meaningful breakout; one was confirmed as support the next session by a white belt hold (p. 123).
- **Entry, stop and exit guidance he gives:** yes, the most explicit in this part of the book.
  - In an uptrend, use pullbacks to the window as a **buying zone**; vacate longs, and even consider shorts, if selling continues after the window closes. Mirror for falling windows (p. 120).
  - Japanese saying: if a rising window is not closed within three days the market will rally (p. 113).
  - Rallies into a falling window's resistance tend to fail repeatedly (p. 123-127).
- **What makes it stronger or weaker:** breaking out of a congestion zone or making new highs; coinciding with an old support/resistance level; a reversal candle (hammer, harami, engulfing) forming at the window on the retest (p. 122, 127).
- **Codable for our intraday ETF bot:** Yes, as support/resistance logic.
  - Overnight version: `gap_up = L_firstbar_today > H_yesterday` (strict) with `gap_size >= 0.15 * daily ATR`. Window zone = `[H_yesterday, L_firstbar]`.
  - Long setup: in the first `N=60` minutes after the window opens, wait for a pullback that touches the zone (`L[t] <= L_firstbar + 0.1*ATR`) without a 5-minute close below `H_yesterday - 0.1*ATR`; enter on a bullish bar (white close above prior bar high) inside or just above the zone. Stop: a 5-minute close below the bottom of the window (`H_yesterday`) minus `0.1*ATR` ("closed and pressure continues", operationalised as close beyond the window plus one more bar not reclaiming it). Trailing exit.
  - Failure trade: if the window closes and the next bar also closes beyond it, trade in the new direction with stop at the far side of the window.
  - Intraday micro-windows: same logic with the relaxed definition (`L[t] > H[t-2]`), zone = `[H[t-2], L[t]]`.
- **Discretionary parts:** when a "pullback" is a test vs. a breakdown; the "selling pressure continues" judgement.

### Three windows / record highs count (either, reversal, multi-candle)
- **Shape rules (Nison):** after **three rising (or falling) windows**, a top (bottom) is likely, especially if a turning candle (doji, piercing pattern, dark-cloud cover, hanging man) follows the third gap (p. 128-129). Separately, after about **eight to ten new highs (or lows)** in a move without a meaningful correction ("the stomach is 80% full" at eight), a significant correction is likely (p. 128).
- **What it signals:** exhaustion of the trend.
- **Confirmation he asks for:** a reversal candle after the third window; coincidence with resistance (gold example stalled at a prior window, p. 128).
- **Entry, stop and exit guidance he gives:** caution on the long side; none specific.
- **What makes it stronger or weaker:** resistance at the point of the 8th-10th record high; a reversal candle.
- **Codable for our intraday ETF bot:** Partly. `record_high_count`: number of bars since the last swing low (pullback `>= 1.0*ATR` resets it) where `H[t] > max(H[since swing low])`. When `count >= 8`, tighten trailing stops on longs and allow counter-trend setups (evening star, shooting star, bearish engulfing) to trigger. On 5-minute bars, consecutive higher highs are frequent, so consider computing it on 15- or 30-minute bars, or counting only highs exceeding the prior record by `>= 0.1*ATR`. Three-windows version: count overnight windows across days (multi-day context) or relaxed micro-windows within the day.
- **Discretionary parts:** what is a "meaningful correction".

### Upside-gap tasuki and downside-gap tasuki (either, continuation, 3 candles)
- **Shape rules (Nison):** upside: in an uptrend, a white candle **gaps higher** (window from the prior candle), then a black candle **opens within the white body and closes under the white body** (example: closed under the white body's open). The two bodies should be about the same size. Downside version is the mirror. Both are rare (p. 129-130). The diagram is missing; the text does not explicitly say the black candle must leave the window partly open, but the invalidation rule (below) and the example (the window later acted as support) imply the window remains open after the black candle.
- **What it signals:** continuation; the pullback candle is a pause (p. 129).
- **Confirmation he asks for:** none; the black candle's close is the entry.
- **Entry, stop and exit guidance he gives:** **buy at the close of the black candle**. If the market closes the window and selling continues, the bullish view is void (p. 129). The window then acts as support (p. 130).
- **What makes it stronger or weaker:** equal-sized bodies (p. 130).
- **Codable for our intraday ETF bot:** Partly (only with a window substitute).
  - Bars `t-2` (any), `t-1` white, `t` black. Window: `L[t-1] > H[t-2]` (strict), or relaxed `bodyBot[t-1] > bodyTop[t-2] + 0.05*ATR`, or overnight (`t-1` = first bar of the day gapping above yesterday's high). Black bar: `bodyBot[t-1] <= O[t] <= bodyTop[t-1]`, `C[t] < O[t-1]`, `C[t] > H[t-2]` (window not closed), `0.6 <= body[t]/body[t-1] <= 1.6`, prior `uptrend`.
  - Entry: at `C[t]` (Nison). Stop: close below `H[t-2]` (window closed) minus `0.1*ATR`. Trailing exit. Mirror for downside.
  - Natural fit: overnight gap up, first bar white, second bar black pulling back into but not through the gap.
- **Discretionary parts:** none much beyond the window substitute.

### High-price gapping play and low-price gapping play (either, continuation, ~4-13 candles)
- **Shape rules (Nison):** high-price: a sharp one-to-two session advance, then consolidation in a group of **small real bodies** near the highs, then an **upside gap (window) from those small bodies**. Low-price: a steep one-to-two session decline, a congestion band of small bodies near the lows that looks like a base, then a **downside window** (p. 131). For a gapping play the consolidation should last **no more than 11 sessions** (p. 132). An S&P example was accepted with no actual gap (missed by ten cents) and with the initial drop not closing on its low; he stresses these are guidelines (p. 132-134).
- **What it signals:** continuation in the direction of the initial thrust; hopes of a base (or top) are dashed (p. 131).
- **Confirmation he asks for:** the window itself; no window, no signal (p. 131).
- **Entry, stop and exit guidance he gives:** buy (sell) when the window opens (p. 131). The window later served as support (p. 131).
- **What makes it stronger or weaker:** not discussed beyond the 11-session cap.
- **Codable for our intraday ETF bot:** Yes, as a flag/consolidation breakout; very natural intraday.
  - Thrust: 1-2 bars with combined move `>= 2.0*ATR` in one direction, closing in the top 25% of their range (high-price version).
  - Consolidation: `2..11` bars (Nison's cap) all with `small_body` (`<= 0.4*ATR`), holding in the upper half of the thrust (closes `>= thrust_low + 0.5*thrust_range`).
  - Trigger (relaxed window): a bar whose low is at or above the consolidation's highest body top (`L[t] >= max(bodyTop[cons]) - 0.05*ATR`) and that closes above the consolidation high; or the strict version `L[t] > max(H[cons])` if testing whether true windows matter. Overnight version: thrust late in the prior day, small bodies into the close, gap up today.
  - Stop: below the consolidation low (or below the trigger bar's low for tighter risk). Trailing exit. Mirror for low-price gapping play.
- **Discretionary parts:** how close to "near the highs" the consolidation must be.

### Gapping side-by-side white lines (either, continuation, 3 candles)
- **Shape rules (Nison):** upgap: in an uptrend, a white candle that **gaps up**, followed by another white candle of **similar size** with **about the same open**. Downgap: in a downtrend, a white candle gaps lower and is followed by a similar white candle with about the same open (rarer still); still bearish because the white lines are read as short covering (p. 134). He also notes that in a falling market, a black candle gapping lower followed by another black with a lower close points to further decline (p. 134). Diagrams missing.
- **What it signals:** upgap: another leg up; downgap: continued decline after the short-covering pause (p. 134).
- **Confirmation he asks for:** upgap: a **close above the higher of the two white candles** (p. 134).
- **Entry, stop and exit guidance he gives:** buy on that close (implied). The windows "provided a firm footing" as support (p. 135).
- **What makes it stronger or weaker:** upgap version is more bullish at lower price levels (p. 135). Imperfect versions (opens not identical, the lines separated by a day) still accepted (p. 135).
- **Codable for our intraday ETF bot:** Partly. Intraday consecutive bars always open at about the same price as the prior close, not the prior open, so "same open" for two consecutive 5-minute bars is unusual (it implies the first bar's body is near zero or the second opened back at the first's open). Even the overnight case (gap up, first two 5-minute bars both white with near-equal opens) needs the second bar to dip back to the first bar's open, so a literal match is rare. Practical draft: window (any definition from above) followed by two white bars with `|O[t] - O[t-1]| <= 0.15*ATR` and `0.7 <= body[t]/body[t-1] <= 1.4`; buy on a close above `max(C[t-1], C[t])`; stop below the window's lower edge. Expect few signals; low priority.
- **Discretionary parts:** "about the same open", "similar size".

### Rising three methods (bullish, continuation, 5 candles)
- **Shape rules (Nison):** (1) a long white candle; (2) a group of **falling small-bodied candles**, ideally three (two or more than three acceptable), any colour (black most common), that hold **within the first candle's range including shadows**; (3) a final strong white candle that **opens above the prior close** and **closes above the first candle's close** (p. 135-136). Resembles a bull flag/pennant (p. 136).
- **What it signals:** a rest before the uptrend continues (p. 136).
- **Confirmation he asks for:** the final candle as described. If the final white candle fails to close above the first candle's close by a hair, a **new high close in the next session** confirms (p. 137-138); a 60-minute crude oil example with an equal close was confirmed when the next hour opened above the last white candle (p. 138).
- **Entry, stop and exit guidance he gives:** act only on a completed or confirmed pattern (p. 142-143). The top of the pattern became support on a later test (p. 138).
- **What makes it stronger or weaker:** higher volume on the white (long) sessions than on the small candles (p. 137). Can be negated by a later reversal signal such as a hammer/bullish engulfing in the falling version (p. 143).
- **Codable for our intraday ETF bot:** Yes; a clean, native intraday pattern (one of his examples is on 60-minute bars).
  - Bar `i` white with `long_body` (`body >= 1.0*ATR`). Then `k` bars, `k_min=2 <= k <= k_max=5`, each with `body <= 0.5*body[i]`, with every `H <= H[i]` and every `L >= L[i]` (within shadows), and a falling drift (`C[last small] < C[first small]` or lower highs).
  - Final bar `t` white, `C[t] > C[i]` (optionally `C[t] > max(H[small bars])`), `body[t] >= 0.7*ATR`. Nison's "opens above the prior close" cannot be met intraday except by noise; replace with `C[t] > O[t]` and `C[t] > H[t-1]`.
  - Optional volume filter: mean volume of bars `i` and `t` > 1.3 × mean volume of the small bars.
  - Entry: at `C[t]` or next open. Stop: below `min(L[small bars]) - 0.05*ATR` (or below `L[i]` for the loose version). Trailing exit.
  - Near-miss rule: if `C[t]` is within `0.05*ATR` below `C[i]`, wait for the next bar to close above `C[i]`.
- **Discretionary parts:** the prior trend; how small the small candles must be.

### Falling three methods (bearish, continuation, 5 candles)
- **Shape rules (Nison):** in a downtrend: a long black candle; about three small **rising** candles (usually white) whose bodies hold within the first candle's range (including shadows); a final black candle that **opens under the prior close** and **closes under the first black candle's close** (p. 136-137). Four small bodies also acceptable (p. 140).
- **What it signals:** continuation lower; like a bear flag (p. 137). An example combined it with a failed rally to a falling window (p. 140).
- **Confirmation he asks for:** the final black candle; if its close only matches the first candle's close, bearish follow-through in the next session is needed. A 60-minute copper example **failed** without that confirmation and turned into a harami cross; lesson: do not anticipate completion (p. 142-143).
- **Entry, stop and exit guidance he gives:** act only once completed/confirmed (p. 143). Negated by a subsequent hammer and bullish engulfing (p. 143).
- **What makes it stronger or weaker:** tick volume expanding on the black candles and shrinking on the small white ones (p. 140-142).
- **Codable for our intraday ETF bot:** Yes. Mirror of rising three methods: black `long_body[i]`; `2..5` small bars inside `[L[i], H[i]]` drifting up; final black bar with `C[t] < C[i]` (and ideally `< min(L[small])`). Stop above `max(H[small bars]) + 0.05*ATR`. Same volume filter and near-miss confirmation.
- **Discretionary parts:** as above.

### Three advancing white soldiers (bullish, continuation, 3 candles)
- **Shape rules (Nison):** three white candles with consecutively higher closes; each opens **within or near the prior white body**; each closes **at or near its high**. Most meaningful when appearing **at a low price area after a period of stable prices** (p. 143). Listed in the continuation chapter but functions as a bottom/breakout signal in that context.
- **What it signals:** strength ahead; a healthy rise (p. 143-144).
- **Confirmation he asks for:** none.
- **Entry, stop and exit guidance he gives:** be cautious if the candles are very extended (overbought) (p. 144). A later set of soldiers that each closed on their high failed when a harami appeared the next week (p. 146-147).
- **What makes it stronger or weaker:** emerging from a low-price base; closes on the highs. Weaker as it turns into an advance block or stalled pattern (below), or after an already extended advance (p. 145).
- **Codable for our intraday ETF bot:** Yes.
  - Bars `t-2..t` white; `C[t] > C[t-1] > C[t-2]`; each `(H - C) <= 0.2*range`; `O[t-1]` and `O[t]` within `[bodyBot[prev] - 0.05*ATR, bodyTop[prev] + 0.05*ATR]` (always true-ish intraday, so the shape filters do the work); each `body >= 0.5*ATR`.
  - Context (Nison): prior `N=12` bars in a tight range (`max(H)-min(L) <= 1.5*ATR`) and near the session low or below VWAP.
  - Over-extension guard: skip if `C[t] - O[t-2] > 3*ATR`, or require entry on the first pullback.
  - Entry: next open, or a limit at the middle soldier's close. Stop: below `L[t-1]` or below `O[t-2]`. Trailing exit.
- **Discretionary parts:** "low price area", "very extended".

### Advance block (bearish, neutral, 3 candles)
- **Shape rules (Nison):** a three-white-soldiers-like group where the second and third (or just the third) candle **weakens**: progressively smaller white bodies or relatively long upper shadows on the latter candles (p. 144).
- **What it signals:** the rally is running into trouble; longs should protect themselves. Not normally a top reversal but can precede a meaningful decline (p. 144).
- **Confirmation he asks for:** none; a following hanging man or shooting star in his examples added evidence (p. 144-145).
- **Entry, stop and exit guidance he gives:** use it to **liquidate or protect longs, not to short** (p. 144). Especially cautious in a mature uptrend / at higher price levels (p. 144-145).
- **What makes it stronger or weaker:** occurrence after an extended advance rather than from a low base (p. 145).
- **Codable for our intraday ETF bot:** Yes, as an exit rule. Three white bars with higher closes and either `body[t] < body[t-1] < body[t-2]` (each at most `0.8×` the prior) or `upper_shadow >= 0.4*range` on bars `t-1` and/or `t`, after `uptrend` or `record_high_count >= 5`. Action: tighten long trailing stops to `L[t]`, or take partial profit. Do not short on it.
- **Discretionary parts:** degree of "weakening".

### Stalled (deliberation) pattern (bearish, neutral, 3 candles)
- **Shape rules (Nison):** two long white candles making a new high, followed by a **small white candle** that either gaps away (becoming a star) or sits "riding on the shoulder" of the long white body, i.e. at the upper end of the prior body (p. 144).
- **What it signals:** bulls' strength at least temporarily exhausted; often a time of deliberation (sideways) rather than a reversal (p. 144, 147).
- **Confirmation he asks for:** none; in one example a close above the stalled pattern's last candle (a hanging man) two weeks later meant the market was unlikely to fall (p. 145).
- **Entry, stop and exit guidance he gives:** time for longs to **take profits**; protect longs, do not short (p. 144). A later window out of the congestion completed a high-price gapping play and resumed the advance (p. 147).
- **What makes it stronger or weaker:** after an extended series of white candles; the small candle being a star or shooting star; higher price levels (p. 144-147).
- **Codable for our intraday ETF bot:** Yes, as an exit rule. `C[t-2] > O[t-2]`, `C[t-1] > O[t-1]` both `long_body`, `H[t-1]` a new session high; bar `t` white with `body[t] <= 0.35*body[t-1]` and `bodyBot[t] >= bodyTop[t-1] - 0.3*body[t-1]` (on the shoulder). Action: take profit on part or all of a long; arm a high-price gapping play (Chapter 7) for re-entry if the consolidation then breaks up.
- **Discretionary parts:** none major.

### Separating lines (either, continuation, 2 candles)
- **Shape rules (Nison):** two opposite-coloured candles with the **same open** (contrast: counterattack lines share the same close). Bullish: in a rise, a black candle (especially a long one), then the next session **gaps up to open at the black candle's open** and closes higher; the white line should also be a **bullish belt hold** (opens on its low). Bearish separating line is the mirror (p. 147-148). Diagram (Exhibit 7.42) missing.
- **What it signals:** the counter-trend side lost control; the prior trend continues (p. 147).
- **Confirmation he asks for:** none stated.
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** a long first (counter-trend) candle; the second candle opening on its low (belt hold).
- **Codable for our intraday ETF bot:** Partly, **opening bars only**. Between consecutive 5-minute bars, bar `t` cannot open at bar `t-1`'s open after a long body. Overnight version (bullish): uptrend over the prior days; prior session (or its last hour) closes as a long black candle; today opens at or above that black candle's open (`O_today >= O_blackcandle - 0.1 * daily ATR`); first 5-minute bar(s) form a white belt hold (no lower shadow to speak of). Entry: close of the first bar or break of its high; stop below the first bar's low; trail. Mirror for bearish. Also usable with 30-60-minute candles built from the 1-minute data across the overnight boundary.
- **Discretionary parts:** "about" the same open; how long the black candle must be.

---

## Ideas for strategies

1. **Overnight-window pullback (corrections go back to the window).** If the first 5-minute bar's low is above yesterday's high (or its high is below yesterday's low), wait for the first pullback into the window zone within the first 90 minutes; enter in the gap direction on a bullish (bearish) confirming bar; stop on a 5-minute close through the far side of the window plus a follow-through bar; trail at 2 ATR; flat by close. Compare against fading the window, and split results by gap size and whether the gap broke out of a multi-day range (Nison's "windows from congestion deserve special attention").
2. **Rising/falling three methods on 5-minute bars, with volume filter.** Long bar, 2-5 contained small bars, completion bar closing beyond the first bar's close; stop beyond the pause's extreme; require the completion only (no anticipation). Test with and without Nison's volume condition across SPY, QQQ, IWM, XLK, XLF.
3. **Intraday high-/low-price gapping play.** Thrust of 1-2 bars totalling `>= 2 ATR`, then 2-11 small-bodied bars holding in the upper half of the thrust, then a breakout bar that closes above the consolidation high with its low at or above the consolidation's highest body top. Stop under the consolidation low. Also run the overnight variant (late-day thrust, quiet close, gap-up open).
4. **Exhaustion-aware trend exits.** Run a basic trend-follow (e.g. VWAP + EMA trend with 2-ATR trail) and add Nison exit overlays: advance block or stalled pattern → tighten trail to the last bar's low; `record_high_count >= 8` → halve the trail distance; harami (Chapter 6) → stop to the baby's low. Measure the change in average giveback and expectancy versus the plain trail.
