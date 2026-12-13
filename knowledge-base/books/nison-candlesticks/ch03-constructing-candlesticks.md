# Chapter 3: Constructing the Candlesticks

Source: Nison (1991), pp. 21-26 (extracted text lines ~800-985). **Figure note:** Exhibits 3.1-3.7 (bar vs candle charts and the drawn examples of long black/white candles, spinning tops and doji) came through as garbled text. The descriptions below rely only on Nison's prose. The data table for Exhibit 3.3 survived, but the drawings didn't.

- **Real body** = the range between open and close. Black (filled) means close < open; white (empty) means close > open. To the Japanese the real body is the essential price move, and shadows are mostly "extraneous" fluctuation (p. 23).
- **Shadows**: the upper shadow tip is the high and the lower shadow tip is the low. No upper shadow = "shaven head"; no lower shadow = "shaven bottom" (p. 23).
- **Open and close are the two most emotionally charged prices.** "The first hour of the morning is the rudder of the day": the open filters overnight news and gives the first clue to the session's direction. Big orders at the open are a "morning attack" and big orders at the close are a "night attack" (pp. 24-26).
- Pattern names describe the market's emotional state (for example, hanging man and dark-cloud cover sound bearish and are). At such a pattern, longs should defend; new shorts depend on the larger trend (p. 25).
- Red can stand in for white. Chinese yin = black and yang = white; Japanese in-sen = black line, yo-sen = white line (p. 24).

**Common bar quantities used in all draft definitions below and in Ch. 4:**
`body = |close - open|`, `range = high - low`, `upper = high - max(open, close)`, `lower = min(open, close) - low`, `mid_body = (open + close) / 2`. `ATR = ATR(14)` and `avg_body = SMA(body, 20)`, both on 5-minute bars. Skip bars where `range < min_range` (suggest `0.25 * ATR` or 2 cents) to avoid noise in thin bars.

### Long white candlestick (bullish, neutral, 1 candles)
- **Shape rules (Nison):** Wide range; opens near the low and closes near the high (p. 23, Exhibit 3.5). No numeric thresholds given.
- **What it signals:** A bullish period; buyers controlled the session.
- **Confirmation he asks for:** None for the line by itself. It matters mainly as a component of patterns (for example, the first bar of a dark-cloud cover, or the confirmation bar after a hammer).
- **Entry, stop and exit guidance he gives:** None given.
- **What makes it stronger or weaker:** In Ch. 4 he notes that a shaven head and shaven bottom (opens on its low, closes on its high) is especially strong (pp. 45, 52). A long white candle closing above the high of a dark-cloud cover or bearish engulfing pattern "could presage another rally" (p. 44).
- **Codable for our intraday ETF bot:** Yes. `close > open`, `body >= 0.6 * range`, `body >= 1.3 * avg_body`. Optionally "near extremes": `open - low <= 0.15 * range` and `high - close <= 0.15 * range`. No stop on its own (component only).
- **Discretionary parts:** What counts as "long" is relative. Use an ATR- or avg_body-relative threshold and tune it per ETF; UNG and IWM are much noisier than SPY.

### Long black candlestick (bearish, neutral, 1 candles)
- **Shape rules (Nison):** Wide range; opens near the high and closes near the low (p. 23, Exhibit 3.4).
- **What it signals:** A bearish period; sellers controlled the session.
- **Confirmation he asks for:** None for the line by itself.
- **Entry, stop and exit guidance he gives:** None given. In Ch. 4, a long black candle that closes *below the lows* of a bullish engulfing or piercing pattern means another downleg should follow (p. 49). This is effectively an invalidation rule.
- **What makes it stronger or weaker:** A shaven head and shaven bottom (opens on its high, closes on its low) shows strong downside momentum (p. 32, hammer 4 context).
- **Codable for our intraday ETF bot:** Yes. The mirror of the long white: `close < open`, `body >= 0.6 * range`, `body >= 1.3 * avg_body`.
- **Discretionary parts:** The same "how long is long" calibration.

### Spinning top (either, neutral, 1 candles)
- **Shape rules (Nison):** Small real body, either colour. Shadow length is unimportant; the small body is what defines it (p. 24, Exhibit 3.6).
- **What it signals:** A tug of war between bulls and bears. Neutral inside lateral trading bands; matters as part of star and harami patterns (covered in later chapters).
- **Confirmation he asks for:** None given here.
- **Entry, stop and exit guidance he gives:** None given.
- **What makes it stronger or weaker:** Not discussed in this chapter.
- **Codable for our intraday ETF bot:** Yes, as a building block. `body <= 0.3 * range` and `body <= 0.5 * avg_body`, with `range >= min_range`. No standalone trade.
- **Discretionary parts:** "Small" is relative to recent bodies, which our definition handles. Nothing else.

### Doji (either, neutral, 1 candles)
- **Shape rules (Nison):** Open and close are equal or *very nearly* equal. His examples of the tolerance are a couple of 32nds in bonds and 1/4 cent in grains. Shadow lengths vary (p. 24, Exhibit 3.7). Full treatment comes in Ch. 8.
- **What it signals:** Indecision. Its importance comes later, in Ch. 8.
- **Confirmation he asks for:** Not covered in this chapter.
- **Entry, stop and exit guidance he gives:** None given here.
- **What makes it stronger or weaker:** Not covered here.
- **Codable for our intraday ETF bot:** Yes, as a building block. `body <= max(doji_frac * range, doji_abs)` with `doji_frac = 0.1` and `doji_abs = $0.01-0.02` depending on price (GLD and SPY can use $0.02; UNG and XLF $0.01). Require `range >= min_range` so flat, dead bars don't count.
- **Discretionary parts:** The tolerance for "very nearly equal" is market-specific. Calibrate it per ETF so doji make up a sensible share of bars (for example, 5-10%).

### Shaven head / shaven bottom (either, neutral, 1 candles)
- **Shape rules (Nison):** Shaven head = no upper shadow; shaven bottom = no lower shadow (p. 23).
- **What it signals:** A close (or open) at the extreme shows conviction. A black candle with both (opens on its high, closes on its low) signals strong downside momentum (p. 32). A white candle with both is a very strong session (p. 52).
- **Confirmation he asks for:** None.
- **Entry, stop and exit guidance he gives:** None given.
- **What makes it stronger or weaker:** In Ch. 4 it strengthens dark-cloud covers and piercing patterns when both candles are shaven (p. 45).
- **Codable for our intraday ETF bot:** Yes, as an attribute. `shaven_head: upper <= shave_tol * range` and `shaven_bottom: lower <= shave_tol * range`, with `shave_tol = 0.05` (or one tick).
- **Discretionary parts:** None significant.

## Ideas for strategies
1. **"Rudder of the day" opening-bar bias.** Use the colour and size of the first 5-minute bar (9:30-9:35) or of the first 30 minutes (six bars) as a directional filter for the rest of the session. For example, take only long reversal patterns after a long white opening bar and only short ones after a long black opening bar. Test whether the filter improves the Ch. 4 pattern edges.
2. **Morning-attack fade or follow.** When the opening bar is a long body (`body >= 2 * avg_body` of the prior day's bars) *and* has a large opposite shadow, test fading it vs following it over the next 30-60 minutes.
3. **Compression then expansion.** After 3 or more consecutive spinning tops or doji on 5-minute bars, enter on the break of the cluster's high or low, with the stop at the other side of the cluster. Size for $100 risk and use a trailing exit.
4. **Long-body momentum continuation.** After a shaven-head long white bar (or the mirror for shorts) that closes at a new session high, buy a pullback to the bar's midpoint, with the stop below the bar's low.
