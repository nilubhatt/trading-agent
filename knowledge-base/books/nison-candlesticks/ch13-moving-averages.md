# Chapter 13: Candlesticks with Moving Averages

Source: Nison (1991), pp. 215-225 (extracted text lines 5505-5745). Epigraph: "Ten men, ten tastes." Exhibits 13.1-13.8 (soybeans, crude, sugar, copper, Deutschemark, bonds, coffee) are charts. Only their captions and scattered labels survived extraction, so the bar-level details below come from Nison's descriptions.

- A moving average (MA) is a **lagging, trend-following** tool. It works best in trending markets and identifies a trend only after it has turned (p. 215). Candles, by contrast, often give early reversal signals, so the two complement each other.
- Definitions (pp. 215-217):
  - Simple MA: equal weights.
  - Weighted MA: usually front-loaded.
  - Exponential MA (EMA): includes all past prices with exponentially decaying weights.
  - MACD: EMA(12) − EMA(26), plus a 9-period EMA of that difference.
  - Shorter MAs hug price but whipsaw more. Longer MAs smooth more but react late.
- Popular lengths (p. 216): 4, 9 and 18 days for short-term traders; 13, 26 and 40 weeks for position traders (13 and 40 weeks are popular in Japan). Nison's own favourite broad MA is the **65-day**, which he says has worked well across futures (p. 218). He stresses that no MA is optimal for long and that what matters is how the MA is combined with candles (p. 218).
- Five uses he lists (p. 217): (1) price vs MA as a trend gauge; (2) the MA as support/resistance (a close above it is bullish, a close below it bearish); (3) percentage envelopes around the MA as support/resistance; (4) the MA's slope, where a flattening after a long rise can be bearish; (5) dual-MA systems.
- Dual MAs (pp. 220-223):
  - The short-minus-long difference works as an overbought/oversold oscillator and as a divergence tool.
  - A short MA crossing above a long MA is a **golden cross** (bullish). Crossing below is a **dead cross** (bearish). His example pair is the 3-day and 9-day MA.
- **Overbought markets should usually not be shorted.** Overbought readings are for longs to get defensive. Likewise, oversold readings are for shorts to protect themselves, not for new longs (pp. 221-222).

### MA as trend filter (either, rule)
- **Rules (Nison):** Price above the 65-day MA = intermediate-term uptrend. Price above the 40-week MA = longer-term uptrend (p. 217).
- **What it signals:** The trend direction in which to favour candle signals.
- **Confirmation he asks for:** None stated.
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Yes. Trend filter: `close_5m > EMA(65)` on 5-min bars = intraday uptrend (65 bars ≈ 5.4 hours, close to a session). Optional higher-degree filter: price vs the daily 20- or 65-day SMA from the prior close. Only take longs when both agree, or at least when the 5-min filter agrees.
- **Discretionary parts:** The length choice. He admits it is preference, not optimisation.

### MA support + bullish candle (bullish, combination)
- **Rules (Nison):** The 65-day MA held as support three times, each with a bullish candle: a bullish engulfing pattern, then a hammer plus harami, then a hammer-like line (soybeans, Exh. 13.1, p. 218). In sugar, a test of the 65-day MA support was confirmed by a hammer, and a retest days later formed a tweezers bottom (Exh. 13.3, p. 219).
- **What it signals:** The MA is holding as support. The uptrend resumes.
- **Confirmation he asks for:** The candle signal at the MA, and a successful retest (the tweezers).
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Yes.
  - Setup: in an uptrend, defined as `EMA(65)` slope > 0 over the last 10 bars and price above it for ≥ 70% of the last 30 bars.
  - Touch: the bar's low is ≤ `EMA(65) + 0.2 × ATR(14)` and its close is ≥ `EMA(65) − 0.1 × ATR`.
  - Trigger: the bar forms a hammer, bullish engulfing, bullish harami or tweezers bottom (two lows within `0.05 × ATR` of each other within 5 bars).
  - Entry: at the close.
  - Stop: `min(pattern low, EMA(65)) − 0.15 × ATR`.
  - Exit: trail below the prior 3-bar low, or exit on a 5-min close below EMA(65).
  - Variants to test: EMA(20), EMA(65), and VWAP as the "MA".
- **Discretionary parts:** "Hammer-like" lines that don't fully qualify, and judging a valid uptrend.

