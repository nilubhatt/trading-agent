# Chapter 11: Candlesticks with Trendlines

Source: Nison (1991), pp. 185-208 (extracted text lines ~4736-5340). Motto, roughly: make use of your opportunities. The book's title for this chapter is "Candlesticks with Trendlines". It covers support/resistance lines, springs and upthrusts, and the change of polarity principle.

- A trendline needs at least two reaction lows (support) or highs (resistance). Its strength grows with the number of successful tests, the volume at each test and how long it has been in force (pp. 185-186).
- The candle signal **at** the line is what turns a level test into a trade. Examples: a hammer on the third touch of an up-sloping support line, a morning star at a prior low, a bearish engulfing or shooting star at a resistance line (pp. 186-192).
- Direction of the major trend decides how to use a signal. With the trend, it is an entry. Against the trend, it is only a reason to protect or cover the existing position (pp. 187, 191-192).
- **Springs and upthrusts** (from Wyckoff) are false breaks of a trading range. With a candle reversal on the false-break bar, they give a clear stop (the false extreme) and target (the other side of the range) (pp. 193-200).
- **Change of polarity**: old support becomes resistance and old resistance becomes support. Its strength grows with the number of tests and the volume there. Nison calls it an "under utilized gem" that works on every time frame, including 60-minute charts (pp. 201-207).
- Stops are non-negotiable. Set them when you enter; "lose your opinion, not your money" (sidebar, p. 189).

Missing figures: nearly all exhibit charts (11.3-11.31) came through only as labels and axis fragments. Diagrams 11.1/11.2, 11.9/11.10, 11.12/11.13 and 11.22/11.23 are described in the text but not visible. In the extraction, the Exhibit 11.10 caption reads "Downward Sloping Resistance Line", but the text calls it a downward sloping **support** line. Exhibit 11.11's labels (L1, L2, L3) are garbled. Precise prices are taken from the prose.

---

### Up-sloping support line + bullish candle (bullish, continuation, technique, n/a)
- **Rules (Nison):** connect at least two rising reaction lows (p. 185). A third test of the line that is also a bullish candle (hammer) is a buy (Exhibit 11.5 crude, p. 187). Support line 2 had been in force longer, so its hammer test on March 2 mattered more than the one on line 1. Because the major trend was up, the hammer at support made a buy signal. Exhibit 11.4 (CBS) shows the horizontal version: a late-April test of late-March lows near $173 formed a morning star (p. 186).
- **What it signals:** the uptrend resumes.
- **Confirmation he asks for:** the candle signal itself on the touch.
- **Entry, stop and exit guidance he gives:** buy on the hammer at the line. Stop **under the hammer's low or under the support line** (p. 187). A puncture of the line warns the uptrend has stalled. In 11.5 the trade failed: a harami gave the first warning, and the stop saved the trader. He uses this to stress risk control (pp. 187-188).
- **What makes it stronger or weaker:** more touches, longer life, higher volume on tests; candle signal on the touch; trend direction agreeing.
- **Codable for our intraday ETF bot:** Yes.
  - Swing lows: pivot with `k = 3` bars on each side (5-minute bars). Use `k = 2` for faster lines.
  - Line: take the two most recent pivot lows `P1 = (i1, l1)` and `P2 = (i2, l2)` with `l2 > l1` and `i2 - i1 >= min_sep = 6` bars. `line(t) = l1 + (l2-l1)*(t-i1)/(i2-i1)`.
  - Validity: no close below `line(t) - 0.1*ATR` between i2 and t.
  - Touch at bar t (third test): `low[t] <= line(t) + touch_tol` and `close[t] >= line(t)`, with `touch_tol = 0.1*ATR`.
  - Candle: hammer, bullish engulfing, piercing, morning star or tweezers bottom completing at t (or t+1).
  - Entry: long on the next open, or a break of `high[t]`.
  - Stop: `min(low[t], line(t)) - buffer`. Nison's two options; take the lower one.
  - Exit: trailing stop. Exit early on a close below the line ("puncture").
  - Line life: allow lines across today plus the prior session. Recompute after every new pivot.
- **Discretionary parts:** which pivots to connect (lines are subjective); whether a slight intrabar pierce still counts as a successful test.

