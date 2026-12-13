# Part Two Introduction: The Rule of Multiple Technical Techniques

Source: Nison (1991), pp. 171-176 (extracted text lines ~4421-4603). Motto, roughly: what all eyes see and all fingers point to.

- Candles alone are useful. They become much more significant when they **confirm a Western technical signal** (or vice versa). His example: a bullish belt-hold line that lands on a long-term support line gives two reasons to be bullish (p. 172).
- He borrows Arthur Sklarew's "Rule of Multiple Techniques": **the more technical indicators that cluster at the same price area, the better the odds of an accurate forecast** (p. 172).
- Chapters 11-17 pair candles with trendlines, retracements, moving averages, oscillators, volume and so on. Chapter 10 applies the rule within candles themselves.
- Every forecast comes with an **invalidation price** where he admits he is wrong. In the gold example, a close above $433 would have reversed his bearish view (p. 174).
- "The market is never wrong" sidebar (p. 175): don't impose an opinion; be a trend follower, not a trend predictor; wait for the trend to turn before acting on a view.

Missing figures: Exhibits II.1 (gold weekly) and II.2 (sugar daily) are only captions and axis fragments. The extraction mislabels them "EXHIBIT 11.1/11.2" on pp. 173 and 176; they are the Part Two exhibits.

### Rule of Multiple Techniques (price-level confluence) (either, technique, n/a)
- **Rules (Nison):** look for several *independent* techniques that point to the same price zone. Two worked examples, neither using candles:
  - **Gold, late 1989 (pp. 173-174):** projected resistance at $425-433 while gold was near $380. The four inputs: (1) 50% retracement of the 1987 high ($502) to the 1989 lows ($357) = $430; (2) a double-bottom measured move = $425 (height from the lows to the intervening high, added to that high); (3) the late-1988 high at $433; (4) an Elliott fourth-wave limit at the early-1988 first-wave low, $425. Gold peaked at $425.
  - **Sugar, May 1990 (pp. 174-175):** expected a bounce from $.14 (bottom of a year-long weekly bull channel and Feb/Mar lows), but capped by resistance at $.1515-.1520. The four inputs: (1) multi-tested old support from March-April, expected to act as resistance once broken; (2) the 65-day moving average near $.1515 (he says he finds it useful in many markets); (3) the psychological $.15 level (highs in January, a gap in March); (4) a "Fibonacci 32%" retracement of $.1627 to $.1444 = $.1514. The rally high was $.1505. Note: the arithmetic matches **38%**, not 32% (0.382 × 183 points + 1444 ≈ 1514), so "32%" is likely a typo in the book or the extraction.
- **What it signals:** where support or resistance is most likely to hold.
- **Confirmation he asks for:** the market's reaction at the zone. In Part Two, that reaction is the candle signal.
- **Entry, stop and exit guidance he gives:** set an invalidation price just beyond the zone (a close above $433 for gold). Use stops always. His "DISCIPLINE" rules (p. 176 notes): don't forget old support/resistance (polarity); "if...then" (stay only if the market behaves as expected, otherwise exit); stops always; intraday technicals matter; pace trades to market conditions; the more indicators the better; never trade believing the market is wrong.
- **What makes it stronger or weaker:** more independent techniques in a tighter zone are stronger.
- **Codable for our intraday ETF bot:** Yes. This is the core framework.
  - Build a **level set** per session from sources such as these:
    - `PDH`, `PDL`, `PDC` (prior day high, low, close)
    - `ORH`, `ORL` (opening range over the first `or_min = 30` minutes)
    - Overnight/premarket high and low, if the data has them
    - Intraday pivot highs/lows (`k=3` bars each side on 5-minute bars, last 2 sessions)
    - Unfilled windows (Ch. 9)
    - Change-of-polarity levels (Ch. 11)
    - Session VWAP
    - A slow MA as Nison's 65-day analogue: 65-period MA on 5-minute bars ≈ 5.4 hours, or the daily 20/50 SMA
    - 50% / 38.2% / 61.8% retracements of the current session's swing (Ch. 12)
    - Round numbers (whole dollars for SPY/QQQ, $0.50 for UNG and other sub-$30 names)
  - Cluster levels: sort them, then merge any within `cluster_tol = 0.15 * ATR14_5m` (or 0.05% of price) into a zone `[min, max]`. Score = number of *distinct source types* in the zone (two pivots count once).
  - A zone with `score >= min_score` (default 2; test 3) is "confluent".
  - Invalidation: a 5-minute close beyond the zone edge by `inval_buf = 0.1*ATR` cancels the setup.
  - Trend filter from "market is never wrong": optionally trade only in the direction of the higher-timeframe trend (e.g. a 15-minute EMA50 slope, or price vs daily open), and treat counter-trend signals as exits for existing positions instead of new entries. Nison applies exactly this split in Ch. 11.
