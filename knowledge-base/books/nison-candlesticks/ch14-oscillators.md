# Chapter 14: Candlesticks with Oscillators

Source: Nison (1991), pp. 227-239 (extracted text lines 5745-6165). Epigraph: "Let every bird sing its own note." Exhibits 14.1-14.9 (copper, wheat, DJIA, S&P, British pound, gold, heating oil) are charts. Only fragments survived extraction, such as the final readings K=63.41 and D=41.80 on Exh. 14.7. Indicator values quoted below come from Nison's text, not from the charts. (The chapter itself is not numbered in the extracted text. MACD was covered at the end of Ch. 13.)

- Candle patterns are subjective, while oscillators are mathematical and objective. Each covers the other's weaknesses (p. 227).
- Oscillators have three uses (pp. 227-228):
  - **Divergence:** a new price high without a new oscillator high is bearish (negative divergence); a new low without a new oscillator low is bullish (positive divergence).
  - **Overbought/oversold:** mainly useful in **sideways** markets. After a breakout from a congestion band the oscillator can stay overbought while price keeps rising.
  - **Momentum:** velocity should increase as a trend develops. Flattening is an early warning.
- **Trend rule (p. 228):** Act on oscillator signals in the dominant trend's direction. A bullish signal means buy if the major trend is up, but only **cover shorts** if it is down. Don't short on a bearish signal unless the prevailing trend is down. Otherwise use it to **liquidate longs**.
- Candles often give the signal **earlier** than oscillator-only rules (the RSI two-step rule example, p. 230). Oscillators help **filter** candle signals such as doji that would otherwise mislead (p. 230).
- A weak or "variation" pattern can still be trusted when oscillators strongly agree (British pound morning star, p. 236).
- Candles work poorly where many sessions are tiny bodies or doji and where overnight gaps distort the open, as in currency futures (p. 235). His note 2 (p. 239) mentions drawing separate Tokyo-session and US-session candles. Relevant for us: build signals from regular-session bars, and treat the overnight gap separately.

### Oscillator trend-direction rule (either, rule)
- **Rules (Nison):** See the trend rule above (p. 228).
- **What it signals:** Whether to use an oscillator signal to open a position or only to close one.
- **Confirmation he asks for:** Not applicable.
- **Entry, stop and exit guidance he gives:** Counter-trend oscillator signals are **exit** signals only.
- **Codable for our intraday ETF bot:** Yes.
  - Define the major trend: 5-min `EMA(65)` slope plus price position, or the daily trend (prior close vs 20-day SMA).
  - Route every bullish oscillator+candle signal to: open long if trend is up; close shorts if trend is down. Mirror for bearish signals.
- **Discretionary parts:** Defining the "major" trend.

### RSI positive divergence + bullish engulfing (bullish, combination)
- **Rules (Nison):** The RSI (Wilder) uses closes only: `RSI = 100 − 100/(1 + RS)`, where RS = average up-close gain / average down-close loss over N. His formula text as printed is garbled. 9 and 14 periods are popular. Overbought is above 70 (or 80), oversold below 30 (or 20). Divergences mean more when they occur in the OB/OS zones (pp. 228-229).
  - Example (copper, Exh. 14.1, p. 229): the RSI was 28 at the Jan 24 low. On Jan 31 price made a new low but the RSI was 39 (positive divergence). That day's white candle engulfed the prior black candle (bullish engulfing).
- **What it signals:** Selling pressure is exhausted. Bottom.
- **Confirmation he asks for:** The two together: divergence plus the candle.
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Yes.
  - Indicator: `RSI(14)` on 5-min closes (also test 9).
  - Conditions: the current swing low is lower than the prior swing low (within `div_lookback = 40` bars, swings separated by ≥ 5 bars); RSI at the current low ≥ RSI at the prior low + `div_min = 5`; the prior-low RSI was ≤ 30 (or ≤ 35 on 5-min data, since extremes are rarer there); the current bar or the next bar is a bullish engulfing (white body covers the prior black body).
  - Entry: at the close of the engulfing bar.
  - Stop: below the new swing low − `0.1 × ATR(14)`.
  - Exit: trail by `1.0 × ATR`, or exit on a bearish candle with RSI > 70.
  - Only open longs if the trend filter allows. Otherwise use the signal to cover shorts.
