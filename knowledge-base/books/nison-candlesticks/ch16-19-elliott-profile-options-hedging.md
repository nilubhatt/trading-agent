# Chapters 16-19: Elliott Wave, Market Profile, Options, Hedging

Source: Nison (1991). Ch. 16 Elliott Wave pp. 253-257 (lines 6400-6555); Ch. 17 Market Profile pp. 259-265 (lines 6555-6750); Ch. 18 Options pp. 267-273 (lines 6750-6930); Ch. 19 Hedging pp. 275-279 (lines 6930-7063). Exhibit charts (16.1-16.3, 17.1-17.3, 18.1-18.3, 19.1-19.3) are mostly lost in extraction. A partial Market Profile letter grid from Exh. 17.3 survived but cannot be reliably read. The notes follow Nison's text descriptions.

## Chapter 16: Candlesticks with Elliott Wave (epigraph: "Like both wheels of a cart")

- Elliott's model: five waves with the trend (1, 3 and 5 are impulse waves; 2 and 4 are corrections), then a three-wave correction. It applies on any timeframe, intraday included (p. 253).
- Fibonacci ratios project targets (p. 254): wave 3 ≈ 1.618 × wave 1; wave 4 retraces 38.2% or 50% of wave 3; wave 5 is projected from wave 3 with a Fibonacci ratio. Wave 4 should not overlap the end of wave 1.
- The waves worth trading are **3** (usually the strongest) and the end of **5** (time to reverse positions) (p. 254).
- Wave counts are subjective until the wave is complete. He credits colleague John Gambino for the counts (p. 254).

### Candle reversal at an Elliott/Fibonacci wave target (either, combination)
- **Rules (Nison):** Project the wave target, then wait for a candle reversal signal there.
  - Crude, June 1990 (Exh. 16.2): the wave-3 target was $17.60. On Apr 11 crude fell $1 in the first hour, stopped at $17.35, and the **first hourly bar was a classic hammer**, followed by long white hourly bodies. The daily chart made a piercing pattern (Apr 10-11) (pp. 254-256).
  - Wave 4 should stall under the wave-1 low ($19.95). It stalled under $20 with a harami cross plus tweezers top (p. 256). Within wave 4, the sub-waves showed a shooting star at (a), stopping at an old window, a morning star at (b), and the harami cross/tweezers at (c).
  - Bonds (Exh. 16.3, p. 257): the wave-5 target was 88.08 and the actual low 88.07, with a tweezers bottom of two doji confirmed by volume (see Ch. 15).
- **What it signals:** The end of the wave. Reverse or take profits.
- **Confirmation he asks for:** A candle signal on the daily *or* the intraday chart near the target. For wave 4, failure below the wave-1 extreme.
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Partly. Full wave counting is too subjective to automate, but a simplified **swing-projection** version is codable:
  - Find impulse leg W1 (a zigzag swing ≥ `3 × ATR`) and pullback W2.
  - Project `T3 = W2_end ± 1.618 × |W1|`. Watch the zone `T3 ± 0.3 × ATR` for a counter reversal candle (hammer/shooting star, engulfing, piercing/dark cloud).
  - Use it as a **profit-taking / trail-tightening** rule for trend trades, rather than a counter-trend entry.
  - Overlap rule: if a corrective bounce reaches the W1 extreme, the count is invalid. Cancel.
- **Discretionary parts:** Wave labelling, and the choice among several Fibonacci ratios.

## Chapter 17: Candlesticks with Market Profile (epigraph: "Existing together, thriving together")

- Market Profile basics (pp. 259-261):
  - Each 30-minute period gets a letter (a TPO).
  - The **initial balance** is the first hour's range.
  - A **range extension** is any new high or low beyond the initial balance.
  - The **value area** is where ~70% of the day's volume traded. Brief trade at a price is rejection; prolonged trade with volume is acceptance.
  - An **extreme** is two or more single TPOs at the top or bottom of the profile, excluding the last half hour.
- Initiating vs responsive activity, relative to the prior day's value area (p. 261):
  - Buying above it = initiating (aggressive). Selling above it = responsive.
  - Selling below it = initiating. Buying below it = responsive.
  - **Trade in the direction of the initiating side unless price is quickly rejected.** Initiating selling below the prior value area on expanding volume is bearish.