- **Discretionary parts:** Elliott counts; which retracement anchors to use; how to weight sources.

---

# Chapter 10: A Confluence of Candlesticks

Source: Nison (1991), pp. 177-183 (extracted text lines ~4604-4735). Motto, roughly: add caution to caution.

- When several candle lines or patterns cluster at the same price area, that area becomes an important turning point (p. 177).
- A single candle can carry several signals at once. Exhibit 10.3 (Fujitsu): one line is a shooting star, a harami (its body sits inside the prior long white body) *and* a failure at the February high of 1600 (pp. 177-178).
- Patterns nest: a hanging man that is also the star of an evening star (Exhibit 10.6) is "a bearish candlestick signal within a bearish candlestick signal" (p. 178).
- A candle-confluence zone keeps its importance later, often with polarity flipped. Copper's $1.12 top (Exhibit 10.7) later held as support (pp. 181-183).
- Typical top clusters: hanging man + doji (+ shooting star); hanging man + harami + shooting star + tweezers top; hanging man + doji + dark-cloud cover. Typical bottom clusters: hammer + bullish engulfing + tweezers bottom; tweezers bottom + belt hold.

Missing figures: all exhibit charts (10.1-10.8) came through only as labels and axis fragments. The text of Exhibit 10.2's description is complete, but its chart is missing. Dates and prices below come from the prose only.

### Candlestick confluence cluster (either, reversal, technique, typically 2-5 candles)
- **Rules (Nison):** two or more candle reversal indications at the same price area within a short window, a few sessions up to a few weeks. Examples:
  - **10.1 crude:** a hanging man, then a doji right after (top). At the bottom: a hammer, a bullish engulfing pattern the next day, and a few days later a retest that held the hammer's low (tweezers bottom) (p. 177).
  - **10.2 bonds:** a hanging man, a doji and a shooting star (the "coup de grâce") ended a rally that had started with a hammer.
  - **10.4 Exxon weekly:** tweezers bottom, bullish engulfing and hammer within a few weeks.
  - **10.5 sugar:** a doji star, then three hanging men with a shooting star between the first two.
  - **10.7 copper (pp. 178-182):** within three sessions at $1.12 there were four bearish indications. A long white candle was followed by a hanging man (which also formed a harami), then a shooting star failed at the same high, so the three nearly equal highs made a tweezers top. $1.12 then capped the mid-June rally. Broken upward on June 28, it became support. A doji after a long white candle followed, then two black candles in a lateral band, but their lows held the old $1.12 resistance as support.
  - **10.8 British pound weekly:** a hanging man, a doji and a dark-cloud cover within a month at the top. The window opened on the selloff became resistance on the next rally. The bottom came with a tweezers bottom plus a bullish belt-hold; a small lower shadow was tolerated (p. 183).
- **What it signals:** a more reliable turning point than any single pattern.
- **Confirmation he asks for:** subsequent price respecting the level. In 10.1 the retest held the hammer low; in 10.7 the later rally failed at $1.12.
- **Entry, stop and exit guidance he gives:** none explicit in this chapter. The implied invalidation is the cluster's extreme: the bears "could not" break the support, and "until that support broke" the up-move stood (p. 183).
- **What makes it stronger or weaker:** more distinct signals; nearly identical highs or lows (tweezers); a later retest that holds. Nison treats a doji after a long white candle as a top signal, but it failed in 10.7 because it sat on converted support. That shows a candle signal *against* a polarity level is weaker.
- **Codable for our intraday ETF bot:** Yes.
  - Maintain per-bar boolean pattern detectors (definitions in Ch. 4-8 notes; drafts here). Bearish: hanging man, shooting star, gravestone, doji after an uptrend, bearish engulfing, dark-cloud cover, evening star, bearish harami / harami cross, tweezers top. Bullish: mirror images.
  - **Confluence score** at bar t, bearish side: `S_bear(t) = number of distinct bearish pattern types that completed in bars [t - win + 1, t]` whose extreme (high) lies within `zone_tol` of `Z = max(high[t-win+1..t])`. Defaults `win = 6` bars (30 minutes), `zone_tol = 0.15*ATR`. One bar can count for several types (Exhibit 10.3).
  - Signal when `S_bear >= 2` (test 3). Trigger short on a close below the lowest low of the cluster's bars, or below the last signal bar's low. Stop = `Z + buffer` (cluster high). Size = `floor(100/(entry-stop))`. Trailing exit.
  - Store `Z` as a level for later sessions and polarity flips (Ch. 11 change of polarity).
  - 5-minute caution: candle patterns are much more frequent on 5-minute bars, so require the range filters from Ch. 8 and at least one pattern that is not a doji.
