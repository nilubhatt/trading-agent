# Chapter 4: Reversal Patterns

Source: Nison (1991), pp. 27-53 (extracted text lines ~985-1709).

**Figure note:** In the extraction, the idealised drawings are only captions and garbled glyphs: Exhibits 4.1-4.6 (reversal outcomes, hammer/hanging man), 4.18-4.19 (engulfing), 4.24 (dark-cloud cover), 4.29 (piercing) and 4.30-4.32 (on-neck, in-neck, thrusting). The market examples (4.7-4.17, 4.20-4.23, 4.25-4.28, 4.33-4.36) are unreadable chart residue. Everything below comes from Nison's prose. The on-neck, in-neck and thrusting tolerances lean most heavily on drawings I could not see.

- **"Reversal" means trend *change*, not necessarily reversal.** After a top signal, prices may go sideways, resume the uptrend, or turn down. His analogy is the brake lights of a car (pp. 27-28).
- **Trade new positions only in the direction of the major trend.** A top pattern in a bull market means *liquidate longs*, not go short. The same pattern in a prevailing downtrend can be used to short (p. 28). For us: use counter-trend signals as exits only.
- Every pattern needs a **prior trend to reverse**, even a minor one. A hammer shape with no prior decline isn't a hammer (p. 34). A bullish engulfing pattern outside a downtrend "did not warrant action" (p. 42).
- **Context overrides shape.** A hammer the day after a shaven long black candle, one that also breaks old support, should wait for confirmation (p. 32). Patterns that coincide with support/resistance are much more reliable (pp. 46-47).
- The definitions are guidelines. He accepts near-misses: a lower shadow under 2x the body, a body that missed engulfing by 8 ticks, a dark-cloud cover that opened *at* rather than above the prior high (pp. 31, 41, 46).
- Intraday candles work the same way (an hourly hammer example, pp. 32-34).

**Shared definitions** (see Ch. 3 for `body`, `range`, `upper`, `lower`, `mid_body`, `ATR`, `avg_body`). All on 5-minute bars, where t is the signal bar.
- `prior_down(t)`: `close[t-1] < EMA20[t-1]` **and** `close[t-1] < close[t-1-k]` with `k = 6` (net decline over ~30 min). Optionally also `low[t] <= min(low[t-L..t-1])` with `L = 10` (the pattern makes the local low). `prior_up` is the mirror.
- `major_trend`: the sign of `close - EMA20` on 30- or 60-minute bars built from the same 1-minute data, or above/below session VWAP. Per Nison, open new positions only with `major_trend`; otherwise use the signal only to exit an existing position.
- Position size: `shares = floor(100 / |entry - stop|)`. Skip the trade if `|entry - stop| < max(0.15 * ATR, $0.02)` (stop too tight to survive noise) or if the position exceeds the buying-power cap.
- Session rules: no new entries after ~15:30 ET; flatten by 15:55 ET. Gaps: only the first bar of the session can have a real gap versus the prior bar (the overnight gap). Within the day, use the relaxed gap rules given per pattern.