### MA resistance after a break + bearish candle (bearish, combination)
- **Rules (Nison):** In crude oil (Exh. 13.2, pp. 218-219), price broke below the 65-day MA in early March, so the MA became resistance. On April 2-3 a **dark-cloud cover** failed right at the MA, and that dark cloud was also within 7 ticks of a 50% retracement of the prior decline. Three factors lined up.
- **What it signals:** The rally has failed at resistance. The downtrend resumes.
- **Confirmation he asks for:** The confluence itself: MA resistance, a candle reversal and a retracement level.
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Yes.
  - Setup: price closed below `EMA(65)` at least `k_break = 6` bars ago and has stayed below since.
  - Trigger: a rally bar's high comes within `0.2 × ATR` of the EMA, or pokes above it but closes below it, and forms a dark-cloud cover (prior long white bar; current bar black, closing below the prior body midpoint; the open must be ≥ the prior close, since 5-min gaps are rare), a bearish engulfing or a shooting star.
  - Bonus filter: the MA is within `0.25 × ATR` of the 50% retracement of the last down swing.
  - Stop: `max(pattern high, EMA) + 0.15 × ATR`.
- **Discretionary parts:** How many tests the MA can take before it stops working.

### Close vs 5-day MA overbought/oversold + candle (either, combination)
- **Rules (Nison):** The oscillator is close minus the 5-day MA. In copper, readings of about +4 cents (400 points) marked vulnerability, *especially* with bearish candle confirmation: harami, harami, doji and harami at four overbought peaks (Exh. 13.4, p. 221). Overbought conditions resolved either sideways (2 of the 4) or by a sell-off (2 of the 4). **Do not short merely because it is overbought.** Longs should use it to take defensive measures. The reverse applies when oversold (pp. 221-222).
- **What it signals:** An extended short-term move that is vulnerable to a pause or pullback.
- **Confirmation he asks for:** A reversal candle (harami, doji) at the extreme reading.
- **Entry, stop and exit guidance he gives:** Use it to protect existing positions, not to initiate counter-trend trades.
- **Codable for our intraday ETF bot:** Yes, best as an exit rule.
  - Oscillator: `ext = (close − SMA(close, 5)) / ATR(14)` on 5-min bars.
  - Overbought: `ext ≥ ext_hi`, with the default being the 95th percentile of `ext` over the last 20 sessions, or a fixed 1.5. The level must be calibrated per symbol, since Nison used a market-specific value.
  - Exit long, or tighten the trailing stop to the bar's low, when `ext ≥ ext_hi` and a harami, doji (`|close − open| ≤ 0.1 × range`) or shooting star forms. Mirror this for shorts.
  - Separately, block **new** counter-trend entries when `ext` is extreme and against the entry.
- **Discretionary parts:** Picking the overbought threshold. He read it off the chart for copper.

### Golden cross / dead cross + candle (either, combination)
- **Rules (Nison):** A short MA crossing above a long MA is bullish (golden cross; e.g. 3-day over 9-day). The reverse is a dead cross (p. 221). Examples:
  - Deutschemark (Exh. 13.5, p. 222): a golden cross occurred together with a **fry pan bottom** that was confirmed by an upside window. The window then acted as support, and the shorter MA acted as support during the rally. The chart shows 13- and 40-day MAs.
  - Crude (Exh. 13.6, p. 223): a golden cross was preceded a few days earlier by a bullish inverted hammer.
- **What it signals:** A trend change. Candles may give the earlier warning, and the cross gives the confirmation.
- **Confirmation he asks for:** A window confirms the fry pan. The cross confirms the earlier candle.
- **Entry, stop and exit guidance he gives:** None, other than noting that the short MA acted as support during the rally (a trailing reference).
- **Codable for our intraday ETF bot:** Yes.
  - Signal: on 5-min bars, `EMA(9)` crosses above `EMA(21)`. Test 3/9 SMA as in his example, and 13/40 as in the chart.
  - Candle condition: a bullish reversal candle (hammer, inverted hammer confirmed by a higher next close, bullish engulfing, piercing, morning star) occurred within the last `lookback = 6` bars at or near the swing low.
  - Entry: on the cross bar's close.
  - Stop: below the swing low containing the candle signal.
  - Trail: exit on a 5-min close below the short EMA, or on a dead cross.
