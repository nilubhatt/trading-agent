# The surefire folly of trading with Technical Analysis Indicators

- URL: https://www.brookstradingcourse.com/how-to-trade-manual/technical-analysis-indicators/
- Published: November 8, 2020 (metadata: last modified May 23, 2022). Author: Al Brooks.
- Citation id: **Brooks site, How To Trade Manual: The surefire folly of trading with Technical Analysis Indicators**
- Read as text on the public site (free chapter), Dec 16 2026. The two EURUSD chart images were not seen.
- Status: read

## Brooks
- Beginners meet indicator-heavy ads and assume complex screens are needed. TV professionals talk
  about old highs and trend lines, not indicators. Most profitable traders read price action, focused
  on support and resistance and on how price behaves when it reaches them.
- **Basic breakout handling:** in a strong bull breakout, traders buy at the market and hold until
  price reaches resistance, where they take partial or full profits; in a strong bear breakout they
  take profits at support.
- Every indicator is derived from price; he calls indicators a "crutch" that hides the chart. Traders
  must take responsibility instead of relying on an indicator or guru.
- His own chart: price plus a **20-bar EMA** only. Not strictly needed, but he uses it because it acts
  as support and resistance and shows trades he might otherwise miss. Most successful traders use
  something similar; some add tick/volume charts or one or two indicators.
- The best traders know the many forms support and resistance take and what a test looks like when it
  is likely to succeed.
- Stronger buying pressure makes an up move more likely, whether price is at support (after a
  pullback) or has reached resistance; selling pressure is the mirror.
- "Price is truth"; the skill takes a long time; good trading is mostly boring waiting.

## Ours (interpretation, not Brooks)
- Confirms the one-indicator design: 20-bar EMA (5-minute, and the 60-minute EMA projected; see
  day-trading-setup). No oscillators.
- The breakout handling is codeable as an exit: hold a breakout trade until the next known level in
  its direction, then take some or all of it off. Brooks gives no level list here; ours is in HM3.
- "Buying pressure" is not defined on this page; rules.md's bar-strength measures (#23, F70) are the
  nearest coded proxies.

## Candidate rules (all untested)
- **HM3. Next-level profit target (untested).** An exit set, run on the bench (B4, B8, B12, B21) and on
  B41.
  - For a long, the target is 1 tick below the nearest level above entry, from: the day's high so far
    (if above entry), prior regular-session high, low and close, today's 09:30 open, the 60-minute
    20-bar EMA, Range(1..18) high (from bar 19), and confirmed k = 2 swing highs of the last 60 bars (O).
  - Skip levels less than 1R from entry; if no level lies between 1R and 4R (O), use the 2R default.
  - Variant HM3b (B: partial or full profits at resistance): half at the level, rest trailed as X55's last part.
  - Stop: the host setup's stop. Opposite-signal exit and 15:55 flat unchanged. Mirror for shorts.
  - Overlaps: X61 (middle of range), X87 (last swing high in P3), measurement #24 (levels as targets).
