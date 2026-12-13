# Steve Nison, "Japanese Candlestick Charting Techniques" (1991)

Reference notes for building strategies. Source: the PDF text Nil uploaded on Dec 13, 2026,
read cover to cover (all 20 chapters, the conclusion and the glossary). Most chart pictures did
not survive the text extraction, so these notes rely on Nison's prose; each file says which
exhibits were missing. Notes are in our own words, with page numbers.

Each pattern has: Nison's shape rules, what it signals, the confirmation he asks for, any
entry/stop/exit guidance, what makes it stronger or weaker, whether it is codable for our
5-minute ETF bot (with a draft definition and defaults), and what stays discretionary.

## Files

| File | What's in it |
|---|---|
| [ch01-introduction.md](ch01-introduction.md), [ch02-history.md](ch02-history.md) | background, limits of candles |
| [ch03-constructing-candlesticks.md](ch03-constructing-candlesticks.md) | body, shadows, shared definitions used in the drafts |
| [ch04-reversal-patterns.md](ch04-reversal-patterns.md) | hammer, hanging man, engulfing, dark-cloud cover, piercing |
| [ch05-stars.md](ch05-stars.md) | morning/evening star, doji stars, shooting star, inverted hammer |
| [ch06-more-reversal-patterns.md](ch06-more-reversal-patterns.md) | harami, tweezers, belt-hold, crows, counterattack, three mountains/rivers, towers |
| [ch07-continuation-patterns.md](ch07-continuation-patterns.md) | windows (gaps), tasuki, gapping plays, three methods, three white soldiers |
| [ch08-doji.md](ch08-doji.md) | doji at tops, long-legged, gravestone, tri-star |
| [ch09-putting-it-together.md](ch09-putting-it-together.md) | reading patterns in sequence |
| [ch10-confluence.md](ch10-confluence.md) | the "rule of multiple techniques", clusters of signals |
| [ch11-trendlines-support-resistance.md](ch11-trendlines-support-resistance.md) | change of polarity, upthrust/spring, trendlines |
| [ch12-retracements.md](ch12-retracements.md) | candles at 38/50/62% retracements |
| [ch13-moving-averages.md](ch13-moving-averages.md) | candles with moving averages |
| [ch14-oscillators.md](ch14-oscillators.md) | RSI, stochastics, MACD, divergence |
| [ch15-volume-open-interest.md](ch15-volume-open-interest.md) | volume confirmation (open interest doesn't apply to ETFs) |
| [ch16-19-elliott-profile-options-hedging.md](ch16-19-elliott-profile-options-hedging.md) | short notes; mostly not for us |
| [ch20-how-nison-uses-candles.md](ch20-how-nison-uses-candles.md) | his own trades, stops, breakeven, and the conclusion |
| [glossary.md](glossary.md) | quick lookup of every pattern |

## Main lessons for our bot

1. **Trend first.** Open new trades only with the bigger trend; a counter-trend signal is a
   reason to exit, not to enter.
2. **Location matters more than shape.** A pattern at support/resistance (prior day high/low,
   opening range, VWAP, a broken level, a retracement) is far more reliable than one in the
   middle of nowhere. Two or more independent levels together are better still.
3. **Wait for confirmation** on weaker signals (the next bar closing in the signal's direction).
4. **Stops at a technical point, set at entry** (beyond the pattern's extreme or the level).
5. **Gaps are rare between 5-minute bars,** so gap-based patterns (stars, windows) need relaxed
   rules intraday; the overnight gap at the open is the one real window.
6. Nison warns doji and some patterns are unreliable on very short bars: test 5, 15 and 30 minutes.

## Most promising to code (shortlist)

| Idea | Chapters | Why |
|---|---|---|
| Spring/upthrust: false break of a tested level that closes back inside with a hammer or shooting star | 11, 20 | clear stop at the poke's extreme, clear target |
| Broken-level retest (change of polarity) with a reversal candle | 11, 20 | don't chase the breakout; stop just beyond the level |
| Trend-filtered engulfing, piercing and dark-cloud cover | 4, 14, 20 | no gap needed; Nison gives the stop |
| Overnight gap (window) as support/resistance on the pullback | 7 | explicit entry and invalidation |
| Rising/falling three methods (intraday flag) | 7 | natural on 5-minute bars, clean stop |
| Candle signal inside a cluster of levels (confluence score) | 10, 12, 13 | Nison's central idea |
| Harami, doji and stalled patterns to tighten trailing stops, not to enter | 5, 6, 8 | fits our exits |

Each of these gets its own write-up under `knowledge-base/strategies/` before any code, and must
be tested per instrument (an idea that works on SPY may not on UNG or GLD).

## Mostly discretionary (not planned for code)

Elliott wave counts, Market Profile reads, options and hedging (chapters 16-19), tower tops and
the unique three river bottom, and judgment calls on "how bearish the context is".