- **Discretionary parts:** Swing point selection for the divergence.

### RSI negative divergence + bearish candles (doji star, hanging man, shooting star, harami) (bearish, combination)
- **Rules (Nison):**
  - Copper (Exh. 14.1, p. 229): a doji star, then a near-hanging-man line (shadow not quite long enough), while new price peaks came with lower RSI. A further new high with a still-declining RSI led to a pullback to support.
  - DJIA (Exh. 14.3, pp. 230-232): a shooting star and doji at A, then a lateral range. New highs at B, 100 points higher, came with the RSI no higher, and a harami formed. Higher highs at C came with a clearly lower RSI, alongside a shooting star, doji and hanging man.
- **What it signals:** Internal weakness despite new highs. A top or consolidation.
- **Confirmation he asks for:** The divergence confirms the candle warning. He uses RSI to filter doji, which "can sometimes mislead you".
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Yes. Mirror the bullish rule:
  - Divergence: a higher swing high with RSI ≥ 5 points lower; the prior high's RSI ≥ 70 (or 65).
  - Trigger: a doji (`|C−O| ≤ 0.1 × range`), shooting star (upper shadow ≥ 2 × body, lower shadow ≤ 0.25 × range), harami after a long white bar, or hanging man with a lower next close.
  - Short only if the trend is down or flat. Otherwise exit longs.
  - Stop: above the swing high + `0.1 × ATR`.
- **Discretionary parts:** Accepting "near" patterns, as he did with the imperfect hanging man.

### Piercing pattern + RSI divergence + RSI trendline; candle earlier than the RSI two-step rule (bullish, combination)
- **Rules (Nison):** Wheat (Exh. 14.2, p. 230): a decline that began with a bearish engulfing pattern ended at a **piercing pattern**, reinforced by a positive RSI divergence, and an RSI uptrend line held despite new price lows. Some technicians demand a two-step RSI buy: (1) positive divergence, then (2) RSI exceeds its intervening peak. The bullish engulfing plus divergence gave the signal several days before step 2.
- **What it signals:** Bottom, earlier than oscillator-only rules would say.
- **Confirmation he asks for:** Divergence. Optionally the RSI trendline holding.
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Yes. Test three entry timings on the same divergence events:
  - (a) Candle entry: a piercing pattern (prior black body ≥ `1.0 × ATR`; current white close > midpoint of the prior body and < prior open; open ≤ prior close) or an engulfing pattern at the divergence low.
  - (b) Two-step RSI entry: RSI crosses above its peak between the two lows.
  - (c) Both: candle entry, add on step 2.
  - Stop: below the low.
- **Discretionary parts:** RSI trendlines.

### Stochastics: oversold + positive divergence + %K/%D cross, with candles (either, combination)
- **Rules (Nison):** Formulas (pp. 232-233):
  - Fast %K = 100 × (C − LowestLow_N)/(HighestHigh_N − LowestLow_N). Common N per the text: 9, 14 and 21; it is printed "Nineteen, fourteen, and twenty-one", likely an OCR error for nine.
  - Slow %K = 3-period average of fast %K. %D = 3-period average of slow %K. Most use slow %K and %D.
  - Strict buy rule: %D ≤ 25 (oversold), plus a positive divergence, plus slow %K crossing above %D. The sell is the mirror. Crossovers mean more from oversold (< 25) or overbought levels.
  - Examples:
    - DJIA (Exh. 14.4, p. 233): a **doji after a long white candle** made new highs while stochastics did not.
    - Copper weekly (Exh. 14.5, pp. 233-235): hammer B undercut hammer A's low but had a higher stochastic, and %K crossed above %D from below 25.
    - S&P (Exh. 14.6, p. 235): a **dark-cloud cover** at new highs with a stochastic divergence, then a bearish %K/%D cross confirming the downleg.
    - British pound (Exh. 14.7, p. 236): an imperfect morning star (third candle did not push well into the first body) was made credible by the divergence and the bullish cross.
