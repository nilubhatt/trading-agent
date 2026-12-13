# Chapter 20: How I Have Used Candlesticks (with the Conclusion)

Source: Nison (1991), Ch. 20 pp. 281-286 (extracted text lines 7064-7205) and Conclusion pp. 287-288 (lines 7206-7249). Epigraphs: "A prudent man has more than one string to his bow" (Ch. 20); "Step after step the ladder is ascended" (Conclusion). Exhibits 20.1-20.5 (soybeans, coffee, crude hourly, corn, crude daily) are charts. Only labels such as "Resistance Zone", "Harami", "Hammer" and "and Spring" survived, so the trade descriptions below come entirely from his text. Nison's stop-placement theory (protective stops) is in **Ch. 11, "The importance of protective stops" (~p. 190)**, outside this part. Cross-check it there.

- These are five real trade recommendations made to Merrill Lynch over about one month (mid-1990 futures). They are short-term, keyed off daily and intraday charts. He says explicitly that he is **not** giving a rule set. He is showing how one trader blends candles into a method (p. 281). The rules below are therefore **our extraction** from his trades.
- In every trade, **Western analysis sets the trend, the level, the stop and the target. Candles decide *when*** to act, and when to change your mind.
  - Western tools used: head-and-shoulders neckline, trendlines, support/resistance and polarity, windows, springs, stochastics.
- **The major trend governs direction.** He refused to buy a bullish hammer in a bear market (p. 284). The Conclusion makes the same point: a bullish candle in a major bear market is not a buy (p. 287).
- **Every trade had a stop at a technical level and a target at a prior support/resistance or trendline,** stated at entry. Reward-to-risk in the four trades with full numbers ran roughly 2.1:1 to 4.6:1. A tight target means a proportionally tight stop (p. 286).
- **Opposing candle signals are reasons to exit early**, before target or stop (soybeans cover, p. 283). **Failure at short-term resistance → stop to breakeven** (crude, p. 286).
- He gives **no position-sizing or money-management formula.** Risk is managed purely through stop placement.

## The five trades

### Trade 1: Short the pullback to a broken head-and-shoulders neckline; cover on a bullish candle cluster (bearish, combination)
- **Rules (Nison):** Soybeans, Nov 1990, daily (Exh. 20.1, pp. 281-283).
  - Setup: the H&S neckline broke May 29, so the trend was down. Western theory expects a bounce back to the neckline before selling resumes.
  - He did **not** short into the strong white session of Jun 11 as price approached the neckline. He wanted proof the rally was failing. The next session's **small black real body** after the strong white candle was that hint, implying the white candle's strength wouldn't continue (a harami-like stall).
  - Entry: short Jun 13 at **$6.27**. Stop **$6.35**, above the neckline (8¢ risk). Target **$5.90** (earlier-in-year support; 37¢, ≈ 4.6R).
  - Exit: on Jun 18 the market "shouted" to cover. Four reasons:
    - A tall white candle engulfed the prior black body (**bullish engulfing**).
    - The open made a new low below the early-June lows, but price sprang back above them. This **spring** targeted a retest of the range top near $6.30.
    - The white candle was a **bullish belt hold** (opened on its low).
    - **Stochastic positive divergence** at the new low.
  - He covered the next session at **$6.12** (+15¢, ≈ 1.9R), short of the target.
- **What it signals:** Entry: the counter-trend rally is stalling at resistance. Exit: a confluence of bullish evidence means "not an environment to be short".
- **Confirmation he asks for:** A small opposite-colour body after the strong rally candle before shorting.
- **Entry, stop and exit guidance he gives:** As above. The stop is beyond the broken neckline, the target is prior support, and he exits early on an opposing candle cluster.
- **Codable for our intraday ETF bot:** Yes, generalised as "short the retest of broken support".
  - Broken level: a 5-min close below a support level `S` (prior session low, opening-range low, or a swing low touched ≥ 2 times) by ≥ `0.2 × ATR(14)`.
  - Retest: within 30 bars, price rallies to within `0.25 × ATR` of `S`.
  - Do not short on the bar that arrives as a long white body (body ≥ `0.7 × ATR`).
  - Trigger: the next bar has a small body (≤ `0.5 ×` the prior body) closing ≤ its open (black or doji), inside or below the prior body (harami/stall). Short on that bar's close, or on a break of its low.
  - Stop: `S + 0.25 × ATR`, or above the rally high, whichever is higher.
  - Target: next support (prior swing low or session low). Skip the trade if `(entry − target)/(stop − entry) < 2`.
  - Early-exit score: count bullish engulfing, bullish belt hold (white bar opening within `0.05 × range` of its low, body ≥ `0.6 × range`), spring (new low reclaimed by the close), and stochastic positive divergence. Cover when the score is ≥ 2.