### Hammer (bullish, reversal, 1 candles)
- **Shape rules (Nison):** (1) Real body at the upper end of the session's range; colour not important. (2) Lower shadow at least **twice the height of the real body**. (3) **No, or a very short,** upper shadow. Must follow a decline, even a minor one (pp. 28-29, 34).
- **What it signals:** The market is "hammering out" a base. Sellers pushed price down but it closed back near the high, so the downtrend should end (pp. 28-29). Japanese name *takuri*, roughly "feeling for the bottom".
- **Confirmation he asks for:** Not strictly required for an ideal hammer. When context is bearish, wait for confirmation, for example **a white candle that closes above the hammer's close** (p. 32). In the hourly example, a gap lower followed by a white candle closing higher helped confirm the bottom (p. 34).
- **Entry, stop and exit guidance he gives:** None given for the hammer. (General principle: trade only with the major trend, p. 28.)
- **What makes it stronger or weaker:** Stronger with a longer lower shadow, a shorter upper shadow, a smaller body, and a white body (slightly more bullish), p. 29. Also stronger when it rejects new lows below prior lows, so the bears "fumbled" (Exhibit 4.9 discussion, pp. 31-32), and when two hammers come in succession. Weaker: the prior bar was a strong shaven long black candle, the hammer punctured established support, or the lower shadow is under 2x the body (still usable but less perfect, pp. 31-32).
- **Codable for our intraday ETF bot:** Yes.
  - Shape: `lower >= shadow_mult * body` with `shadow_mult = 2.0` (test 1.5 as Nison's "variation"); `upper <= upper_tol * range` with `upper_tol = 0.10`; `body <= 0.35 * range`; `min(open, close) >= low + 0.6 * range`; `range >= 0.75 * ATR` (the shadow must be meaningful on a 5-minute bar).
  - Context: `prior_down(t)` and `low[t] = min(low[t-10..t])`.
  - Confirmation (default on): bar t+1 is white and `close[t+1] > close[t]`. Stricter variant: `close[t+1] > high[t]`.
  - Entry at the confirmation bar's close, or a buy-stop at `high[t] + 1 tick` valid for 2 bars.
  - Stop: `low[t] - max(1 tick, 0.1 * ATR)`. Exit: trailing stop (for example, the lowest low of the last 3 bars, or 2 * ATR chandelier), plus the session-close flatten.
  - Long only when `major_trend` is up or flat (a pullback-buy context). Otherwise use it only to cover shorts.
  - Strength score: add points for `lower >= 3 * body`, a white body, a close in the top 10% of the range, a test of a known level (prior-day low, opening-range low, VWAP -2σ), or a new low below the prior swing low that fails.
  - 5-minute adaptation: no gap needed. Prefer hammers formed after the first 15 minutes, or include the 9:30 bar but compare results separately (opening-bar ranges are outsized).
- **Discretionary parts:** "Very short" upper shadow and "upper end of range" need thresholds. Deciding whether context is bearish enough to require confirmation (prior marubozu, broken support) and identifying meaningful support are partly discretionary, but can be approximated with the flags above.

### Hanging man (bearish, reversal, 1 candles)
- **Shape rules (Nison):** The same shape as the hammer: small body at the top of the range, lower shadow at least 2x the body, no or a very short upper shadow, either colour. Must appear **after a rally / uptrend** (pp. 28-29, 34). If a hammer-shaped line formed near the highs of a prior black candle in an uptrend, it would count as a hanging man (p. 34).
- **What it signals:** The prior up-move may be ending. Once the market starts selling off during the session it has become "vulnerable to a fast break". Anyone who bought the open or close is left "hanging" if price then falls (pp. 29-30).
- **Confirmation he asks for:** **Especially important** for this pattern (p. 29). Acceptable confirmations: (a) the next session opens **below the hanging man's real body**; the bigger the gap down, the more likely a top (p. 30); (b) a **black candle closing below the hanging man's close** (pp. 30, 35). Unconfirmed hanging men (the next bar opened higher, or no black follow-through) failed in his examples (Exhibits 4.14, 4.15).
- **Entry, stop and exit guidance he gives:** None explicit. On a confirmed one he says it is "time to vacate longs" (p. 38). Shorting only in line with the major trend.
- **What makes it stronger or weaker:** Stronger with a longer lower shadow, a smaller body, no upper shadow, a black body (slightly more bearish), a new high for the move made via an opening gap on the hanging man day (Exhibit 4.13), and a bigger gap down the next session. A lower shadow under 2x the body can still work if confirmed (p. 31).
- **Codable for our intraday ETF bot:** Yes.
  - Shape identical to the hammer.
  - Context: `prior_up(t)` and `high[t] >= max(high[t-10..t-1])` (at or near a new local high).
  - Confirmation, 5-minute adaptation: a gap below the body is rare between consecutive 5-minute bars because the next open ≈ this close (near the high). Replace it with **bar t+1 black and `close[t+1] < min(open[t], close[t])`** (closes below the hanging man's body), or at least `close[t+1] < close[t]` per Nison's option (b). Keep the true "opens below body" test only for a hanging man on the last bar of the prior day versus today's open, or across a lunch-time halt.
  - Entry short at the confirmation close, only if `major_trend` is down (a rally within a downtrend); otherwise exit longs only.
  - Draft stop: `high[t] + max(1 tick, 0.1 * ATR)` (our choice; Nison gives none). Trail with the highest high of the last 3 bars or 2 * ATR.
- **Discretionary parts:** How much of a rally is required, and whether the market is "full of bullish energy". The best confirmation (a real gap) mostly doesn't exist intraday, so the edge may be weaker on 5-minute bars than on dailies. Backtest the close-below-body version.

### Bullish engulfing pattern (bullish, reversal, 2 candles)
- **Shape rules (Nison):** (1) The market is in a clearly definable downtrend, even a short-term one. (2) The second real body **engulfs the prior real body**; shadows need not be engulfed. (3) The second body is the opposite colour (white after black). Exception: if the first body is a doji or nearly one, a tiny white body engulfed by a very large white body after an extended decline can also count (pp. 38-39). It may also appear at the bottom of a lateral band (p. 42).
- **What it signals:** A major bottom reversal; buying pressure overwhelmed selling pressure (p. 38).
- **Confirmation he asks for:** None required. Invalidation: if a long black candle closes **below the pattern's lows**, another downleg should resume (p. 49).
- **Entry, stop and exit guidance he gives:** No explicit entry. The implied invalidation level is the pattern low, on a close basis.
- **What makes it stronger or weaker:** (1) A very small first body and a very long second body. (2) It comes after a protracted or very fast move (an overextended market). (3) Heavy volume on the second body. (4) The second body engulfs more than one prior body (pp. 39-40). Unlike the Western reversal day it needs **no new low**, so it can signal earlier (pp. 39, 41). Ignore it if there was no prior downtrend (Exhibit 4.22, p. 42).
- **Codable for our intraday ETF bot:** Yes.
  - Bars: `close[t-1] < open[t-1]` (or bar t-1 is a doji, `body[t-1] <= 0.1 * range[t-1]`); `close[t] > open[t]`; `open[t] <= close[t-1]` and `close[t] >= open[t-1]`, with `body[t] > body[t-1]`.
  - 5-minute adaptation: `open[t] ≈ close[t-1]` is normal intraday, so equality is allowed. The real test is `close[t] >= open[t-1]`. Optional buffer: `close[t] >= open[t-1] + engulf_buf` with `engulf_buf = 0`, or 1 tick.
  - Context: `prior_down(t-1)`.
  - Quality filters to test: `body[t] >= 1.0 * avg_body`; `body[t-1] <= 0.5 * avg_body` (small then big); `RVOL[t] >= 1.5` (volume vs the same time-of-day average over 20 days); `n_engulfed >= 2` (bar t's body covers the bodies of bars t-1 and t-2); extension, meaning the decline over the last 12 bars is at least `2.0 * ATR`.
  - Entry at the close of bar t, or a buy-stop above `high[t]` on bar t+1.
  - Stop: `min(low[t-1], low[t]) - 1 tick`. Alternative per Nison: exit on a black bar closing below the pattern low. Trailing exit.
- **Discretionary parts:** "Clearly definable" trend and "protracted" move need thresholds. The doji exception widens false positives; test it as a separate variant. Volume confirmation is weaker on ETFs at times dominated by program flow (open and close).

### Bearish engulfing pattern (bearish, reversal, 2 candles)
- **Shape rules (Nison):** The mirror of bullish engulfing: a clear uptrend (even short-term), a black body that engulfs the prior white body (shadows are irrelevant), opposite colours, and the same doji exception (a minute black body engulfed by a very large black one), pp. 38-39.
- **What it signals:** A top reversal; the bears took over (p. 38). In the eclipse analogy, it is a "total eclipse" and a more meaningful top than the dark-cloud cover (p. 44).
- **Confirmation he asks for:** None required. Invalidation: a long white candle closing **above the pattern's highs** could presage another rally (p. 44).
- **Entry, stop and exit guidance he gives:** No explicit entry. The implied invalidation is the pattern high, on a close basis.
- **What makes it stronger or weaker:** The same four factors (small then large body, after a protracted or fast rise, heavy volume on the black body, engulfs several bodies). It doesn't need a new high, unlike the Western reversal day, which gives earlier signals (pp. 41-42). Near-misses (it failed to engulf by 8 ticks) were still treated as valid (p. 41).
- **Codable for our intraday ETF bot:** Yes. Mirror the bullish rules: `close[t-1] > open[t-1]` (or doji), `close[t] < open[t]`, `open[t] >= close[t-1]`, `close[t] <= open[t-1]`, `body[t] > body[t-1]`, `prior_up(t-1)`, with the same quality filters. Near-miss tolerance: `close[t] <= open[t-1] + nearmiss` with `nearmiss = 0.05 * body[t-1]` (test 0). Stop: `max(high[t-1], high[t]) + 1 tick`. Short only with a down `major_trend`; otherwise exit longs.
- **Discretionary parts:** As for bullish engulfing. Nison's 8-tick latitude has no clean equivalent, so keep the near-miss tolerance as a tested parameter.

### Dark-cloud cover (bearish, reversal, 2 candles)
- **Shape rules (Nison):** After an uptrend, or at the top of a congestion band. Day 1 is a **strong white** body. Day 2 **opens above day 1's high** (above the upper shadow). He picks this over the looser "above the prior close" definition (p. 6). Day 2 closes **near its low and well within day 1's white body**. Some Japanese technicians require the close to be **more than 50% into the white body**; below the midpoint is preferred, and if it doesn't get there, wait for more bearish confirmation (pp. 43-44). If day 2 closes below day 1's open, it is a bearish engulfing pattern instead (p. 44).
- **What it signals:** A top reversal. Bulls had full control (a gap up after a strong white candle), then the rally failed and price closed deep in the prior body, giving longs second thoughts (p. 44).
- **Confirmation he asks for:** If penetration is under 50%, wait for further bearish confirmation (p. 44). In his examples, other bearish signals or a resistance level confirmed each one (pp. 46-47).
- **Entry, stop and exit guidance he gives:** **Stop for shorts at the new high of day 2** (p. 44). Invalidation: a long white candle closing above the pattern's highs could presage another rally (p. 44).
- **What makes it stronger or weaker:** (1) Deeper penetration into the white body. (2) Day 1 a shaven-bottom/shaven-head white candle and day 2 a long black candle opening on its high and closing on its low. (3) Day 2 opens above a **major resistance** level and fails. (4) Very heavy volume at day 2's open, a buying blow-off (p. 45). Also very bearish when day 2's opening high takes out highs from months back, not just days (pp. 47-48). Variation: day 2 opening *at* rather than above day 1's high is weaker but still a warning (p. 46).
- **Codable for our intraday ETF bot:** Yes, with a relaxed gap rule.
  - Bar t-1: `close > open`, `body >= 0.6 * range`, `body >= 1.0 * avg_body`. Context `prior_up(t-1)`.
  - Bar t: `close < open`; `close[t] < close[t-1] - pen * body[t-1]` with `pen = 0.5` (test 0.3 plus confirmation, and 0.7); `close[t] > open[t-1]` (else it is engulfing); `close[t] - low[t] <= 0.25 * range[t]` (closes near its low).
  - 5-minute gap relaxation: replace "opens above day 1's high" with **`high[t] > high[t-1]`** (bar t makes a new high, then fails) **and** `open[t] >= close[t-1]`. A strict-gap variant applies only to the session's first bar versus the prior day's last bar (or the prior day's high).
  - Entry short at the close of bar t (or on a break of `low[t]` within 2 bars when `pen < 0.5`).
  - Stop: `high[t] + 1 tick` (Nison's stop). Trailing exit.
  - Strength flags: `high[t]` takes out the session high, prior-day high or opening-range high; `RVOL[t] >= 1.5`; both bars shaven.
  - Short only with a down or flat `major_trend`; in an uptrend, exit longs only.
- **Discretionary parts:** "Strong" white body and "major resistance" need definitions. The gap (the heart of the daily pattern's psychology) doesn't exist on most intraday bars. The new-high proxy captures the failed-breakout idea, but the edge must be re-verified.

### Piercing pattern (bullish, reversal, 2 candles)
- **Shape rules (Nison):** In a falling market. Day 1 is a black real body (ideally long, a weak session). Day 2 is a **long white** body that **opens sharply lower, below day 1's low**, and closes **above the midpoint of day 1's black body**. Less flexibility than the dark-cloud cover: the white candle **should push more than halfway** in (pp. 48-49). If it closes above day 1's open, it is a bullish engulfing pattern. Variation: day 2 opens below day 1's body but not below its low, closes more than 50% in, and is a warning that the downleg is tiring (p. 52).
- **What it signals:** A bottom reversal. A gap lower satisfies the bears, then a surge into the close shows new lows couldn't hold (p. 49).
- **Confirmation he asks for:** None required for a classic one. Invalidation: if a long black candle closes **below the pattern's lows**, another downleg should resume (p. 49).
- **Entry, stop and exit guidance he gives:** No explicit entry. Invalidation on a close below the pattern low (p. 49).
- **What makes it stronger or weaker:** The same four factors as the dark-cloud cover, reversed: deeper penetration, shaven candles (Exhibit 4.34's white bar opened on its low and closed on its high), opening below major support then recovering, and heavy volume (p. 49). Also stronger when it coincides with a successful test of prior lows, a double bottom (p. 52). Weaker or bearish if penetration is under 50% (see on-neck, in-neck, thrusting below).
- **Codable for our intraday ETF bot:** Yes, with a relaxed gap rule.
  - Bar t-1: `close < open`, `body >= 0.6 * range`, `body >= 1.0 * avg_body`, `prior_down(t-1)`.
  - Bar t: `close > open`; `close[t] > close[t-1] + 0.5 * body[t-1]` (strict; Nison allows less latitude here); `close[t] < open[t-1]` (else engulfing); `body[t] >= 0.6 * range[t]`.
  - 5-minute gap relaxation: replace "opens below day 1's low" with **`low[t] < low[t-1]`** (makes a new low, then reverses) **and** `open[t] <= close[t-1]`. Strict-gap variant for the session's first bar.
  - Entry long at the close of bar t. Stop: `low[t] - 1 tick`. Alternative exit per Nison: a long black bar closing below the pattern low. Trailing exit.
  - Strength flags: `low[t]` takes out the session low, prior-day low or opening-range low and recovers; `RVOL[t] >= 1.5`; bar t is shaven-bottom.
- **Discretionary parts:** "Sharply lower" open, and whether a support level is "major". Intraday, the gap psychology is weaker, as with the dark-cloud cover.

### On-neck pattern (bearish, continuation, 2 candles)
- **Shape rules (Nison):** The same basic form as the piercing pattern in a decline: a black candle, then a white candle opening below its low. The white candle is **usually small** and closes **near the low of the previous session** (pp. 49-50, Exhibit 4.30 not visible).
- **What it signals:** A bearish continuation; the bounce failed to penetrate.
- **Confirmation he asks for:** Price moving under the white candle's low.
- **Entry, stop and exit guidance he gives:** **Sell as prices move under the white candlestick's low** (p. 50).
- **What makes it stronger or weaker:** Not detailed. He says it isn't important to memorise the three variants; just remember that under 50% penetration is not a bottom signal (p. 50).
- **Codable for our intraday ETF bot:** Partly.
  - Bar t-1: long black, `prior_down`.
  - Bar t: white, `body[t] <= 0.5 * avg_body`, `low[t] < low[t-1]` (relaxed gap), `|close[t] - low[t-1]| <= 0.1 * body[t-1]`.
  - Entry: sell-stop at `low[t] - 1 tick`, valid for 3 bars. Draft stop: `high[t] + 1 tick`, or `open[t-1]` for a wider stop.
  - 5-minute caveat: with `open[t] ≈ close[t-1] ≈ low[t-1]`, the shape degenerates into "a small white bar after a black bar". Require the new-low rule to keep it meaningful.
- **Discretionary parts:** The exact closing tolerance came from a drawing I couldn't see.

### In-neck pattern (bearish, continuation, 2 candles)
- **Shape rules (Nison):** Like on-neck, but the (small) white candle closes **slightly into** the prior black body (pp. 49-50; Exhibit 4.31 not visible).
- **What it signals:** A bearish continuation.
- **Confirmation he asks for:** A break below the white candle's low.
- **Entry, stop and exit guidance he gives:** Sell on a move under the white candle's low (p. 50).
- **What makes it stronger or weaker:** Not given.
- **Codable for our intraday ETF bot:** Partly. As for on-neck, but `close[t-1] < close[t] <= close[t-1] + 0.15 * body[t-1]`, with the same entry and stop.
- **Discretionary parts:** "Slightly into" is unquantified; the 15% figure is my assumption.

### Thrusting pattern (either, continuation, 2 candles)
- **Shape rules (Nison):** Like the piercing pattern, but a **longer white** candle that closes well into the black body yet **not above its midpoint** (pp. 49-50; Exhibit 4.32 not visible).
- **What it signals:** Bearish in a declining market. Considered **bullish** within a rising market, or if it occurs **twice within several days** (p. 50).
- **Confirmation he asks for:** In a decline, a break below the white candle's low.
- **Entry, stop and exit guidance he gives:** Sell on a move under the white candle's low (bearish case, p. 50).
- **What makes it stronger or weaker:** Its meaning flips with the prevailing trend, and a repeat occurrence makes it bullish.
- **Codable for our intraday ETF bot:** Partly.
  - Bar t-1: long black. Bar t: white, `body[t] >= 0.6 * avg_body`, `low[t] < low[t-1]`, `close[t-1] + 0.15 * body[t-1] < close[t] <= close[t-1] + 0.5 * body[t-1]`.
  - Bearish case: `major_trend` down; sell-stop below `low[t]`; stop above `high[t]`.
  - Bullish case: `major_trend` up (a pullback inside an uptrend), or a second thrusting pattern within N = 24 bars; buy-stop above `high[t]`, stop below `low[t]`.
- **Discretionary parts:** The trend-dependent flip and "within several days" (scaled intraday as an N-bar window) are judgment calls.

## Ideas for strategies
1. **Trend-aligned hammer/hanging-man pullback system.** With the 60-minute trend up (close > 60-minute EMA20, or price above VWAP), buy 5-minute hammers that follow a ≥6-bar pullback, need white confirmation (`close[t+1] > close[t]`), and put the stop below the hammer low. Mirror for shorts: confirmed hanging men after a counter-rally in a 60-minute downtrend. Size for $100 risk, trail 2 * ATR, flat by close. Compare `shadow_mult` 1.5, 2.0 and 3.0, and confirmation on vs off.
2. **Dark-cloud cover / piercing as failed-breakout trades at key levels.** Require bar t to take out a reference level (prior-day high/low, the 30-minute opening-range high/low, or the session high/low) and close back through the midpoint of bar t-1's body. Stop just beyond bar t's extreme (Nison's dark-cloud stop). Test `pen` 0.3, 0.5 and 0.7, and level vs no level, to quantify his "coincides with resistance" point.
3. **Engulfing vs Western reversal bar.** Over the same universe, compare (a) engulfing patterns (no new extreme required) with (b) Western key-reversal bars (new N-bar extreme and a close beyond the prior close). Nison claims engulfing signals are earlier and at least as reliable. Add filters: extension ≥ 2 * ATR over 12 bars, RVOL ≥ 1.5, and engulfing two or more bodies. Stop beyond the pattern extreme, trailing exit.
4. **Failed-bounce continuation (on-neck, in-neck, thrusting).** In a 5-minute downtrend that agrees with the 60-minute trend, after a long black bar followed by a white bar making a new low and closing below the black bar's body midpoint, sell a break of the white bar's low. Stop above the white bar's high; trail. Compare with piercing patterns (close above the midpoint) taken long, to test the 50% line as a regime separator.