- **What it signals:** A turn where the oscillator, divergence and candle line up.
- **Confirmation he asks for:** The %K/%D crossover after the candle and divergence.
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Yes.
  - Indicator: `Stoch(14,3,3)` slow on 5-min bars.
  - Long when all hold within a window of `w = 5` bars: a bullish candle (hammer, bullish engulfing, piercing, morning star allowing a weak third bar, or harami) at a swing low; a lower low than the prior swing low with a higher slow %K; %D ≤ 25 at either low; slow %K crosses above %D.
  - Entry: on the cross bar's close.
  - Stop: below the swing low − `0.1 × ATR`.
  - Short: mirror with doji-after-long-white, dark cloud, bearish engulfing or shooting star, and %D ≥ 75.
- **Discretionary parts:** How "imperfect" a pattern may be before it is rejected. He weighs the other evidence.

### Momentum divergence / zero cross + candle (either, combination)
- **Rules (Nison):** Momentum = close − close N periods ago (he uses 10) (pp. 236-237). It should expand as a trend progresses. Flattening means deceleration. Crossing below zero is bearish and above zero is bullish. Momentum tends to peak before price. Gold (Exh. 14.8, p. 237): a **long-legged doji** made new highs with momentum below its prior peak, and momentum then crossed below zero in early February.
- **What it signals:** A top, warning first and then confirmed by the zero cross.
- **Confirmation he asks for:** Momentum below zero after the candle warning.
- **Entry, stop and exit guidance he gives:** The doji is "a warning for the longs to be careful", i.e. defensive action.
- **Codable for our intraday ETF bot:** Yes.
  - Indicator: `MOM(10)` on 5-min closes, normalised by ATR.
  - Warning (tighten long stops): at a higher price high, a doji or long-legged doji (body ≤ 0.1 × range, both shadows ≥ 0.3 × range) with MOM below its value at the prior swing high.
  - Short entry: only when MOM subsequently closes below 0 while price is below the doji's low. Stop above the doji high.
- **Discretionary parts:** Which prior peak to compare against.

### Momentum overbought/oversold bands + reversal candles (either, combination)
- **Rules (Nison):** Heating oil (Exh. 14.9, p. 238): about +200 points (close 2 cents above the close 10 days earlier) marked overbought, and about −400 marked oversold. These levels were specific to that market. At overbought readings an **evening star** and a **harami cross** marked tops, and later another evening star. At oversold readings **hammers** marked lows. At such extremes he expects "sideways action or rallies" rather than further extension, i.e. a pause, not necessarily a reversal.
- **What it signals:** Extension that should be relieved by a pullback or sideways action.
- **Confirmation he asks for:** A bearish (bullish) candle at the overbought (oversold) reading increases the odds.
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Yes.
  - Indicator: `z = MOM(10)/ATR(14)` on 5-min bars.
  - Thresholds: per symbol, `z_hi` = 90th and `z_lo` = 10th percentile over the last 20 sessions. Note his were asymmetric.
  - Signals: at `z ≥ z_hi`, an evening star (long white; small body; black bar closing below the first body's midpoint), harami cross or shooting star means exit longs, or short if the trend is down. At `z ≤ z_lo`, a hammer means cover shorts, or go long if the trend is up.
  - Mean-reversion target for counter-trend use: the 20-bar SMA. Stop beyond the pattern extreme.
- **Discretionary parts:** Reading the market-specific bands.

## Ideas for strategies
1. **Divergence + candle, trend-routed.** RSI(14) or Stoch(14,3,3) divergence on 5-min swings, triggered by an engulfing, piercing/dark cloud, hammer/shooting star or doji-star bar. With the trend, open a position. Against the trend, only close the opposite position. Stop beyond the swing extreme, trail 1 ATR. Report the with-trend and counter-trend subsets separately.
2. **Candle-first vs oscillator-first timing.** On identical divergence events, compare (a) entry at the candle close, (b) entry on the RSI two-step confirmation or %K/%D cross, and (c) candle entry with an add on confirmation. Measure expectancy and R-multiple. This tests Nison's claim that candles signal earlier.
3. **Overbought/oversold exit overlay.** For open trades, exit or tighten on an opposing reversal candle when RSI > 70 / < 30 or MOM z-score is in its 90th/10th percentile. Compare with a plain ATR trailing stop.
4. **Imperfect-pattern rescue.** Allow "variation" morning/evening stars and near-hammers only when a stochastic divergence plus a cross confirms them. Compare the hit rate against strict patterns without confirmation.