- **Discretionary parts:** Recognising H&S necklines. Use simple horizontal levels instead.

### Trade 2: Polarity resistance + harami pause + failure at a down-window → short (bearish, combination)
- **Rules (Nison):** Coffee, Sept 1990, daily (Exh. 20.2, pp. 283-284).
  - Trend: down (lower highs, a falling resistance line). Support near $0.92 (late March, early May) broke on Jun 14 with a **long black candle**.
  - He did **not** short then because the market was too **oversold**. The next small body made a **harami**, meaning the decline was neutralised, so there was no rush: expect a range or a bounce.
  - The bounce stopped near $0.92 (old support now resistance: change of polarity). Jun 20 opened a **window** down, implying another leg lower. On Jun 21 the market failed to rise above the window's resistance.
  - Entry: short at **$0.9015**. Stop **$0.9175**, above the Jun 20 high (1.6¢ risk). Target **$0.8675** (earlier support; 3.4¢, ≈ 2.1R). "The market then backed off" (outcome not quantified).
- **What it signals:** The bearish trend resumes after a relief rally fails at polarity resistance and a window.
- **Confirmation he asks for:** Failure to get above the window.
- **Entry, stop and exit guidance he gives:** Wait out the oversold and harami pause. Stop above the window-day high. Target prior support.
- **Codable for our intraday ETF bot:** Yes.
  - Breakdown: a long black bar (body ≥ `1.2 × ATR`) closing below support `S`.
  - No-chase rule: no short on that bar or while RSI(14) < 30. If the next bar is a harami, wait.
  - Rebound: price returns toward `S` (within `0.3 × ATR`), then a down-gap bar appears, i.e. a 5-min "window" where the bar's high < prior bar's low. These are rare intraday, so substitute a down-gap at the session open, or a bar whose high is below the prior bar's low after a 1-min gap.
  - Trigger: the next bar(s) fail to close above the window's upper edge. Short on the close.
  - Stop: above the window-bar high + `0.05 × ATR`. Target: next support, 2R minimum.
  - Simpler intraday variant: short when a rally to broken support `S` prints a bearish candle (shooting star, bearish engulfing, dark cloud) below `S`.
- **Discretionary parts:** Trendline drawing. Choosing which old support matters.

### Trade 3: In a bear market, ignore the hammer; short back-to-back bearish engulfing below a window (bearish, combination)
- **Rules (Nison):** Crude, Aug 1990, **60-minute** chart (Exh. 20.3, p. 284). The market was in a bear trend, so he was looking to short rallies. A rally started Jun 21 with a **hammer**, which he deliberately did **not** buy because the major trend was down. A few days later **back-to-back bearish engulfing patterns** appeared on the hourly chart, and he recommended a short. A small window between Jun 15 and 18 was expected to act as resistance. Stop slightly above it at **$17.65**. Target: a retest of the hammer lows. A late rally on Jun 25 was quickly rejected at the resistance made by the engulfing patterns and the window.
- **What it signals:** The counter-trend bounce is ending. Rejoin the downtrend.
- **Confirmation he asks for:** Two consecutive bearish engulfing patterns (repetition as confirmation).
- **Entry, stop and exit guidance he gives:** Stop just beyond the nearest window (gap) resistance. Target the origin of the bounce (the hammer low).
- **Codable for our intraday ETF bot:** Yes. This is closest to our use case (intraday bars).
  - Trend: down (5-min `close < EMA(65)` and EMA(65) falling, or the daily trend down). Disable bullish reversal entries.
  - Bounce: price rallies ≥ `1.5 × ATR` off a swing low (often from a hammer).
  - Trigger: two bearish engulfing patterns (body-based) within `k = 4` bars, the second with a close below the first's close (or a single engulfing for a looser variant).
  - Stop: `max(pattern highs, nearest gap/window top above) + 0.1 × ATR`. If there is no gap, use the bounce high.
  - Target: the bounce origin (swing low / hammer low). Then trail by the 3-bar high.
  - Size: `floor(100 / (stop − entry))`.
