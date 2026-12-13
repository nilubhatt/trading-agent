# Chapter 5: Stars

Source: Steve Nison, *Japanese Candlestick Charting Techniques* (1991), Chapter 5, book pages 55-78 (extracted text lines 1711-2280; the extraction mislabels the chapter heading as "Chapter 3"). Notes are paraphrased; short phrases in quotes are Nison's.

- A **star** is a small real body whose body gaps away from (does not overlap) the long real body before it; its colour does not matter. It marks a stalemate after one side was in control, so the prior trend has lost force (p. 55).
- Stars are building blocks of four reversal patterns: morning star, evening star, doji star (and its morning/evening forms), and shooting star. The inverted hammer is treated here only because it looks like a shooting star (p. 56, 75).
- For three-candle stars, the **key test is how deep the third candle's body pushes into the first candle's body**; the second gap (star to third candle) is ideal but rare and not needed (p. 57, 61).
- A doji star is a stronger warning than a small-body star, but needs the **next session to confirm**; a following candle that continues in the old trend direction with a gap cancels it (p. 64-65).
- Nison repeatedly says to judge stars in **context**: after a real trend, at resistance/support, or at the edge of a congestion band. A shooting-star shape mid-range means little (p. 62, 70-72).
- **Equities need looser gap rules** because stocks often open at or near the prior close (p. 67-68). This is directly relevant to 5-minute bars, where each bar opens at about the prior bar's close.

Missing figures: every pattern diagram in this chapter (Exhibits 5.1-5.3, 5.7, 5.8 island-top comparison, 5.13-5.16, 5.23, 5.31) and all chart examples (5.4-5.6, 5.9-5.12, 5.17-5.22, 5.24-5.30, 5.32-5.33) came through only as captions or axis debris. The rules below are taken from the text; where the text says only "see Exhibit", that is flagged.

## Common conventions used in the "Codable" drafts (ours, not Nison's)

