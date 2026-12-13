# Chapter 6: More Reversal Patterns

Source: Steve Nison, *Japanese Candlestick Charting Techniques* (1991), Chapter 6 ("More Reversal Formations"), book pages 79-118 (extracted text lines 2282-3164). Notes are paraphrased; short phrases in quotes are Nison's.

- Most patterns here (harami, tweezers, belt holds, upside-gap two crows, counterattack lines) are **usually weaker** reversal signals than engulfing patterns, stars or piercing/dark-cloud patterns. Three black crows, three mountains/rivers, dumpling tops, fry-pan bottoms and towers are presented as **stronger** (p. 79).
- A "reversal" often means the trend **stops and goes sideways**, not that prices turn the other way. The harami in particular tends to lead to a lull or congestion band (p. 80, 85, 104).
- **Real bodies matter more than shadows** (harami judged on bodies; Exhibit 6.6) (p. 83).
- Weak two-candle signals such as tweezers become useful only when **combined with another candle signal** or seen at the end of an extended move (p. 88-89).
- The longer-term formations (three mountains, three rivers, dumpling, fry pan, towers) are mostly Western chart patterns (triple top, head-and-shoulders, rounding top, V-reversal) with candle confirmation added; confirmation is a candle signal at the final peak, a close beyond the troughs' peaks, or a window (gap) (p. 107-118).
- Several patterns come with **explicit invalidation levels**: close above a bearish belt hold, close above the second crow's high, close above a tweezers top, close above the harami's high before buying (p. 83, 88, 95, 101).

