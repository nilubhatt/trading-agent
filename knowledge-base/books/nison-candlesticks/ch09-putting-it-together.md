# Chapter 9: Putting It All Together

Source: Nison (1991), pp. 165-169 (extracted text lines ~4314-4420). Motto, roughly: even a great ocean fills one drop at a time.

- This chapter is a visual review. Three charts (wheat May 1990, crude oil June 1990, bonds June 1990, all daily) have numbered candle signals, and Nison gives his reading of each (pp. 165-169).
- He stresses that interpretation is **subjective**: "no concrete rules, just general guidelines" (p. 165). His example: a hammer-like line whose lower shadow is only 1.5x the body. A purist ignores it; others cover shorts on it; others wait one more session.
- Recurring themes: a signal is judged by the **next session** (confirmed or not); patterns often stack (a hanging man that is also part of a tweezers top and bearish engulfing); windows (gaps) act as later support or resistance; reversal patterns that retest prior lows or highs matter more.
- Candles can flag a reversal that Western bar analysis misses. One example is a bearish engulfing pattern that makes no new high, so it is not a Western "reversal day" (p. 169).

Missing figures: the three exhibit charts (9.1-9.3) did not come through, so the numbered locations can't be checked. These notes rely only on Nison's numbered commentary. Most patterns referenced are defined in Chapters 4-7 (not in this part).

---