### Down-sloping resistance line + bearish candle (bearish, continuation, technique, n/a)
- **Rules (Nison):** connect at least two falling reaction highs (p. 185). A bearish candle at the line confirms supply. Examples: Exhibit 11.6 platinum monthly, where dark-cloud covers 1 and 2 *made* the line and a third dark cloud hit it (p. 188). Exhibit 11.7 yen 60-minute: an earlier rally high A gave resistance at .6419; a long-legged doji at B near it warranted caution, and A-B defined the line. Hourly traders would then watch for failed rallies at the line, "especially" with a bearish candle confirming. C was another long-legged doji at the line. D was a shooting star at the line, engulfed by the next black candle (bearish engulfing) (p. 188). Exhibit 11.8 OJ weekly: bearish engulfing 2's highs failed at a resistance line (p. 191).
- **What it signals:** the downtrend continues; the rally fails.
- **Confirmation he asks for:** the bearish candle at the line.
- **Entry, stop and exit guidance he gives:** none explicit for shorts. By symmetry with the support case, a stop above the candle high or the line.
- **What makes it stronger or weaker:** as for support. Repeated candle signals at the same line (three dark clouds; doji, doji, shooting star) add weight.
- **Codable for our intraday ETF bot:** Yes. Mirror of the up-sloping support code, using pivot highs with `h2 < h1`. Touch: `high[t] >= line(t) - touch_tol` and `close[t] <= line(t)`. Candle: shooting star, gravestone, long-legged doji (with next-bar confirmation), bearish engulfing, dark-cloud cover, evening star. Stop `max(high[t], line(t)) + buffer`. The yen example is on a 60-minute chart, so this is close to Nison-endorsed intraday usage.
- **Discretionary parts:** line drawing.

### Up-sloping resistance line (protective signal for longs) (bearish, technique, n/a)
- **Rules (Nison):** a line connecting rising highs, part of a bull channel (p. 191). When the market approaches it, longs should get defensive: take some profit, raise stops, sell calls. Pullbacks should be temporary because the major trend is up. A failure there is only a tentative early sign of a downtrend. Exhibit 11.11 cotton (p. 192): the third test on March 6 was a shooting star; the next three days were hanging-man lines or variants; together they gave clear warning of a correction.
- **What it signals:** a pullback within an uptrend.
- **Confirmation he asks for:** a bearish candle at the line.
- **Entry, stop and exit guidance he gives:** take partial profits and tighten stops. Not framed as a short entry.
- **What makes it stronger or weaker:** bearish candles stacking at the line.
- **Codable for our intraday ETF bot:** Yes, as an **exit rule**. Line through two rising pivot highs (`k=3`). If long and `high[t] >= line(t) - 0.1ATR` and a bearish candle forms, tighten the trailing stop to `low[t] - buffer` or take half off. Counter-trend short only as a variant to test, with a small target.
- **Discretionary parts:** channel drawing.

### Down-sloping support line (protective signal for shorts) (bullish, technique, n/a)
- **Rules (Nison):** a line connecting falling lows, the lower edge of a bear channel (pp. 191-192). When it holds, shorts should take defensive measures. Exhibit 11.11: lows L1 and L2 made a tentative line, L3 almost touched it, and later lows at the line formed a bullish piercing pattern. He says it was time to cover shorts or protect (lower stops, sell puts), but "not time to buy" because the major trend was down. (As it happened, that low began a powerful bull move. It ended months later at a rickshaw man and a hanging man.)
- **What it signals:** a bounce within a downtrend.
- **Confirmation he asks for:** a bullish candle at the line.
- **Entry, stop and exit guidance he gives:** cover or protect shorts; do not buy against the major trend.
- **What makes it stronger or weaker:** a bullish candle at the line.
- **Codable for our intraday ETF bot:** Yes, as an exit rule for shorts (mirror of the above).
- **Discretionary parts:** as above.

### Candle at a broken trendline (either, reversal, technique, n/a)
- **Rules (Nison):** not developed as its own section in this part. In Ch. 8, Exhibit 8.15 (p. 160), a gravestone doji coincided with the break of an uptrend support line, marking "the end of the battle for the bulls". Chapter 11's intro says it covers "breakouts from trendlines". The examples are mostly line *tests*, plus the false-break (upthrust/spring) and polarity sections below, which are the retest-after-break logic.
- **What it signals:** trend change when a top candle forms as the line breaks. A retest of a broken line from the other side is a change-of-polarity setup.
- **Confirmation he asks for:** not specified.
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** a strong reversal candle on the break bar.
- **Codable for our intraday ETF bot:** Partly. Break: `close[t] < line(t) - 0.1ATR` for an up-sloping support line. Signal if bar t or t-1 is a bearish reversal candle (gravestone, bearish engulfing, shooting star). Short on the next open, with stop above the candle high. Retest variant: after the break, if price rallies back to `line(t) ± 0.1ATR` from below and forms a bearish candle, short with stop `line(t) + buffer`.
- **Discretionary parts:** line drawing; whether a close or an intrabar pierce defines a break.

