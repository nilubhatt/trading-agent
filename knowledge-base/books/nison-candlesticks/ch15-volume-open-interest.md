# Chapter 15: Candlesticks with Volume and Open Interest

Source: Nison (1991), pp. 241-251 (extracted text lines 6166-6400). Epigraph: "A single arrow is easily broken, but not ten in a bundle." Exhibits 15.1-15.7 (bonds, Eurodollars, silver, cocoa hourly, crude hourly, cotton, sugar) are charts. The volume and open-interest panels did not survive extraction, so every volume figure below is one Nison quotes in his text.

- Volume measures the force behind a move. Rising volume with a trend argues for continuation. Declining volume as a trend proceeds argues against it (p. 241).
- **A light-volume test of support is bullish. A light-volume test of a prior high is bearish** (p. 241). This is the chapter's most reusable rule.
- In 1991 futures volume was reported a day late, so he used **tick volume** (number of trades per intraday bar) as a timely proxy on hourly charts (pp. 245-246). For us, real-time 1-minute ETF share volume is available, so this limitation disappears. Intraday volume does, however, have a strong time-of-day pattern (heavy at the open and close, light at midday), so it must be normalised by time of day.
- Two other indicators covered: on-balance volume (OBV) (pp. 244-245) and open interest (OI) (pp. 248-251).
- **Open interest does not exist for ETF shares.** The OI section is summarised for completeness only.

### Light-volume retest of a high + small bodies / harami / rickshaw man → double top (bearish, combination)
- **Rules (Nison):** Bonds, June 1990 (Exh. 15.1, pp. 242-243).
  - Mar 22: price reached the Feb highs near 94 on 504,000 contracts. Following sessions were small white bodies on low volume (a lack of bullish fervour), and price then fell two points.
  - Apr 4: a tall white candle came on only 300,000 contracts, less than the long black candles of Mar 29-30, so the rally was suspect. The next day's small body made a **harami**, also a variation of a hanging man.
  - The following day a final push to 94 made a **rickshaw man** (long-legged doji) on 379,000 contracts, lighter than the 504,000 at the first high. Light volume at the old high raised the odds of a double top.
  - Confirmation: a move under the intervening Mar 30 low. Measured target 90 (the height of the top projected down).