- **Discretionary parts:** The fry pan (rounding bottom) shape is hard to define and must be approximated, e.g. a low-volatility base followed by an upside window.

### MA-difference histogram: momentum divergence + candle (either, combination)
- **Rules (Nison):** The short-minus-long MA difference should widen as prices rise. If prices advance while the difference **narrows**, short-term momentum is fading. In crude (Exh. 13.6, pp. 222-223), a $0.50 rally was mirrored by a narrowing difference, and a **dark-cloud cover** then made the market vulnerable. Also, at point C, prices rallied but the histogram could not get back above zero (no new golden cross), and a dark cloud formed.
- **What it signals:** An exhausting rally (or decline).
- **Confirmation he asks for:** A bearish candle (dark cloud) at the divergence.
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Yes.
  - Indicator: `diff = EMA(5) − EMA(20)` on 5-min bars.
  - Bearish divergence: price makes a higher high than the last swing high (within 30 bars) while the `diff` peak is lower by ≥ `10%`.
  - Trigger: a dark cloud, bearish engulfing or shooting star at the higher high.
  - Variant: in a downtrend (`diff` < 0), a rally that fails to lift `diff` above 0, plus a bearish candle, gives a trend-continuation short.
  - Stop: above the pattern high + `0.1 × ATR`.
- **Discretionary parts:** Swing selection for the divergence.

### MACD crossover + candle (either, combination)
- **Rules (Nison):** MACD = EMA(12) − EMA(26), with a 9-period EMA of it. Exhibit 13.7's label shows exponential smoothing constants 0.15 and 0.075, roughly 12 and 26 periods. A sell signal occurs when the more volatile line crosses below the slower one.
  - Bonds (Exh. 13.7, p. 225): two **bearish engulfing** patterns were each corroborated by bearish MACD crossovers.
  - Coffee (Exh. 13.8, p. 225): an MACD bullish cross in early July hinted at a bottom. A first **morning star** was voided by a dark-cloud cover, a second morning star marked the low, and a hanging man caused only a temporary setback.
  - **Terminology warning:** Nison calls the *faster, more volatile* line the "signal line". Modern usage calls the slower 9-EMA the signal line. The trading logic is the same: fast line crossing slow line.
- **What it signals:** Momentum confirmation of a candle reversal.
- **Confirmation he asks for:** The MACD cross in the same direction as the candle pattern. He also shows that a later opposite candle (dark cloud) can void an earlier pattern.
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Yes.
  - Signal: on 5-min bars, `MACD(12,26,9)`. Bearish = bearish engulfing (body-based) and a MACD line cross below its signal line, both within `k = 3` bars of each other. Bullish = morning star or bullish engulfing plus a bullish cross.
  - Invalidation rule from the coffee example: if an opposite pattern (dark cloud or bearish engulfing) forms before entry, or within 3 bars after entry, cancel or exit.
  - Stop: beyond the pattern extreme.
  - On 5-min bars, consider faster settings (e.g. 6, 13, 5) as a second test.
- **Discretionary parts:** Judging which candle signal "voids" another.

## Ideas for strategies
1. **MA-touch reversal in trend.** In a 5-min EMA(65)-defined uptrend, buy hammer, bullish engulfing, harami or tweezers bars that touch the EMA (or VWAP). Stop below the pattern/EMA. Trail under 3-bar lows. Mirror for downtrends with dark cloud, bearish engulfing or shooting star at the EMA from below. Compare EMA(20), EMA(65) and VWAP.
2. **Triple confluence short/long.** Take the MA-resistance dark cloud only when the EMA is within 0.25 ATR of the 50% retracement of the last swing (Ch. 12). Measure the uplift vs the MA-only version.
3. **Overbought exit overlay.** For any long, tighten the trailing stop to the signal bar's low when `(close − SMA5)/ATR` is above its 95th percentile *and* a doji, harami or shooting star prints. Compare P&L with and without the overlay. Also test blocking counter-trend entries in that state.
4. **Candle-then-cross entries.** Enter on an EMA 9/21 golden (dead) cross only if a bullish (bearish) reversal candle appeared within the prior 6 bars at the swing extreme. Cancel if an opposite pattern appears first. Compare against the bare crossover system, which is the baseline whipsaw benchmark.