- Bar `t` is the signal bar (last bar of the pattern). `O,H,L,C` per bar; `body = |C-O|`, `range = H-L`, `bodyTop = max(O,C)`, `bodyBot = min(O,C)`.
- `ATR = ATR(14)` on 5-minute bars. `long_body`: `body >= k_long * ATR` (default `k_long = 0.9`) **and** `body >= 1.5 * median(body, 20)`. `small_body`: `body <= k_small * ATR` (default 0.3) and `body <= 0.4 * body` of the reference long candle. `doji`: `body <= 0.1 * range` (and `range > 0`).
- `downtrend(t, L=6, m=1.5)`: `C[t-L] - L_min(t-L..t) >= m*ATR` and `C[t] < EMA20`; `uptrend` mirrored. (Six 5-minute bars = 30 minutes.)
- `body_gap_tol = 0.05 * ATR`: on intraday bars, treat a body as "gapping away" if it does not overlap the prior body by more than this tolerance (Nison's equity latitude, p. 67-68). A **true** body gap is only expected on the day's first bar versus the prior day's last bar.
- Risk: `shares = floor(100 / |entry - stop|)`, with `|entry - stop| >= 0.25*ATR` enforced. No new entries after 15:30 ET; flat by 15:55 ET.

---

### Star (either, reversal, 2 candles)
- **Shape rules (Nison):** a long real body followed by a small real body that gaps away from it, i.e. the star's body does not overlap the prior body (above it in an uptrend, below it in a downtrend). Colour of the star is irrelevant. A star in a downtrend is sometimes called a "rain drop" (p. 55).
- **What it signals:** the controlling side has lost force; equilibrium between buyers and sellers; the market is "vulnerable" to a turn (p. 55).
- **Confirmation he asks for:** a star is a warning; the completed morning/evening star (third candle) or the next session's action is the confirmation.
- **Entry, stop and exit guidance he gives:** none given for the bare star.
- **What makes it stronger or weaker:** a doji instead of a small body makes it stronger (doji star). Appearing after a long candle in a clear trend matters.
- **Codable for our intraday ETF bot:** Partly, as a setup/arming condition, not a trade. `star_up(t)`: `uptrend(t-1)`, `long_body[t-1]` white, `small_body[t]`, `bodyBot[t] >= bodyTop[t-1] - body_gap_tol`. Mirror for `star_down`. Use it to arm a morning/evening star or to tighten trailing stops on open positions.
- **Discretionary parts:** "long" and "small" are undefined in the book; what counts as a trend.

### Morning star (bullish, reversal, 3 candles)
- **Shape rules (Nison):** in a downtrend: (1) a tall black real body; (2) a small real body that gaps lower (any colour); (3) a white real body that moves "well within" the first candle's black body. Ideal: a gap before and after the star's body, but the second gap is rare and its absence does not weaken the pattern much (p. 56-57). Variations with more than one star (three small bodies) still count (p. 57, Exhibit 5.6).
- **What it signals:** the bulls have seized control; a bottom reversal (p. 56).
- **Confirmation he asks for:** the third white candle is itself the confirmation. In one example, an inverted hammer followed by a short white candle was "not quite" a morning star because the third white body was too short (p. 76).
- **Entry, stop and exit guidance he gives:** none explicit. Examples show the rally ending at a later bearish signal (dark-cloud cover), i.e. hold until an opposing candle signal (p. 57).
- **What makes it stronger or weaker:** stronger with (1) body gaps between candle 1 and the star and between the star and candle 3; (2) candle 3 closing deep into candle 1's body; (3) light volume on candle 1 and heavy volume on candle 3 (p. 63-64). Exhibit 7.9 warns that against a major downtrend a morning star is a reason to cover shorts, not to buy (p. 124-125).
- **Codable for our intraday ETF bot:** Yes.
  - Bars `t-2, t-1, t`. `downtrend(t-2)`; `C[t-2] < O[t-2]` and `long_body[t-2]`; `small_body[t-1]` relative to `body[t-2]` (`<= star_ratio * body[t-2]`, default `star_ratio = 0.35`); star body low relative to candle 1: `bodyTop[t-1] <= C[t-2] + body_gap_tol`; `C[t] > O[t]` and `C[t] >= C[t-2] + penetration * body[t-2]` (default `penetration = 0.5`, "well within").
  - Optional filters: `vol[t] > vol[t-2]` (Nison's volume factor); price at or near a support level (prior day low, opening-range low, VWAP band).
  - Entry: next bar open, or stop-buy above `H[t]`. Stop: below `min(L[t-2..t]) - 0.1*ATR`. Exit: trailing stop (e.g. chandelier `highest_high - 2*ATR`) or opposite candle signal; flat by close.
  - 5-minute adaptation: the "gap lower" on the star is almost never present intraday; use the tolerance rule above. On the first bar of the day, the true gap from yesterday's close can serve as the star gap, with candle 1 = the last 5-minute bar of the prior session (only if that bar is itself a long black body; otherwise skip).
- **Discretionary parts:** whether the decline is a meaningful "downtrend"; whether the major trend is against the trade (p. 124).

### Evening star (bearish, reversal, 3 candles)
- **Shape rules (Nison):** after an uptrend: (1) a long white real body; (2) a star (small body, any colour) whose body gaps above candle 1's body; (3) a black real body that moves "sharply" into candle 1's white body. Ideal has a second gap (star to candle 3) but it is rarely seen and not necessary; the main concern is how far candle 3 intrudes into candle 1 (p. 59-61). His traffic-light analogy: green, yellow, red (p. 59-61).
- **What it signals:** a top reversal. Should be acted on after an uptrend (p. 59). Differs from a Western island top because only the star's **real body** needs to clear candle 1's body, not its low clearing the highs (p. 61).
- **Confirmation he asks for:** candle 3 is the confirmation. A variant without a long white candle 1 and long black candle 3 was still read as a top because the star was a hanging man and the next open was under its body (p. 63).
- **Entry, stop and exit guidance he gives:** none explicit. It is more important after an uptrend but can matter at the top of a congestion band if it confirms another bearish signal or a resistance level; old support becomes new resistance (p. 62-63). An intraday (60-minute) Deutschemark example shows it working across a session boundary (p. 61-62).
- **What makes it stronger or weaker:** same three factors as the morning star (gaps, depth of candle 3 into candle 1, volume light on 1 and heavy on 3) (p. 63-64); coincidence with resistance (p. 62-63).
- **Codable for our intraday ETF bot:** Yes. Mirror of the morning star: `uptrend(t-2)`; white `long_body[t-2]`; `small_body[t-1]` with `bodyBot[t-1] >= C[t-2] - body_gap_tol`; black candle 3 with `C[t] <= C[t-2] - penetration * body[t-2]` (default 0.5). Optional: within `0.25*ATR` of a resistance level (prior day high, opening-range high, round number). Entry: next open or stop-sell below `L[t]`. Stop: above `max(H[t-2..t]) + 0.1*ATR`. Trailing exit.
- **Discretionary parts:** "sharply into" is undefined; deciding whether the market is at the "top of a congestion band".

### Morning doji star (bullish, reversal, 3 candles)
- **Shape rules (Nison):** in a downtrend: a black real body, then a doji that gaps under it (doji star), then a strong white candle that closes "well into" the black body (p. 65). An example with the doji's shadow overlapping the prior black body still counted as a star, because the body test is what matters (p. 65).
- **What it signals:** a potentially meaningful bottom (p. 65).
- **Confirmation he asks for:** wait for confirmation in the next session or two. If instead a black candle gaps under the doji, the bullish case is void (p. 65).
- **Entry, stop and exit guidance he gives:** none beyond the confirmation rule. An example combines it with a failed break of support (new lows not holding) as two reasons to suspect a bottom (p. 67).
- **What makes it stronger or weaker:** the doji makes it more important than a regular morning star (p. 64). Support nearby strengthens it.
- **Codable for our intraday ETF bot:** Yes. As morning star, but bar `t-1` must be `doji` (`body <= 0.1*range`), and `range[t-1] >= 0.3*ATR` to avoid empty bars. Invalidate if bar `t` is black and opens/closes below `bodyBot[t-1]`. Stop below `min(L[t-2..t])`.
- **Discretionary parts:** how "strong" the white candle must be.

### Evening doji star (bearish, reversal, 3 candles)
- **Shape rules (Nison):** in an uptrend: a white real body, a doji that gaps above it, then a long black candle that closes well into the white body (p. 64). Equity examples where the doji did not truly gap were still accepted (p. 67-68).
- **What it signals:** a top; more important than a regular evening star because it contains a doji (p. 64). Back-to-back evening doji stars were especially ominous (p. 68).
- **Confirmation he asks for:** the session after the doji must confirm. If the session after the doji is a white candle that gaps higher, the bearish meaning is negated (p. 64).
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** a doji "during an uptrend is often the sign of an impending top" (p. 64); stronger after a sharp rally.
- **Codable for our intraday ETF bot:** Yes. Mirror of the morning doji star. Negation rule: if bar `t` is white with `O[t] > bodyTop[t-1]`, discard. Stop above `max(H[t-2..t])`.
- **Discretionary parts:** as for the evening star.

### Abandoned baby (either, reversal, 3 candles)
- **Shape rules (Nison):** a doji star with a gap on both sides **where the shadows do not touch**: top version = upside-gap doji followed by a downside-gap black candle; bottom version = downside-gap doji followed by an upside-gap candle. Like a Western island with a doji as the island (p. 65).
- **What it signals:** a major top or bottom reversal (p. 65).
- **Confirmation he asks for:** the pattern includes its own confirmation (third candle).
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** described as very rare / extremely rare (p. 65).
- **Codable for our intraday ETF bot:** Partly. Strict definition (`L[t-1] > H[t-2]` and `H[t] < L[t-1]` for the top) almost never occurs between 5-minute bars. The only realistic intraday version uses the overnight gap: candle 1 = last 5-minute bar(s) of the prior session, candle 2 = a doji first bar whose low is above the prior close's bar high, candle 3 = a later bar whose high is below the doji's low (shadows not touching). A relaxed variant lets the shadows overlap by less than `0.1*ATR`. Treat as a rare high-conviction case of the doji star rule; do not build a standalone strategy on it.
- **Discretionary parts:** none in the definition; its rarity is the issue.

### Shooting star (bearish, reversal, 2 candles)
- **Shape rules (Nison):** after an uptrend, a small real body at the **lower end** of the range with a **long upper shadow**; colour unimportant. The ideal shooting star's body gaps away from the prior body, but several of his examples lack the gap and still work (p. 70-72). The text gives no numeric shadow ratio; the diagram (Exhibit 5.23) is missing from the extraction.
- **What it signals:** a warning of a top; the session's rally could not be held. "Usually not a major reversal signal" like the evening star (p. 70).
- **Confirmation he asks for:** none formally; examples use the following black candle or bearish engulfing to corroborate (p. 76).
- **Entry, stop and exit guidance he gives:** none explicit. The shape must come after an uptrend or at the top of a congestion zone; mid-range it is just an insignificant spinning top (p. 70). Repeated shooting stars failing at the same resistance (soybeans at $6.18) are meaningful even without the gap (p. 71-72).
- **What makes it stronger or weaker:** body gapped above the prior body; failure at a prior high/resistance ("a double whammy", p. 72); appearing in the first bar of a session (an intraday corn example, first hour, p. 72).
- **Codable for our intraday ETF bot:** Yes.
  - `uptrend(t-1)` or `H[t] >= max(H[t-N..t-1])` with `N=12` (new 1-hour high); `upper = H[t] - bodyTop[t]`; `lower = bodyBot[t] - L[t]`; `upper >= us_ratio * max(body[t], 0.05*ATR)` (default `us_ratio = 2.0`); `lower <= 0.25 * range[t]`; `body[t] <= 0.35 * range[t]`; `range[t] >= 0.8*ATR`.
  - Context filter (Nison's): `H[t]` within `0.2*ATR` of a resistance level, or tested-and-failed prior high.
  - Entry: stop-sell below `L[t]` on the next bar (acts as confirmation); cancel after 2 bars. Stop: `H[t] + 0.05*ATR`. Trailing exit.
  - 5-minute adaptation: ignore the body-gap requirement except on the day's first bar.
- **Discretionary parts:** "long" shadow ratio; whether a level is real resistance.

### Inverted hammer (bullish, reversal, 2 candles)
- **Shape rules (Nison):** same shape as a shooting star (long upper shadow, small body at the low end of the range, any colour) but appearing **after a downtrend** (p. 75-76).
- **What it signals:** potential bottom. Logic: if the next session opens above its body, those who sold on the inverted-hammer day are losing and may cover, which can feed a rally (p. 76).
- **Confirmation he asks for:** essential. The next session opening **above the inverted hammer's real body** (larger gap = stronger), or a white candle with higher prices; in one example the next candle was a bullish engulfing line (p. 76). Exhibit 5.33's inverted hammers worked because the next day was stronger (p. 76).
- **Entry, stop and exit guidance he gives:** only the confirmation rule.
- **What makes it stronger or weaker:** size of the confirming gap; becoming part of a morning star (p. 76).
- **Codable for our intraday ETF bot:** Yes (with confirmation). `downtrend(t-1)`; shape as shooting star at bar `t-1`; confirm at bar `t`: `C[t] > O[t]` and `C[t] > bodyTop[t-1] + 0.1*ATR` (intraday substitute for "opens above the body", since the open is pinned to the prior close). On the first bar of the day: `O[t] > bodyTop[t-1]` is the literal rule. Entry: at `C[t]` or stop-buy above `H[t-1]`. Stop: below `min(L[t-1], L[t])`. Trailing exit.
- **Discretionary parts:** none major beyond trend definition.

---

## Ideas for strategies

1. **Intraday morning/evening star at a level.** On SPY/QQQ/IWM 5-minute bars, take morning stars only within `0.25*ATR` of the prior day's low, the opening-range low or VWAP minus 2 standard deviations (mirror for evening stars at highs). Require `penetration >= 0.5` and `vol[t] > vol[t-2]`. Stop beyond the pattern extreme; trail at 2 ATR. Compare against the same rule without the level filter to test Nison's "context" claim.
2. **Shooting-star failure at a tested high.** Count touches of a level (high within `0.15*ATR` of the session high). On the 2nd+ test, a shooting star followed by a break of its low triggers a short; stop above the shadow. Mirrors his repeated $6.18 failures (p. 71-72). Test on XLK, XLF, GLD.
3. **Doji-star with next-bar confirmation vs. negation.** After a doji star in a trend, enter only if bar `t+1` closes past the midpoint of candle 1 in the reversal direction; if bar `t+1` instead continues the old trend past the doji body, enter **with** the trend (Nison's negation rule, p. 64-65). Measure both legs separately.
4. **Opening-gap star.** Use the true overnight gap: if the prior session ended in a long candle trend and the first 5-minute bar is a small body/doji gapped beyond the prior close, trade the break of that bar's range in the reversal direction. This is the one place the literal star gap exists intraday; test on UNG and XLE where overnight gaps are larger.