- **Discretionary parts:** how close is "the same price area"; which imperfect patterns to accept (he accepts belt-holds with small shadows, near-doji).

### Tweezers top / bottom (as used in this chapter) (either, reversal, 2+ candles)
- **Rules (Nison):** two or more candles with matching highs (top) or lows (bottom), not necessarily consecutive (the 10.1 tweezers bottom came "a few days later"). Defined in Ch. 6 (not this part). Here it is always one *component* of a confluence, not a standalone signal.
- **What it signals:** a level successfully defended.
- **Confirmation he asks for:** used as confirmation for other patterns.
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** stronger when combined with a hammer/engulfing (bottom) or hanging man/shooting star (top).
- **Codable for our intraday ETF bot:** Yes. Tweezers top at t: there exists j in `[t-tw_lb, t-1]` with `abs(high[t]-high[j]) <= tw_tol`, and `high[t]`, `high[j]` both ≥ every high between them. Defaults `tw_lb = 12` bars, `tw_tol = max(2 ticks, 0.05*ATR)`. Mirror for bottoms with lows.
- **Discretionary parts:** tolerance for "matching".

### Single candle with multiple roles (either, reversal, 1-2 candles)
- **Rules (Nison):** Exhibit 10.3. A long white body, then a small body with a long upper shadow inside the prior body: shooting star + harami, with its high failing at a prior high (p. 178).
- **What it signals:** strong top.
- **Confirmation he asks for:** none stated.
- **Entry, stop and exit guidance he gives:** none given.
- **What makes it stronger or weaker:** each extra role (pattern, or Western level) adds weight.
- **Codable for our intraday ETF bot:** Yes. Falls out of the confluence score, which counts every type a bar satisfies plus a Western level within `zone_tol` (see Ideas #1).
- **Discretionary parts:** none beyond pattern thresholds.

---

## Ideas for strategies

1. **Candle signal at a confluent level (Nison's Part Two core rule).** Build session levels (PDH/PDL/PDC, ORH/ORL after 30 minutes, 5-minute pivot highs/lows from the last 2 sessions, VWAP, round numbers, unfilled gap edges). Cluster them within 0.15 ATR and keep zones with ≥2 distinct sources. **Short** when price enters a resistance zone (the bar's high inside `[zone_lo - 0.1ATR, zone_hi + 0.1ATR]`) after an approach from below, *and* a bearish candle signal completes on that bar or the next (shooting star, gravestone, hanging man, bearish engulfing, dark cloud, doji after a long white bar with confirmation). Entry: a break of the signal bar's low within 3 bars, otherwise cancel. Stop: `max(signal high, zone_hi) + 0.1ATR`. Size $100/risk. Exit: trail behind 2-bar highs once at +1R, or a 2-ATR chandelier; flat by 15:55. Mirror for longs. Ablations: candle only, level only, both. This directly tests the "rule of multiple techniques".
2. **Candle-confluence score.** Count distinct bearish (bullish) pattern types completing within 6 bars at the same high (low) within 0.15 ATR. Trade only when the score is ≥2 (and ≥3 as a variant), with the stop beyond the cluster extreme. Measure the forward edge versus score to see whether "more is better" holds intraday.
3. **Confluence zone polarity retest (copper $1.12 idea).** Store the extreme of any morning cluster with score ≥2 as a level. If price later closes beyond it (two consecutive 5-minute closes, per Nison's "beachhead" idea in Ch. 11), go long on a pullback that holds the old resistance with a bullish candle. Stop below the level minus a buffer. Trailing exit.
4. **Counter-signal filter.** When a bearish candle signal forms right *on* a just-converted support level (as the doji in 10.7 did), skip it. Test whether this filter improves the plain doji-at-top short from Ch. 8.