- **Discretionary parts:** Defining the "major" trend for an hourly trade (he means the daily trend).

### Trade 4: Hammer + spring at support; wait for next-day confirmation (morning star) → buy (bullish, combination)
- **Rules (Nison):** Corn, Dec 1990, daily (Exh. 20.4, pp. 284-285).
  - Jun 4: a **hammer** that held the late-April/mid-May lows of $2.65 **on a close**, after dipping below them intraday (a **spring**: new lows that failed to hold).
  - Because support held "so tenuously", he needed **confirmation the next day**. The next session opened higher, so he bought at **$2.68**.
  - Stop **$2.64**, under the support line (4¢ risk). Target **$2.79**, a test of the downward-sloping resistance line (11¢, ≈ 2.75R).
  - The strong next session turned the sequence into a **morning star**.
- **What it signals:** A bear trap at support. Bottom.
- **Confirmation he asks for:** A higher open or strength the next session when the support hold is marginal.
- **Entry, stop and exit guidance he gives:** As above. The stop is just below the support line (below the level, not necessarily below the hammer's low). The target is the falling resistance line.
- **Codable for our intraday ETF bot:** Yes.
  - Level: support `S` with ≥ 2 prior touches (within `0.1 × ATR`) over the session or prior session.
  - Bar: a low < `S` (by ≤ `0.75 × ATR`) and a close ≥ `S`, with hammer shape (lower shadow ≥ 2 × body, upper shadow ≤ 0.25 × range).
  - Confirmation: when `close − S < 0.15 × ATR` (a tenuous hold), require the next bar to open ≥ the hammer close *and* trade above the hammer high; enter there. Otherwise enter at the hammer close.
  - Stop: `min(S, hammer low) − 0.05 × ATR`. Nison put it under the support line; test both "under support" and "under hammer low".
  - Target: the nearest resistance (falling trendline or swing high); require ≥ 2R. Then trail.
- **Discretionary parts:** Trendline-based target.

### Trade 5 (losing trade): Hammer + harami + spring → buy with a tight stop; stop to breakeven after a failure at resistance (bullish, combination)
- **Rules (Nison):** Crude, daily (Exh. 20.5, pp. 285-286).
  - Friday Mar 2: a **hammer**, whose small body sat inside the prior tall body (**harami**), and whose low undercut early-February support but failed to hold (**spring**). "Time to step in and buy."
  - Entry: Monday Mar 5 at **$21.38**. Target **$22**, a very short-term retest of the late-Feb highs (62¢).
  - Stop "proportionally tight" under the hammer low at **$21.10** (28¢, ≈ 2.2R), because the target was so close.
  - Mar 5-6: price rose to the Feb 28 / Mar 1 highs near **$21.75** and failed there. After that failure he **moved the stop to breakeven**. He was stopped out on the Mar 7 pullback.
  - Once price broke the hammer low, it "fell in earnest", vindicating the hammer low as the right invalidation point.
  - His lesson: candles give **good trade location**, i.e. a nearby, logical stop.
- **What it signals:** A bottom attempt. Its failure (a break of the hammer low) is itself bearish.
- **Confirmation he asks for:** Three overlapping signals in one bar (hammer, harami, spring).
- **Entry, stop and exit guidance he gives:** Stop under the hammer low. Stop distance proportional to target distance. Move the stop to breakeven after price fails at intermediate resistance short of the target.
- **Codable for our intraday ETF bot:** Yes.
  - Bar conditions: hammer shape; body inside the prior bar's body, where the prior body is ≥ `1.0 × ATR` (harami); low < support `S` and close > `S` (spring).
  - Entry: next bar open (he entered at the next session).
  - Stop: hammer low − `0.05 × ATR`.
  - Target: the nearest prior swing high. Require `(target − entry) ≥ 2 × (entry − stop)`.
  - Breakeven rule: if price reaches an intermediate resistance `R1` (a swing high between entry and target, within `0.1 × ATR`) and then closes a bar back below `R1 − 0.25 × ATR`, move the stop to entry.
  - Reversal add-on (to test separately): after the stop-out, if price closes below the hammer low, open a short. Stop at the failed high. Our idea, prompted by his remark.
- **Discretionary parts:** What counts as intermediate resistance.

## Rules distilled from Ch. 20 and the Conclusion

### Trade only with the major trend; counter-trend candles are for exits (either, rule)
- **Rules (Nison):** In a bear market he used a hammer *not* to buy (p. 284). Conclusion: a bullish candle in a major bear market should not be used as a buy signal; a bullish candle confirmed by other signals in a bull market is a buying point (p. 287). This matches Ch. 14's oscillator rule and Ch. 18's preference for liquidating longs over shorting tops.
- **What it signals:** Direction filter.
- **Confirmation he asks for:** Other technical signals in the trend's direction.
- **Entry, stop and exit guidance he gives:** Counter-trend signals mean exit or stand aside.
- **Codable for our intraday ETF bot:** Yes.
  - Trend state from (a) the daily chart (prior close vs 20-day SMA, or 20-day vs 50-day SMA) and (b) intraday (5-min close vs EMA(65) and its slope).
  - Longs only if (a) is up and (b) is not down. Shorts mirror.
  - Opposite-direction patterns trigger exits (or stop tightening) only.
  - Test with (a) only, (b) only, and both.
- **Discretionary parts:** Which timeframe is "major" for intraday trades. We must choose and test.

### Don't chase a long candle; wait for a pause or retest (either, rule)
- **Rules (Nison):** He wouldn't short on the strong white day approaching the neckline (soybeans), nor on the long black breakdown day, which was too oversold (coffee). He waited for a small body (stall/harami) and a retest of resistance (pp. 281, 283).
- **What it signals:** Better location, a defined stop, and avoiding entering at an exhaustion point.
- **Confirmation he asks for:** A small body / harami after the long candle, then a failure at resistance.
- **Entry, stop and exit guidance he gives:** Enter after the pause, with the stop beyond the retested level.
- **Codable for our intraday ETF bot:** Yes. Block entries on a bar whose body is ≥ `1.0 × ATR` in the trade direction, or when RSI(14) is beyond 70/30 in the trade direction. Re-arm after a bar with body ≤ `0.5 ×` the long bar's body, or after a pullback of ≥ `0.5 × ATR`.
- **Discretionary parts:** Minimal.

### Require confirmation when the signal is marginal (either, rule)
- **Rules (Nison):** Corn: the hammer held support only "tenuously", so he waited for the next day's higher open (p. 285). Ch. 19: a hammer that gapped below prior lows needs confirmation. Hanging man (Ch. 17) and doji at bottoms (Ch. 15) also need follow-through.
- **Codable for our intraday ETF bot:** Yes. Require a confirmation bar (close beyond the signal bar's extreme in the trade direction, within 2 bars) when any of these hold: the hold of the level is < `0.15 × ATR`; the pattern is a hanging man, inverted hammer or doji; the signal bar undercut the prior swing by > `0.5 × ATR`. Otherwise enter at the signal close. Test confirmation-always vs confirmation-when-marginal.

### Stop placement: just beyond the level or candle extreme that proves you wrong (either, rule)
- **Rules (Nison):** His stops, by trade:
  - Above the H&S neckline (soybeans).
  - Above the window-day high (coffee).
  - Just above a window (crude hourly).
  - Below the support line (corn).
  - Below the hammer low (crude daily).
  - In every case the stop sits just past the technical feature whose violation means the setup failed, and it is set at entry.
- **Codable for our intraday ETF bot:** Yes. `stop = extreme(feature) ± buffer`, where the feature is the pattern extreme or the broken/retested level (whichever is farther, or test both) and `buffer = 0.05-0.15 × ATR(14)` (default 0.1). Size = `floor(100 / |entry − stop|)`. Skip the trade if the stop distance is > `2 × ATR` (the position would be too small) or < `0.25 × ATR` (noise; widen to 0.25 ATR).

### Targets from prior structure; stop proportional to target; minimum reward:risk (either, rule)
- **Rules (Nison):**
  - Targets were earlier support (soybeans, coffee), the origin of the bounce (crude hourly), a falling trendline (corn), and the prior swing high (crude daily).
  - He made the stop "proportionally tight" when the target was close (p. 286).
  - Implied reward:risk at entry: 4.6, 2.1, 2.75 and 2.2 in the four trades with full numbers.
- **Codable for our intraday ETF bot:** Yes.
  - Target = the nearest opposing structural level: prior swing high/low, session high/low, prior-day high/low/close, VWAP band.
  - Require `RR = |target − entry| / |entry − stop| ≥ RR_min = 2.0`.
  - Combine with our trailing exit: take 50% off at the target, then trail the rest by the 3-bar extreme or `1.0 × ATR`. Alternatively, start trailing only after 1R.

### Move stop to breakeven after failure at intermediate resistance (either, rule)
- **Rules (Nison):** Crude daily: after failing at the prior highs short of target, he raised the stop to breakeven (p. 286).
- **Codable for our intraday ETF bot:** Yes. Trigger the breakeven move on *failure* at a structure level between entry and target (a reversal bar or a close back below it), rather than at a fixed +1R. Compare (a) fixed BE at +1R, (b) Nison's failure-at-resistance BE, and (c) no BE, with the trailing stop alone.

### Exit early on an opposing candle-plus-indicator cluster (either, rule)
- **Rules (Nison):** Soybeans short covered at 1.9R before the 4.6R target, because of a bullish engulfing, belt hold, spring and stochastic divergence together (pp. 282-283). Candles "as reasons to change my mind".
- **Codable for our intraday ETF bot:** Yes. Score opposing evidence on each bar: opposing engulfing/piercing/dark cloud/star/hammer-family pattern (+1); spring/upthrust against the position (+1); oscillator divergence against the position (+1); opposing belt hold (+1). Exit when the score is ≥ 2 within 3 bars. Compare with the trailing-only exit.

### Each market has its own personality: measure which patterns work where (either, rule)
- **Rules (Nison):** Conclusion (p. 288): no two markets are alike. Dark-cloud covers worked well on daily crude, and hammers appeared often on weekly copper. Study your market to find the patterns and variations that occur most and work best. Candle reading is individual, like two doctors' diagnoses (pp. 287-288). The overall technical picture matters more than any single pattern (p. 287).
- **Codable for our intraday ETF bot:** Yes, as a research process.
  - Build a pattern-by-symbol-by-time-of-day performance table for SPY, QQQ, IWM, XLK, XLF, XLE, UNG and GLD: frequency, win rate, average R, MAE/MFE.
  - Enable a pattern on a symbol only if its out-of-sample expectancy is > 0 with ≥ 100 occurrences.
  - Expect UNG (gappy, volatile) and GLD to behave differently from the index ETFs.

## Conclusion: other key points (pp. 287-288)
- Nison now uses only candle charts, but not only candle signals. He uses every Western tool alongside them.
- Be flexible: where you stand in the overall technical evidence outweighs one pattern.
- Candles need subjectivity, which is why he doesn't fear them becoming "invalid" as they spread.

## Money management: what he gives and what we add
- **Given:** stops at fixed technical points, set at entry; targets at structure; early exits on opposing signals; breakeven after failure at resistance; proportionally tight stops for close targets.
- **Not given:** position sizing, per-trade risk limits, daily loss limits, or win-rate statistics. One of his five trades lost (a breakeven scratch, after the stop was raised). The outcome of the crude hourly trade is not stated, and coffee only "backed off".
- **Our additions (not Nison):** fixed $100 risk; shares = `floor(100 / stop_distance)`, capped by buying power; flat at 15:55 ET; no new entries after 15:30 ET; a daily loss stop (e.g. −$300) as a bot-level safeguard.

## Ideas for strategies
1. **Broken-level retest short/long (Trades 1-2).** After a 5-min close through a session support/resistance level, wait (no chasing the breakout bar or an extreme RSI). Enter on a stall or reversal candle at the retest of the level. Stop beyond the level. Target the next structure level with RR ≥ 2. Exit early on an opposing cluster score ≥ 2.
2. **Trend-filtered engulfing at the end of a bounce (Trade 3).** In a daily-and-5-min downtrend, after a ≥ 1.5 ATR bounce, short the second bearish engulfing within 4 bars. Stop above the bounce high or nearest gap. Target the bounce origin, then trail. Mirror for uptrends. Benchmark against one-engulfing and no-trend-filter variants.
3. **Spring-hammer at support (Trades 4-5).** A bar undercuts a twice-tested support and closes back above it with hammer shape. Require next-bar confirmation when the hold is < 0.15 ATR. Stop under the support/hammer low. Breakeven after failure at intermediate resistance. Target the nearest swing high, RR ≥ 2.
4. **Exit-rule bake-off.** On a fixed entry set (e.g. idea 3), compare: plain ATR trail; target + trail; Nison breakeven-on-failure; opposing-cluster early exit; and all combined. All at $100 risk and flat by the close.