- **What it signals:** Buying power is drained. Double top.
- **Confirmation he asks for:** A break of the low between the two peaks.
- **Entry, stop and exit guidance he gives:** Measured target = double-top height projected below the confirmation low. No stop is given.
- **Codable for our intraday ETF bot:** Yes.
  - Volume: `rvol = volume / avg_volume_same_time_of_day(20 sessions)` for each 5-min bar.
  - First peak: swing high H1. Retest: a later bar's high within `0.15 × ATR(14)` of H1 (or a marginal new high ≤ `0.3 × ATR` above it), at least 6 bars later.
  - Conditions: the retest bar or retest cluster has `rvol ≤ 0.7 ×` the rvol at H1; a bearish candle forms at the retest (doji/rickshaw man, harami, shooting star, hanging man, bearish engulfing).
  - Entry (strict, Nison's): on a close below the intervening low. Aggressive variant: at the candle close.
  - Stop: above `max(H1, retest high) + 0.1 × ATR`.
  - Target 1: measured move `L − (H − L)`. Then trail.
  - Extra filter: a tall white bar into the retest on lower rvol than the preceding black bars counts as "suspect rally" evidence.
- **Discretionary parts:** What counts as "relatively light". He compares against specific earlier sessions, not a formula.

### Doji pair + tweezers bottom with shrinking volume (bullish, combination)
- **Rules (Nison):** Bonds (Exh. 15.1, p. 243): a doji on Apr 27 on 448,000 contracts, then three days later a second doji at the same low (a tweezers bottom) on 234,000, roughly half. Doji are usually stronger reversal signs in uptrends, but with confirmation they count at bottoms too. Light volume on the support test is bullish.
- **What it signals:** Selling force is exhausted. Bottom.
- **Confirmation he asks for:** For doji at bottoms, verification. Here that was the second doji, the tweezers and the low volume.
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Yes.
  - Setup: two doji bars (`|C−O| ≤ 0.1 × range`), 2-6 bars apart, with lows within `0.1 × ATR` of each other, after a decline (close < EMA(20) and a 20-bar low made within the last 10 bars).
  - Volume: the second doji's `rvol ≤ 0.6 ×` the first's.
  - Entry: on the next bar closing above the higher of the two doji highs.
  - Stop: below the tweezers low − `0.1 × ATR`.
- **Discretionary parts:** None major. Doji tolerance is the main parameter.

### High-volume bullish engulfing + light-volume retest (hammer-like) = base (bullish, combination)
- **Rules (Nison):** Eurodollars (Exh. 15.2, p. 243): the white candle of a bullish engulfing pattern had the **largest volume in months**, proving the bulls' conviction. A later light-volume retest of those lows by a hammer-like candle confirmed a solid base.
- **What it signals:** Strong demand on the reversal, then exhausted supply on the retest.
- **Confirmation he asks for:** The light-volume retest.
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Yes.
  - Stage 1: a bullish engulfing bar (body-based) with `rvol ≥ 2.0` (or the highest rvol in the last 60 bars).
  - Stage 2: within 30 bars, price retests to within `0.25 × ATR` of the engulfing low, with a hammer or bullish candle at `rvol ≤ 0.8`.
  - Entry: at the stage-2 candle close.
  - Stop: below `min(engulfing low, retest low) − 0.1 × ATR`.
  - A simpler test is stage 1 alone (volume-confirmed engulfing, `rvol ≥ 1.5`) vs engulfing with no volume filter.
- **Discretionary parts:** "Largest volume in months" is relative. Use a lookback percentile.

### OBV accumulation + harami turning the trend lateral + hammer at a new low (bullish, combination)
- **Rules (Nison):** OBV adds the day's volume on up closes and subtracts it on down closes; unchanged days are ignored (Glossary B) (p. 244). OBV should move with the price trend. In a sideways range, rising OBV means accumulation (bullish, especially at low prices) and falling OBV means distribution (bearish, especially at high prices).
  - Silver (Exh. 15.3, p. 245): a heavy sell-off followed by a small body = **harami**, turning the downtrend lateral. OBV rose during the range. A new low on Jun 25 failed to hold and formed a **hammer**, with OBV showing positive divergence.
- **What it signals:** A near-term bottom.
- **Confirmation he asks for:** The failed new low (a spring) plus the hammer plus the OBV divergence.
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Yes.
  - Indicator: OBV from 1-min bars aggregated to 5-min.
  - Setup: a long black bar (body ≥ `1.5 × ATR`) followed by a harami, then a range of ≥ 8 bars (range height ≤ `2 × ATR`). OBV slope over the range > 0, via linear regression on OBV normalised by the 20-session average volume.
  - Trigger: a bar undercuts the range low, then closes back inside as a hammer.
  - Entry: at the close. Stop: below the hammer low.
  - Target: the range high, then trail.
- **Discretionary parts:** Range boundaries.

### Tick-volume (intraday volume) confirmation of hourly candles (either, combination)
- **Rules (Nison):**
  - Cocoa hourly (Exh. 15.4, pp. 246-247):
    - After an hourly hammer, the rally came on **declining** tick volume with short white bodies, showing a lack of conviction.
    - A sharp break followed, with a long black hour and then a doji (a **harami cross**). A white bar then engulfed **two** prior black bodies (an extra-strong bullish engulfing) and also formed a tweezers bottom.
    - The next rally came with **expanding** tick volume and taller white bodies.
    - A shooting star at resistance ($1,340) paused it. A window above that resistance confirmed the bulls.
  - Crude hourly (Exh. 15.5, pp. 247-248): three successive tests of the low on declining tick volume (324, then 262, then 249 trades); the third made a marginal new low and became an hourly hammer. A spring like this targets a retest of the recent high ($17.24).
- **What it signals:** Rallies on falling volume with small bodies are weak. Rallies on rising volume with growing bodies are strong. Repeated lows on falling volume mean selling is drying up.
- **Confirmation he asks for:** Volume behaviour plus body size together. A window through resistance.
- **Entry, stop and exit guidance he gives:** After a spring, target a retest of the range high. No stop is given.
- **Codable for our intraday ETF bot:** Yes. This is directly intraday.
  - Volume-trend filter for longs: over the last 5 bars, a positive slope of rvol *and* of white body size (bars > 0 only) = healthy. A negative rvol slope with average body < `0.3 × ATR` = weak (avoid new longs, tighten stops).
  - Declining-volume retest bottom: ≥ 3 tests of a low (within `0.15 × ATR`, each ≥ 3 bars apart) with strictly decreasing rvol; the last test makes a hammer (a marginal new low is allowed). Long at the close. Stop below the hammer low. Target the high between the tests, then trail.
  - Multi-body engulfing: a white body covering the bodies of the previous **two** black bars counts as stronger. Test a higher weight or larger size.
- **Discretionary parts:** "Tall" vs "short" bodies.

### Open interest — not applicable to ETF shares (either, technique)
- **Rules (Nison):** (pp. 248-251)
  - Rising OI confirms the current trend: in a rally, new longs are the more aggressive side; in a decline, new shorts are.
  - Falling OI during a trend means old positions are leaving, so the move is short covering or liquidation and lacks fuel (his garden-hose analogy).
  - Examples:
    - Bonds: a rally on declining OI stalled at a rickshaw man. OI rose with the decline, then levelled off at the two doji.
    - Cotton (Exh. 15.6): a June rally on declining OI ended with a shooting star, and four sessions erased a month's gains.
    - Sugar (Exh. 15.7): unusually high OI at new highs meant many new longs with stops stacked underneath. Doji gave a warning, then a stop cascade followed. Trapped longs then sold the next rally to $0.15.
- **What it signals:** Fuel (or the lack of it) behind a trend. Stop-cascade risk at crowded highs.
- **Confirmation he asks for:** Candle reversal signals at the turn.
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** No. There is no OI for ETF shares, and ETF options OI is daily and not part of this book's method.
  - Loose analogue ("trapped longs sell rallies"): after a sharp break below a range where heavy volume traded, expect selling on the first rally back into that range. This could be coded as resistance at the prior range's volume-weighted price, but it is our inference, not Nison's rule.
- **Discretionary parts:** All.

## Ideas for strategies
1. **Volume-confirmed engulfing.** Body-based bullish/bearish engulfing on 5-min bars, taken only when the engulfing bar's time-of-day-normalised rvol is ≥ 1.5 (test 1.2/1.5/2.0). Stop beyond the two-bar extreme. Trail 1 ATR. Compare with no volume filter.
2. **Low-volume retest reversal.** At a retest of the session high/low or the prior swing extreme, fade the level only if the retest bar's rvol is ≤ 0.7× the original extreme's and a reversal candle (doji, hammer/shooting star, harami, engulfing) prints. Strict entry on a break of the intervening swing. Measured-move first target.
3. **Drying-up lows.** Three or more tests of a low on successively lower rvol, the last forming a hammer. Go long with the stop under the hammer and target the intervening high. Mirror for highs.
4. **Rally-health stop overlay.** While long, if the last 5 bars show falling rvol and shrinking white bodies (Nison's weak-rally signature), tighten the trailing stop to the prior bar's low. Measure the effect on giveback.