Missing figures: all pattern diagrams (Exhibits 6.1-6.3, 6.13-6.18, 6.25-6.26, 6.30-6.31, 6.35, 6.38-6.39, 6.44-6.47, 6.53-6.54, 6.58-6.59, 6.62) and all chart examples came through only as captions or axis debris. Patterns whose definition leans heavily on a missing diagram: **mat hold** (6.31), **three mountains / three Buddha / three rivers** (6.44-6.47), **dumpling top / fry pan** (6.53-6.54), **tower top/bottom** (6.58-6.59) and **unique three river bottom** (6.62, whose caption in the extraction reads "Modified Three River Bottom", inconsistent with the text's name). Flagged below.

## Common conventions used in the "Codable" drafts (ours, not Nison's)

Same as the Chapter 5 notes: 5-minute bars, `ATR = ATR(14)`, `body`, `range`, `bodyTop`, `bodyBot`; `long_body` = `body >= 0.9*ATR` and `>= 1.5*median(body,20)`; `small_body` = `body <= 0.3*ATR`; `doji` = `body <= 0.1*range`; `uptrend/downtrend(t, L=6, m=1.5)`; `body_gap_tol = 0.05*ATR`. Risk sized to $100: `shares = floor(100/|entry-stop|)`, minimum stop distance `0.25*ATR`. Flat by 15:55 ET.

---

### Harami (either, reversal, 2 candles)
- **Shape rules (Nison):** a relatively long ("unusually long") real body (the "mother") followed by a small real body (the "baby") contained **within the prior real body**. Colours need not be opposite, though they usually are. Shadow sizes are usually unimportant; the second candle's shadow may poke outside the first body (p. 79-83). Contrast with the Western inside day, which uses highs/lows (p. 80).
- **What it signals:** a brake on the market; the immediately preceding trend should end and the market often goes into a lull or congestion band. Not as significant as hammers, hanging man or engulfing patterns, but can warn of a big change, especially at tops (p. 80, 85).
- **Confirmation he asks for:** for a buy from a harami that follows a rally with no clear prior trend, wait for indecision to resolve with a **close above the harami's highs** (harami 3, p. 82-83).
- **Entry, stop and exit guidance he gives:** use it to exit positions in the prior trend; intraday traders could have used a 30-minute bond harami to **cover shorts** (p. 83). It does not by itself imply a move the other way (p. 85).
- **What makes it stronger or weaker:** smaller second body = more potent; doji second body = harami cross (p. 85). Stronger after a clear trend; at tops; when the baby also has bearish shape (e.g. shooting-star-like, p. 83).
- **Codable for our intraday ETF bot:** Yes, best as an **exit/trend-stop** signal and secondarily as a range-fade or breakout setup.
  - `long_body[t-1]`; `body[t] <= baby_ratio * body[t-1]` (default 0.35); `bodyTop[t] <= bodyTop[t-1]` and `bodyBot[t] >= bodyBot[t-1]`; prior trend in the direction of candle `t-1` (`uptrend(t-1)` for a bearish harami).
  - Exit use: close/tighten an open position in the direction of candle `t-1` (e.g. move trailing stop to `L[t]` for longs).
  - Entry use (Nison's harami-3 rule): after a bearish harami, go long only on a close above `max(H[t-1], H[t])`; after a bullish harami, short only on a close below `min(L[t-1], L[t])`. Stop on the other side of the mother candle.
  - No gap issues on 5-minute bars; this pattern is native to intraday data.
- **Discretionary parts:** "unusually long" and "small" are subjective (he says so, p. 85).

### Harami cross (either, reversal, 2 candles)
- **Shape rules (Nison):** a harami whose second candle is a **doji**, inside the long prior body (p. 80, 85-86). Also called the "petrifying pattern" (p. 80).
- **What it signals:** a **major** reversal, more significant than the regular harami. Works at bottoms but more effective at tops; a long trader ignores one after a very long white candle "at his own peril" (p. 86).
- **Confirmation he asks for:** none required; an example adds a hammer-like session testing the lows as extra proof of a bottom (p. 86). A harami cross that also has a matching high is a tweezers top (p. 88).
- **Entry, stop and exit guidance he gives:** none explicit.
- **What makes it stronger or weaker:** a very long first candle; occurrence at tops.
- **Codable for our intraday ETF bot:** Yes. As harami with `doji[t]`, `range[t] >= 0.2*ATR`. For the bearish case: short on a break below `L[t]` within 3 bars; stop above `max(H[t-1], H[t]) + 0.05*ATR`. For longs already open: exit or tighten. Mirror for bullish.
- **Discretionary parts:** what counts as "very long".

### Tweezers top / tweezers bottom (either, reversal, 2+ candles)
- **Shape rules (Nison):** two or more candles, on consecutive or nearby sessions, with **matching highs** (top, in a rising market) or **matching lows** (bottom, in a falling market). The matching extremes can be from bodies, shadows or doji (p. 88).
- **What it signals:** minor reversal / support-resistance. "Usually not a vital reversal signal" by itself (p. 88).
- **Confirmation he asks for:** extra importance after an extended move or when combined with another candle signal: harami cross, hanging man, shooting-star-like line, dark-cloud variant, hammer, piercing variant, bearish/bullish engulfing (Exhibits 6.13-6.21, p. 88-90).
- **Entry, stop and exit guidance he gives:** for a tweezers top with a hanging man: if the next open is under the hanging man's body, odds favour a top, and the market **should not close above the tweezers top** for the bearish view to hold (p. 88). On weekly/monthly charts a consecutive tweezers can be important on its own; on daily it matters less (p. 89).
- **What makes it stronger or weaker:** combination with another reversal signal; longer timeframe; after an extended move.
- **Codable for our intraday ETF bot:** Partly (as a confluence filter, not standalone).
  - `tweezer_top(t)`: `|H[t] - H[t-k]| <= tol` for some `k in 1..3` (default `tol = 0.05*ATR`, or 1-2 cents for SPY), `uptrend(t-k)`, and another bearish candle pattern completes at `t` (harami, shooting star, engulfing, dark cloud).
  - Entry: break below `L[t]`. Stop: `max(H[t-k], H[t]) + 0.05*ATR` (his "no close above the tweezers top"). Mirror for bottoms.
  - On 5-minute bars, exact equal highs are common in quiet periods, so require the trend/extension filter and a second signal; otherwise false positives dominate. Tolerance must scale with price (UNG vs SPY).
- **Discretionary parts:** "nearby" sessions; which combinations count.

### Belt hold, bullish and bearish (either, reversal, 1 candle)
- **Shape rules (Nison):** bullish belt hold ("white opening shaven bottom") = a strong, long white candle that **opens on its low** (or with a very small lower shadow) and rises through the session, appearing at a low price area. Bearish belt hold ("black opening shaven head") = a long black candle that opens on its high (or within a few ticks) and falls, appearing when prices are high (p. 94-95).
- **What it signals:** bullish: a rally; bearish: a top reversal (p. 94).
- **Confirmation he asks for:** none beyond context; examples use it to confirm another signal (shooting star then bearish belt hold, p. 96; belt hold holding a tweezers bottom, p. 95).
- **Entry, stop and exit guidance he gives:** a **close above a bearish belt hold** means the uptrend resumes; a **close under a bullish belt hold** means renewed selling (p. 95). These are natural stop levels.
- **What makes it stronger or weaker:** the longer the candle, the more significant; more important if belt holds have not appeared for a while (p. 95).
- **Codable for our intraday ETF bot:** Yes.
  - Bullish: `C>O`, `body >= 1.2*ATR`, `(O - L) <= 0.05*range`, `(H - C) <= 0.25*range`, and price at a low area (`L <= min(L[t-24..t-1]) + 0.25*ATR`, i.e. near the 2-hour low) or after `downtrend`. Rarity filter: no other bullish belt hold in the last `M=24` bars.
  - Entry: next bar open or a pullback limit at 50% of the body. Stop: close (on a 5-minute closing basis) below `L[t]`, per Nison. Trailing exit.
  - Bearish mirror; stop on a close above `H[t]`.
  - Note: on 5-minute bars the open sits at the prior close, so "opens on the low" just means no dip after the open; very common in trends. The size and location filters are what matter. The first bar of the day is the most natural belt-hold candidate.
- **Discretionary parts:** "low price area" / "prices are high".

### Upside-gap two crows (bearish, reversal, 3 candles)
- **Shape rules (Nison):** in an uptrend: (1) usually a long white candle; (2) a small black candle whose **real body gaps above** candle 1's body (the market opens on a gap higher and fails, but still closes above candle 1's close); (3) a second black candle that **opens above candle 2's open and closes below candle 2's close** (engulfing the first crow) (p. 98).
- **What it signals:** bearish; new highs twice failing into the close (p. 98).
- **Confirmation he asks for:** if on the fourth session prices fail to regain high ground, expect lower prices (p. 98).
- **Entry, stop and exit guidance he gives:** place a stop on a **close above the second black candle's high** (p. 101). The pattern is rare (p. 99).
- **What makes it stronger or weaker:** a long white candle 1; occurring after a rally that has run for weeks (p. 99).
- **Codable for our intraday ETF bot:** Partly.
  - `uptrend(t-2)`; white `long_body[t-2]`; black `t-1` with `bodyBot[t-1] > bodyTop[t-2]` (gap) and `C[t-1] > C[t-2]`; black `t` with `O[t] >= O[t-1]` and `C[t] < C[t-1]` and `C[t] > C[t-2]` (still above candle 1's close in the ideal form; the text does not state this last condition explicitly, it comes from the standard picture, which is missing here).
  - Entry: break below `L[t]` on bar `t+1` (his 4th-session test). Stop: close above `H[t]`.
  - 5-minute adaptation: the gap is the problem. Use it either (a) on the **opening bars**: prior day's last bar or last-hour candle as candle 1 and an opening gap up for the crows; or (b) relaxed intraday: two consecutive black bars both opening at or above the prior white bar's close + `0.1*ATR` (spike-and-fail). Expect very low frequency.
- **Discretionary parts:** whether the fourth session "fails to regain high ground".

### Mat-hold (bullish, continuation, 5 candles)
- **Shape rules (Nison):** in a bull market: a strong white candle; a black candle that gaps higher (like the first crow); then two or three more small black candles (the pattern can have two, three or four black candles); then a white candle that **gaps above the last black candle's upper shadow or closes above the last black candle's high** (p. 98-101). Rare. The diagram (Exhibit 6.31) is missing; the text does not say explicitly that the black candles must stay above candle 1's low or body.
- **What it signals:** continuation of the uptrend (p. 98).
- **Confirmation he asks for:** the final white candle as described is the buy signal.
- **Entry, stop and exit guidance he gives:** buying is warranted on that white candle (p. 99). No stop stated.
- **What makes it stronger or weaker:** not discussed.
- **Codable for our intraday ETF bot:** Partly. Treat as a version of rising three methods (Chapter 7) with an initial gap. Intraday: white `long_body[i]`; 2-4 small-bodied bars with lower highs that stay above `bodyBot[i] + 0.3*body[i]` (our assumption); trigger when a white bar closes above `max(H)` of the pullback bars. Stop below the pullback low. Drop the gap requirement except on the opening bar.
- **Discretionary parts:** depth allowed for the pullback (not in the text).

### Three black crows (bearish, reversal, 3 candles)
- **Shape rules (Nison):** three consecutive declining black candles at high price levels or after a mature advance. Each closes **at or near its low**; each opens **within the prior candle's real body**; ideally the first crow's body is under the prior white candle's high (p. 101).
- **What it signals:** lower prices ahead (p. 101).
- **Confirmation he asks for:** none extra. Examples pair it with a double top (p. 101) and with a tower top (p. 116).
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** "identical three crows": the second and third opens at or very near the prior close; especially bearish but very rare (p. 101). On 5-minute bars this "identical" variant is the normal case, so it carries no extra information intraday.
- **Codable for our intraday ETF bot:** Yes.
  - Bars `t-2..t` black; `C[t] < C[t-1] < C[t-2]`; for each, `(C - L) <= 0.2*range`; `O[t-1]` and `O[t]` within the prior body (`bodyBot[prev] - body_gap_tol <= O <= bodyTop[prev]`); each `body >= 0.5*ATR`; preceded by `uptrend(t-3)` or a new session high within the last 6 bars.
  - Over-extension guard (ours): skip if total drop `C[t-3] - C[t] > 3*ATR` (entry too late).
  - Entry: next open or on a 1-bar bounce that fails below `C[t-1]`. Stop: above `H[t-1]` (middle crow) or `max(H[t-2..t])`. Trailing exit.
- **Discretionary parts:** "high price levels / mature advance".

### Counterattack lines (either, reversal, 2 candles)
- **Shape rules (Nison):** two opposite-coloured candles with the **same close**. Bullish: in a decline, a long black candle, then a session that **opens sharply lower** and rallies back to the prior close. Bearish: in a rally, a long white candle, then a session that **opens sharply higher** (above the prior high) and falls back to the prior close (p. 103-104). Closes need not be exactly identical (p. 104).
- **What it signals:** the prior move is bridled; trend may stop or go sideways. Weaker than the piercing line / dark-cloud cover because the second candle does not push into the first body (p. 103-104). Distinguished from the bearish in-neck line by a much longer second candle (p. 103).
- **Confirmation he asks for:** none stated. The key feature is how strongly the second session opens in the old trend direction (p. 104).
- **Entry, stop and exit guidance he gives:** none explicit. Bonus when the second session opened below a support area and could not hold the new lows (p. 104-107).
- **What makes it stronger or weaker:** a large opening move in the trend direction; a long second candle; a failed break of support/resistance.
- **Codable for our intraday ETF bot:** Partly, and **only at the open**. Between consecutive 5-minute bars the second bar cannot "open sharply" away from the prior close. Daily-open version: candle 1 = prior session (or its last hour); candle 2 = today's opening bars. Bullish: prior session black and long (`>= 1.0 * daily ATR`), `open_today <= prev_close - gap_min` (default `gap_min = 0.3 * daily ATR`), and intraday price recovers to within `0.05 * daily ATR` of `prev_close`. Entry on the reclaim of `prev_close`; stop below the day's low so far; trail. This is essentially a gap-fill reversal setup. Bearish mirror.
- **Discretionary parts:** "sharply" lower/higher.

### Three mountain top and three Buddha top (bearish, reversal, multi-candle)
- **Shape rules (Nison):** the market backs off from a high three times, or makes three attempts at a high. The final peak should be confirmed by a bearish candle signal (e.g. doji, dark-cloud cover). If the middle peak is the highest, it is a **three Buddha top** (Japanese head-and-shoulders) (p. 107). Some Japanese analysts read it as three pushes to new highs (three waves up); others as three tests of the same peak (p. 108). Diagrams (6.44, 6.45) are missing.
- **What it signals:** a major top (p. 107).
- **Confirmation he asks for:** a bearish candle indicator at the last peak; his examples have one at each peak (p. 107-110).
- **Entry, stop and exit guidance he gives:** none explicit for the top (the break of the troughs is implied, mirroring the three-river rule).
- **What makes it stronger or weaker:** candle signals at each mountain.
- **Codable for our intraday ETF bot:** Partly.
  - Swing detection: pivot highs with `k=3` bars each side on 5-minute bars (or on 15-minute bars for fewer, cleaner pivots). Three pivots `P1, P2, P3` within the session (or last 2 days) with `|P3 - max(P1,P2)| <= 0.3*ATR` (equal-test version) or `P1 < P2 < P3` (three-push version), with `P2 > P1, P3` by `>= 0.3*ATR` for three Buddha.
  - Require a bearish candle pattern (shooting star, harami, engulfing, dark cloud, doji) on the bar(s) forming `P3`.
  - Entry: close below the lowest trough between the peaks (neckline). Stop: above `P3 + 0.1*ATR`. Trailing exit.
- **Discretionary parts:** what counts as a peak and how far apart; which interpretation (equal tests vs. three pushes).

### Three river bottom and inverted three Buddha (bullish, reversal, multi-candle)
- **Shape rules (Nison):** the market tests a bottom level three times. The modified three river bottom / inverted three Buddha has the middle trough lowest (inverse head-and-shoulders) (p. 108). Diagrams (6.46, 6.47) missing.
- **What it signals:** a bottom.
- **Confirmation he asks for:** a **close via a white candle above the peaks of the troughs** (the highs between the lows) for a buy signal (p. 108, 110). His examples show bullish candles (hammers, morning star, piercing line) at each trough and a window above a falling resistance line (p. 110).
- **Entry, stop and exit guidance he gives:** buy on that white close above the trough peaks; the breakout level later acted as support (p. 110-112).
- **What makes it stronger or weaker:** bullish candle signals at each trough; a window on the breakout.
- **Codable for our intraday ETF bot:** Partly. Mirror of three mountains with pivot lows; trigger = white bar whose close exceeds `max(highs between the three lows)`; stop below the lowest trough (or below the third trough for tighter risk); later use the breakout level as a pullback-buy zone.
- **Discretionary parts:** pivot definition; whether the troughs are "the same level".

### Dumpling top and fry pan bottom (either, reversal, multi-candle)
- **Shape rules (Nison):** dumpling top: small real bodies forming a convex (rounding) top, confirmed by a **downside window** (gap down). Fry pan bottom: a concave (rounding) bottom, confirmed by an **upside window** (p. 113). Diagrams (6.53, 6.54) missing. An example missed being a window by 4 ticks and was still accepted, helped by a strong white belt hold (p. 113-115).
- **What it signals:** major top / bottom (p. 113, 118).
- **Confirmation he asks for:** the window.
- **Entry, stop and exit guidance he gives:** none beyond the window confirmation.
- **What makes it stronger or weaker:** doji at the peak; a belt hold right after the window; harami at the low (p. 113).
- **Codable for our intraday ETF bot:** Partly.
  - Rounding detection: over a window of `N=12-24` bars, median `body <= 0.35*ATR`; fit a quadratic to closes and require curvature sign (negative for top) with the vertex inside the window and R² >= 0.6.
  - Confirmation, relaxed for 5-minute bars: a bar that breaks the rounding's range with `body >= 1.0*ATR` and a near-gap (`H[t] < L[t-1] + 0.1*ATR` for the top), or, for a literal window, the next day's opening gap.
  - Stop: beyond the rounding extreme. Trailing exit.
- **Discretionary parts:** the "shape" of the rounding.

### Tower top and tower bottom (either, reversal, multi-candle)
- **Shape rules (Nison):** tower top: in an uptrend, one or more strong white candles, then the rise slows and highs start falling, then one or more **large black candles**. Tower bottom: one or more long black candles, a short lull, then one or more large white candles (p. 115-116). Diagrams (6.58, 6.59) missing.
- **What it signals:** major reversal; like a Western spike/V reversal. Differs from dumpling/fry pan in having long bodies both sides and usually more volatile candles; he says not to worry about which label applies, all are major reversals (p. 118).
- **Confirmation he asks for:** the large opposite-coloured candle(s).
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** not discussed beyond examples (three black crows forming the right tower, p. 116).
- **Codable for our intraday ETF bot:** Partly. Tower bottom draft: one or more black bars with `body >= 1.2*ATR` (left tower); then `2-8` bars with `body <= 0.4*ATR` and lows within `0.5*ATR` of the left tower's low (lull); then a white bar with `body >= 1.2*ATR` closing above the lull's high. Entry on that close or next open; stop below the lull's low. Mirror for tops.
- **Discretionary parts:** lull length; how long is "large".

### Unique three river bottom (bullish, reversal, 3 candles)
- **Shape rules (Nison):** extremely rare. (1) an extended black candle; (2) a black real body that closes **higher than** candle 1's close; (3) a very small white real body showing that selling pressure has dried up. He says its closest relative is the evening star (p. 116-118). The diagram (Exhibit 6.62) is missing and its caption in the extraction reads "Modified Three River Bottom", so the shape details (e.g. whether candle 2 makes a new low with a long lower shadow, where candle 3 sits) cannot be checked against the picture.
- **What it signals:** a bottom reversal (p. 117-118).
- **Confirmation he asks for:** none stated.
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** not discussed.
- **Codable for our intraday ETF bot:** No (definition too thin without the diagram, and it is very rare). Could be revisited if another source fixes the shape.
- **Discretionary parts:** most of the definition.

---

## Ideas for strategies

1. **Harami as a trailing-stop tightener.** For any open trend-following trade, when a harami or harami cross forms against the position (after at least `m=1.5 ATR` of favourable move), move the stop to the baby candle's far extreme. Backtest exit-only versus a fixed 2-ATR trail on SPY/QQQ/IWM; Nison's claim (p. 80, 85) is that the trend stalls, so expect better giveback statistics.
2. **Harami breakout (Nison's harami-3 rule).** After a bearish harami in a rally, wait: go long only on a 5-minute close above the mother candle's high, stop below the mother's low; short on a close below the mother's low, stop above its high. Treat it as an inside-bar breakout keyed to real bodies rather than ranges, and compare the two definitions.
3. **Opening counterattack / gap-reclaim.** Prior day ends with a long candle in one direction; today opens with a gap of at least `0.3 * daily ATR` in the same direction; enter when price reclaims the prior close (counterattack) within the first 60 minutes; stop at the day's extreme so far; trail. Test on XLE, UNG, GLD where overnight gaps are frequent.
4. **Three black crows / three white soldiers off a session extreme.** Short three black crows that start within 2 bars of a new session high (mirror: Chapter 7 soldiers off a session low), with the over-extension guard. Stop above the middle crow's high; trail.