### Upthrust (bearish, reversal, technique, 1-2 candles at the event)
- **Rules (Nison):** in a lateral range (markets are trendless "as much as 70%" of the time, he cites; p. 193), price pushes above the range's resistance but can't hold, and returns below the old highs (p. 194). If the upthrust coincides with a bearish candle it is an appealing short. Shooting stars are often part of upthrusts, and then it is "a powerful incentive to sell". Examples:
  - Exhibit 11.14 Dow: high A, lows L1/L2. Day B poked above A and failed, and was a shooting star. The next day was a hanging man.
  - Exhibit 11.15 CRB: May 10 exceeded the May 1 high by about 25 ticks, failed, and was a shooting star. Short with stop above May 10's high, target ~245, the range low.
  - Exhibit 11.16 silver: the April 5 high overran early-March highs near $5.40 and failed. A hanging man confirmed it.
  - Exhibit 11.21 wheat: repeated intraday pokes above $3.54 never got a *close* above it. Price returned to the bottom of the band near $3.45, with a bearish engulfing and shooting stars along the way.
- **What it signals:** a return to the opposite (lower) side of the range.
- **Confirmation he asks for:** price back under the old highs, ideally with a bearish candle (shooting star, hanging man, bearish engulfing).
- **Entry, stop and exit guidance he gives:** short once prices return under the old highs. **Stop above the new (upthrust) high. Target: the lower end of the congestion band** (pp. 194-195). He calls this especially effective because target and stop are so clear (p. 194).
- **What makes it stronger or weaker:** a bearish candle on the upthrust bar or the next bar; a small overshoot (25 ticks) with a quick failure; no close above resistance ("no beachhead").
- **Codable for our intraday ETF bot:** Yes, and one of the cleanest setups in this part.
  - Range: over the last `range_lb` bars (default 24 = 2 hours; also test the session-to-date range and the prior day's H/L), `R = max(high)` and `S = min(low)`. Require "lateral": `(R - S) <= range_max_atr * ATR(14)` (default 4), with at least 2 touches of each edge within `0.15ATR` (pivots).
  - Upthrust bar t: `high[t] > R + min_poke` (`min_poke = 1 tick` or `0.05ATR`) and `close[t] < R`. Variant: the close can be above R on bar t but bar t+1 closes back below R ("could not hold"). No more than `max_bars_above = 2` closes above R.
  - Candle filter (recommended): bar t is a shooting star / gravestone, or bar t+1 is a hanging man / bearish engulfing.
  - Entry: short at the next bar's open, or on a break of `low[t]`.
  - Stop: `max(high over the upthrust episode) + buffer`.
  - Target: `S + 0.1*(R-S)` (just above the range low). Alternatively take half at the midpoint and trail the rest.
  - Time stop: exit if the target isn't reached within `N=24` bars. Flat by close.
  - Prior-day version: `R = PDH`. A morning poke above PDH that fails with a shooting star means short, targeting the opening range low or the prior day's midpoint.
- **Discretionary parts:** identifying a genuine "state of wa" range; how far above is a poke vs. a breakout.

### Spring (bullish, reversal, technique, 1-2 candles at the event)
- **Rules (Nison):** mirror of the upthrust. Price pierces a prior low (range support) and springs back above it; "new lows could not hold" (p. 194). Examples:
  - Exhibit 11.17 CRB weekly: the 220 base was temporarily broken, then rebounded with a hammer and spring. Target was the prior highs near 235.
  - Exhibit 11.18 live cattle: early-January lows broken in late February; the spring day was a hammer. Target was the range top near $78, where the rally stopped at an evening doji star.
  - Exhibit 11.19 unleaded gas weekly: hammer 1 tested support near $.50; hammer 2 dipped 25 ticks under the summer lows and failed. Spring + hammer + tweezers bottom.
  - Exhibit 11.20 soybeans (60-minute): the $5.96 low with a bullish engulfing was broken on April 3, and the new lows failed (spring), also forming a bullish engulfing (pp. 197-199).
- **What it signals:** a return to the top of the range.
- **Confirmation he asks for:** a push back above the old lows; a bullish candle (hammer, engulfing, tweezers bottom).
- **Entry, stop and exit guidance he gives:** **buy if prices push back above the old lows. Stop under the low of the spring day. Target: retest of the range's upper band** (p. 194).
- **What makes it stronger or weaker:** a bullish candle on the spring; a small, brief pierce.
- **Codable for our intraday ETF bot:** Yes. Mirror of the upthrust: `low[t] < S - min_poke`, then `close[t] > S` (or bar t+1 closes back above S). Candle filter: hammer, bullish engulfing, piercing, tweezers bottom. Entry long on the reclaim. Stop `min(low over the spring episode) - buffer`. Target `R - 0.1*(R-S)`. A prior-day version uses `S = PDL`.
- **Discretionary parts:** as for upthrusts.

### "Scouting party" / beachhead test of a breakout (either, technique, n/a)
- **Rules (Nison):** a probe beyond a range edge is a scouting party. It becomes a real breakout (a "beachhead") only if price **closes** beyond the level for a few sessions. Then the old level should hold as support (or resistance), and fresh buyers (sellers) join (pp. 199-200). Intraday pokes without a close beyond the level are failures that send price back across the range (Exhibit 11.21 wheat at $3.54, and a bullish probe in early April that failed above mid-March highs with a shooting star).
- **What it signals:** separates false breaks (upthrust/spring) from true breakouts (polarity flip).
- **Confirmation he asks for:** closes beyond the level for "a few days", then the old level holding.
- **Entry, stop and exit guidance he gives:** implied: trade with the breakout while the beachhead holds.
- **What makes it stronger or weaker:** more closes beyond; a successful retest.
- **Codable for our intraday ETF bot:** Yes. `beachhead = count(close > R over the last m bars) >= m` with `m = 2` or 3 five-minute bars (or 1-2 fifteen-minute closes). Before a beachhead, a reversal means upthrust logic. After a beachhead, a pullback to R means polarity logic (below).
- **Discretionary parts:** how many closes make a beachhead on 5-minute bars (needs testing).

### Change of polarity (either, technique, n/a)
- **Rules (Nison):** old support, once broken, becomes resistance; old resistance, once broken, becomes support (p. 201). Strength is proportional to (1) how many times the old level was tested and (2) the volume/open interest on those tests. It works across horizons:
  - Exhibits 11.24-11.26: daily, weekly and monthly charts.
  - Exhibit 11.27 Swiss franc, 60-minute: $.72 resistance in early-mid July converted to support immediately after the July 23 break; then the $.7290 highs also flipped to support.
  - Exhibit 11.28 OJ: when $1.85 support broke, he projected the next support near $1.65 from two inputs, a 50% retracement of the $.80 rally and the prior resistance at A. Selling stopped at $1.66. This is polarity plus the rule of multiple techniques (p. 204).
  - Psychology (Exhibit 11.29 silver, pp. 204-205): the most important price to a trader is their own entry. Buyers at support (A, B, C, D around $5.33) are trapped when it breaks and sell into rallies back to their entry, so old support becomes resistance. The reverse logic applies for resistance becoming support.
  - With candles: at area E in 11.29, a doji after a tall white body coincided with the resistance line, and the same happened at F (pp. 205-206). Exhibit 11.30 Swiss franc monthly: old highs became support, confirmed twice by consecutive hammers. Exhibit 11.31 cocoa: $1,230 support broke on October 9 and became resistance. A first failure at C was followed by a decline to a bullish engulfing, and a later rally stalled again at $1,230 with a dark-cloud cover (p. 206).
- **What it signals:** where a pullback after a break should stall.
- **Confirmation he asks for:** a candle reversal signal at the converted level (doji after a tall white, dark cloud, hammers).
- **Entry, stop and exit guidance he gives:** none specific in this section. His general rules apply: stops when you enter, and "if...then" (exit if the level fails).
- **What makes it stronger or weaker:** more prior tests; heavier volume at the level; a candle signal at the retest; agreement with another technique (50% retracement in 11.28).
- **Codable for our intraday ETF bot:** Yes. This is the primary Part Two setup for us.
  - Candidate levels: horizontal levels with `touches >= min_touches` (default 2) where pivot highs/lows lie within `0.1*ATR` of each other, over the last 2 sessions. Also PDH/PDL/ORH/ORL, and the cluster extremes from Ch. 10.
  - Break: a support level L is broken when `close < L - break_buf` (default `0.1*ATR`) on `m >= 2` consecutive 5-minute closes (beachhead). Record `t_break`.
  - Retest window: within `retest_max = 36` bars (3 hours) after the break, price rallies to `high[t] >= L - retest_tol` (default `0.1*ATR`) while `close[t] <= L + 0.05*ATR`.
  - Candle filter at the retest: a bearish signal on bar t or t+1 (shooting star, gravestone, doji after a long white bar, dark cloud, bearish engulfing, hanging man).
  - Entry: short on a break of the signal bar's low (within 3 bars).
  - Stop: `max(high[t], L) + buffer`, where `buffer = max(2 ticks, 0.1*ATR)`.
  - Exit: trail (2-bar high once at +1R, or a 2-ATR chandelier). Optional first target at the next level down in the level set. Flat by close.
  - Mirror for longs: resistance is broken upward, then a pullback holds the level with a bullish candle (hammer, bullish engulfing, piercing, morning star).
  - Strength score for ranking or sizing filters: `touches + (vol_at_tests / avg_vol > 1.5 ? 1 : 0) + confluence_sources` (Part Two rule).
- **Discretionary parts:** level selection when several are nearby; Nison's sense of "significant" volume; time decay of old levels.

### Protective stops (risk management sidebar) (either, technique, n/a)
- **Rules (Nison):** set the stop when you enter, when you are most objective. Stay only while the market behaves as expected; exit if it contradicts or fails to confirm. No room for hope ("the one thing worse than being wrong is staying wrong"). Treat stops as a cost of doing business, and as tactical retreats that preserve capital (p. 189).
- **What it signals:** n/a.
- **Confirmation he asks for:** n/a.
- **Entry, stop and exit guidance he gives:** stops always, placed at entry. In the examples, stops go just beyond the candle signal's extreme or the tested line (hammer low, support line, upthrust high, spring-day low).
- **What makes it stronger or weaker:** n/a.
- **Codable for our intraday ETF bot:** Yes. Every entry needs a hard stop computed before entry at the pattern/level extreme plus buffer. Position size = `floor(100 / (entry - stop))`. Skip the trade if the stop distance exceeds `max_stop_atr = 1.5*ATR` (size would be tiny and the target unrealistic) or is under `min_stop = 3 ticks` (noise). Add a fail-to-confirm exit: if the trade hasn't moved +0.5R within `N=12` bars, exit at market (his "if...then" rule).
- **Discretionary parts:** none.

### Head-and-shoulders neckline on candles (either, technique, n/a)
- **Rules (Nison):** Exhibit 11.3 (crude, 60-minute) has no notable candle signals. It shows that anything drawn on a bar chart, such as a head-and-shoulders neckline, works on candles too (pp. 185-186).
- **Codable for our intraday ETF bot:** No (out of scope here; H&S detection is a separate project).
- **Discretionary parts:** the whole pattern.
- **What it signals / Confirmation / Entry / Strength:** not discussed.

---

## Ideas for strategies

1. **Range-edge false break with candle (upthrust/spring).** Define the range as the 2-hour lateral range (`R-S <= 4 ATR`, at least 2 touches each side), or use PDH/PDL. Short when a bar pokes above R by ≥1 tick and closes back below R, *and* that bar or the next is a shooting star, gravestone, hanging man or bearish engulfing. Stop above the poke high plus a buffer; target the range low (take half at the midpoint, trail the rest); time stop 24 bars. Mirror for springs with hammer/engulfing. Ablations: no candle filter vs. with filter.
2. **Change-of-polarity retest with candle confirmation.** A level with ≥2 touches (or PDH/PDL/ORH/ORL) is broken by 2 consecutive 5-minute closes beyond it. The first retest within 3 hours prints an opposite-direction candle signal. Enter on a break of the signal bar, stop 0.1 ATR beyond the level or the signal extreme, trail with a 2-ATR chandelier, flat by close. Rank by touches + volume + confluence sources. This is Nison's core "candle at a level confirmed by another technique".
3. **Third-touch trendline + reversal candle, with the trend only.** Rising line through two 5-minute pivot lows (≥6 bars apart). On the third touch (low within 0.1 ATR, close above the line) with a hammer, bullish engulfing, piercing or morning star, go long. Stop below `min(hammer low, line)`. Exit on a close below the line or by trailing. Shorts mirror on falling lines. Counter-trend candles at channel edges are used only to tighten stops.
4. **Channel-edge exit overlay.** For any open trend position, tighten the trailing stop to the signal bar's extreme when a counter-direction candle signal forms at an up-sloping resistance line (for longs) or a down-sloping support line (for shorts). Compare P&L versus the base trailing stop.