- Parallels with candles (p. 265):
  - Widening value areas ~ lengthening real bodies (healthy trend).
  - Shrinking value areas ~ advance-block/stalled patterns (fading momentum).
  - A small value area after a strong move ~ a star.
  - A hammer's lower shadow ~ a buying extreme. A shooting star's upper shadow ~ a selling extreme.

### Bearish candle confirmed by Market Profile (bearish, combination)
- **Rules (Nison):**
  - Bonds (Exh. 17.2, pp. 261-263): a doji on Jul 2 had a small value area, light volume (132,000 vs 303,000) and range extension both ways (tug of war). The **hanging man** on Jul 3 had light volume, which discounted its upside extension and high close. A top was confirmed only on Jul 5 (new highs "advertising for sellers", then a sell-off into the close near the low) and on Jul 6, which opened below the prior value area (initiating selling) with higher volume and a selling extreme. Lesson: a hanging man is bearish only after what follows confirms it.
  - Cotton (Exh. 17.3, pp. 263-265): rising prices with **shrinking value areas** and falling TPO counts led into a **shooting star**. Its upside range extension got no follow-through and it closed weak. The next open was an initiating selling extreme below the prior value area.
- **What it signals:** Confirmation of the candle top by the auction structure.
- **Confirmation he asks for:** The next session opening below the prior value area with initiating selling.
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Yes. We can build a volume profile from 1-minute bars (volume by price, 30-min periods).
  - Prior-day value area: VAH/VAL = the 70% volume band around the point of control (POC).
  - Short setup:
    - The prior day ended with a daily-bar hanging man, shooting star or doji near a multi-day high.
    - Today opens below the prior VAL, or falls back below it within the first 30 minutes.
    - The first-hour volume is above its 20-day average.
    - Short on the first 5-min bearish candle (bearish engulfing, shooting star) that fails to reclaim VAL.
    - Stop: above VAL + `0.2 × ATR(5m)`, or above the session high.
    - Target: prior-day POC/VAL extension, then trail. Flat by the close.
  - Long setup: mirror it.
  - Intraday extension: track today's developing value-area width. Value areas narrowing over 3+ days while price rises = "stall" flag.
- **Discretionary parts:** Profile-day typing (not covered by him), and "quick rejection".

## Chapter 18: Candlesticks with Options (epigraph: "If there is a lid that does not fit, there is a lid that does")

- Options give staying power (risk is limited to the premium), profit from sideways markets, flexibility and occasional leverage (p. 267). Volatility can move premiums more than price does. Historic vs implied volatility explained (pp. 268-269).
- Candle reversal signals used for **volatility timing** (pp. 269-271):
  - After a strong trend has pushed volatility unusually high, a "truce" pattern (harami, counterattack lines, others from Ch. 6) suggests a move into a range, so sell volatility or exit long-volatility trades.
  - After a quiet range with low volatility, a reversal pattern (especially a confluence) suggests a new trend and rising volatility, so buy volatility.
  - Examples: silver (Exh. 18.1), a doji after a long white candle plus three black crows, then volatility expanding into the sell-off, and a harami cross ending it with volatility contracting. Sugar (Exh. 18.2), a hammer undercutting support plus a tweezers bottom at low implied volatility, then the rally came with expanding volatility.
  - Candles seem to work better with historic than implied volatility, and the shifts are short-term.
- **Counter-trend top picking with limited risk** (pp. 271-273): cocoa, a wave-5 target near $1,520, and a bearish engulfing after a $1,541 high. He bought $1,400 puts rather than shorting futures. He notes he would have preferred to liquidate longs, since the major trend was still up.

### Candle "truce" pattern → volatility contraction; reversal from a quiet range → volatility expansion (either, technique)
- **Rules (Nison):** As above.
- **What it signals:** A regime change in realised volatility.
- **Confirmation he asks for:** A confluence of reversal signals for the expansion case.
- **Entry, stop and exit guidance he gives:** None given.
- **Codable for our intraday ETF bot:** Partly. Options don't apply (we trade shares), but the volatility forecast can drive **risk settings**:
  - Contraction case: after a harami or counterattack following a run where `ATR(14)` > 1.5 × its 50-bar median, expect lower volatility. Tighten trailing stops and prefer mean-reversion targets.
  - Expansion case: after a reversal pattern breaking out of a range where ATR is at a 20th-percentile low, expect expansion. Keep the stop at the pattern extreme, but use a wider trail (e.g. 1.5 ATR) to let the move run.
  - Constant $100 risk means share count = 100 / stop distance in either case.