### Confirmed inverted hammer (bullish, reversal, 2 candles)
- **Rules (Nison):** an inverted hammer after a decline, "confirmed the next session by a higher opening and white candlestick" (Exhibit 9.1 #1, #8; Exhibit 9.2 #6) (pp. 166-167).
- **What it signals:** bottom; start of a rally. In Exhibit 9.1 #8 it was also part of a morning star. In 9.2 #16 it also formed a tweezers bottom.
- **Confirmation he asks for:** next session opens higher and is white.
- **Entry, stop and exit guidance he gives:** none given in this chapter.
- **What makes it stronger or weaker:** stronger as part of a morning star or tweezers bottom. Weaker if the following rally runs into a window's resistance (9.2 #17: the rally failed at an open window).
- **Codable for our intraday ETF bot:** Yes.
  - Inverted hammer at bar t, after a decline (`close[t] < EMA20` and drop >= 2 ATR over 12 bars): `upper_shadow >= 2*body`, `lower_shadow <= 0.1*range`, `body <= 0.35*range`.
  - Confirmation bar t+1: `open[t+1] > close[t]` (on 5-minute bars a strict gap is rare, so also allow `open[t+1] >= close[t]`) and `close[t+1] > open[t+1]` and `close[t+1] > high[t]` for a strict version.
  - Long at the t+2 open. Stop `min(low[t], low[t+1]) - buffer`.
- **Discretionary parts:** shadow ratios (see the 1.5x vs 2x remark).

### Hanging man: confirmed vs. unconfirmed (bearish, reversal, 1-2 candles)
- **Rules (Nison):** a hanging man after a rally. Confirmation is a black candle next (9.1 #4), or simply "lack of upside movement" next session (9.1 #7, p. 166). It is **not** confirmed if the next session gaps higher on the open (9.1 #12, p. 167). He calls 9.1 #7 nearly ideal: very long lower shadow, small body, almost no upper shadow.
- **What it signals:** top.
- **Confirmation he asks for:** as above.
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** stronger when it is also the last line of a stalled pattern (9.1 #3), or forms a tweezers top / bearish engulfing with the next black candle (9.1 #4). A doji followed by a hanging man is "not a healthy combination" (9.3 #4-5). Weaker or void if the next bar gaps up.
- **Codable for our intraday ETF bot:** Yes.
  - Hanging man at bar t: `lower_shadow >= 2*body`, `upper_shadow <= 0.1*range`, `body <= 0.35*range`, `range >= 0.8*ATR`, after an uptrend / near a session high.
  - Confirmed if bar t+1 satisfies `close[t+1] < close[t]` and `high[t+1] <= high[t]`.
  - Void if `open[t+1] > high[t]` (gap above).
  - Short on confirmation. Stop `high[t] + buffer`, trailing exit.
- **Discretionary parts:** "lack of upside movement" is fuzzy. The draft uses "no new high and lower close".

### Bearish engulfing with no new high (bearish, reversal, 2 candles)
- **Rules (Nison):** after a harami showing indecision, a black candle engulfs the prior real body, even though the black day made no new high (9.3 #8, p. 169).
- **What it signals:** sellers took control. Candles flag a reversal that a Western bar chart would not call a reversal day.
- **Confirmation he asks for:** none stated.
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** follows a harami (indecision giving way to conviction).
- **Codable for our intraday ETF bot:** Yes. `close[t-1] > open[t-1]`, `open[t] >= close[t-1]`, `close[t] <= open[t-1]`, `close[t] < open[t]`, with no requirement `high[t] > high[t-1]`. Optional context flag: a harami at t-2/t-1. Stop `max(high[t-1], high[t]) + buffer`.
- **Discretionary parts:** trend context.

### Piercing pattern variant (bullish, reversal, 2 candles)
- **Rules (Nison):** the classic piercing pattern has the white candle open below the prior black day's *low*. His variant (9.1 #11, p. 167) opens only below the prior *close*, then rallies well into the black body. In 9.1 #14 the classic version's white day was also a bullish belt-hold closing on its high, and it retested the lows of #11.
- **What it signals:** bottom.
- **Confirmation he asks for:** none stated.
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** stronger when it retests a prior low successfully, and when the white day is a belt-hold.
- **Codable for our intraday ETF bot:** Yes, and well suited to 5-minute bars, where opening below the prior *low* almost never happens. Bar t-1 black with `body >= 0.6*range`. Bar t: `open[t] <= close[t-1]`, `close[t] > (open[t-1]+close[t-1])/2`, `close[t] < open[t-1]`. Stop `min(low[t-1], low[t]) - buffer`.
- **Discretionary parts:** "well into" the body (the draft uses the 50% midpoint, as in the classic rule).

### Window (gap) as later support/resistance (either, technique, n/a)
- **Rules (Nison):** a window "should mean resistance" after a down-gap (9.2 #3, #15). A later tweezers top stopped exactly at that window (9.2 #5). A later rally failed at an open window (9.2 #17). Once price pushed through the window, the resistance was overcome (9.2 #6).
- **What it signals:** gap zones are S/R.
- **Confirmation he asks for:** a candle reversal at the window (tweezers top).
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** a candle top signal right at the window.
- **Codable for our intraday ETF bot:** Partly. On intraday ETFs the main window is the **opening gap** versus the prior day's range. Gap-down window (only if `high_firstbar < low_prevday`): resistance zone = `[high_firstbar, low_prevday]`. Gap-up window (only if `low_firstbar > high_prevday`): support zone = `[high_prevday, low_firstbar]`. Optionally use `open_today` instead of the first bar's extreme for a looser gap definition. For intraday 5-minute windows (`low[t] > high[t-1]`), keep a list of unfilled windows for the session. Signal: a bearish candle pattern whose high lies inside a down-window zone means short, with stop above the zone top. Invalidation is a close above the zone (window filled/closed).
- **Discretionary parts:** whether a partially filled window still counts.

### Stacked signals and retests (either, technique, n/a)
- **Rules (Nison):** throughout the chapter, the strongest readings combine signals. A harami then a hammer (9.2 #8-9: "added proof"). A morning star that is also a successful retest of last week's lows (9.2 #4). A three Buddha top built from three highs (9.2 #12). Some variants are accepted, such as a morning star whose third candle is not a long white body but pushes well into the first candle (p. 167).
- **What it signals:** see Chapter 10 (confluence).
- **Confirmation he asks for:** the next session.
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** more signals, plus a retest of a known level.
- **Codable for our intraday ETF bot:** Yes, via the confluence score in Ch. 10.
- **Discretionary parts:** acceptance of imperfect patterns; Nison is explicit that this is judgment.

---

## Ideas for strategies

1. **Threshold sensitivity study (Nison's 1.5x vs 2x remark).** For hammer, hanging man and inverted hammer, sweep `shadow_mult` in {1.5, 2, 3} and `doji_frac` in {0.05, 0.1, 0.15} on 5- and 15-minute bars per ETF. Measure forward returns with and without next-bar confirmation. This turns the chapter's "subjective" warning into chosen parameters.
2. **Confirmation-gated hanging man short.** Short only when the next bar makes no new high and closes lower. Skip if the next bar opens above the hanging man's high. Stop above the high, trailing exit. Compare against the unconfirmed version.
3. **Opening-gap window fade.** On a gap-down day, when price rallies into the gap zone (prior day low to today's first-bar high) and prints a bearish 1-2 bar candle pattern (shooting star, bearish engulfing, tweezers top within 0.05 ATR), short. Stop is a close above the prior day low plus a buffer; the target or trail aims at a retest of the session low. Mirror for gap-ups.