- **Discretionary parts:** All the volatility trade construction, which does not apply to us.

### Counter-trend reversal: prefer exiting to opening against trend (either, rule)
- **Rules (Nison):** Top picking is risky. Use a limited-risk vehicle. Ideally use a counter-trend signal to exit with-trend positions (p. 273).
- **Codable for our intraday ETF bot:** Yes, as a rule. Counter-trend candle signals close positions. If we test counter-trend entries at all, use half the risk ($50) and a hard stop at the pattern extreme.

## Chapter 19: Hedging with Candlesticks (epigraph: "Take all necessary precautions")

- Hedgers scale their hedge percentage up or down. Candle reversals help time when to place, add to, reduce or lift a hedge (pp. 275-276). A hedge isn't a profit strategy.
- **Candles signal earlier than Western reversal definitions.** The Western "reversal session" needs a new high, then a close below the prior close. A bearish engulfing whose black candle makes **no new high** still counts in candlesticks (soybeans weekly 1988, Exh. 19.1, pp. 276-277). Other cues in that example:
  - A window down in 1989 meant add to short hedges.
  - A piercing pattern meant reduce short hedges, or start long hedges.
- Cocoa weekly (Exh. 19.2, p. 277): a bullish engulfing plus tweezers bottom plus bullish belt hold closing at its high, which engulfed the prior **five** candles. Later a harami cross (long white then doji) meant scale back long hedges.
- Crude daily (Exh. 19.3, pp. 277-279):
  - A hammer on Jul 5 had **gapped under prior lows**, so it was not bullish without confirmation in the next few sessions.
  - A bullish engulfing covering **two** black bodies then confirmed it, giving an extra-important signal.
  - Momentum made higher lows at price lows A, B and C (positive divergence).
  - A falling wedge broke upward as momentum crossed above zero. Wedge target = the wedge's start ($19-20). Add to the hedge on the break.
  - Note: the text says "rising wedge" in the last sentence but "falling wedge" earlier. The falling wedge is clearly meant.
  - Lesson: candles give the early warning, Western tools confirm, and more confirming signals raise reliability.

### Scale position size with signal confluence (either, rule)
- **Rules (Nison):** Start a partial position on the first candle signal. Add as further confirmation arrives (engulfing confirming a hammer, momentum divergence, wedge break with momentum > 0). Reduce on an opposite candle (harami cross, piercing).
- **What it signals:** Rising confidence in the trend change.
- **Confirmation he asks for:** Western tools after the candle (momentum, wedge breakout).
- **Entry, stop and exit guidance he gives:** Wedge target = the start of the wedge. A hammer that gaps below prior lows needs confirmation first.
- **Codable for our intraday ETF bot:** Yes.
  - Pyramid within the $100 risk budget: tranche 1 ($40 risk) on the first reversal candle; tranche 2 ($30) on a confirming engulfing or a close above the signal high; tranche 3 ($30) on an oscillator confirmation (e.g. MOM(10) crossing 0).
  - All tranches share one stop below the pattern low, so total risk never exceeds $100.
  - Scale out half on an opposite harami cross or engulfing.
  - "Gap-down hammer" rule for intraday: a hammer whose low undercuts the prior swing low by more than `0.5 × ATR` requires a confirmation bar (white bar closing above the hammer high) before entry.
- **Discretionary parts:** The wedge geometry.

## Ideas for strategies
1. **Volume-profile open filter (Ch. 17).** Take shorts (longs) only when the session opens below (above) the prior day's value area, entering on the first 5-min bearish (bullish) reversal candle that fails at VAL (VAH). Compare against the same candle entries without the filter.
2. **Confluence pyramiding (Ch. 19).** Split the $100 risk into tranches added on successive confirmations under a shared stop. Compare against an all-in entry at the first signal.
3. **Fib-projection profit-taking (Ch. 16).** For trend trades, tighten the trail to the prior bar's extreme when price reaches a 1.618 projection of the first impulse leg *and* a counter reversal candle forms. Measure giveback vs a fixed ATR trail.
