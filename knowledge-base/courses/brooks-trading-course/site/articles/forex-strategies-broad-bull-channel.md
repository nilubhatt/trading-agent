# Forex trading strategies in broad bull channel

- URL: https://www.brookstradingcourse.com/trading-strategies/forex-strategies-broad-bull-channel/
- Date: April 17, 2014. Author: Al Brooks. Category: Trading Strategies.
- Citation id: **Brooks site, article: Forex trading strategies in broad bull channel**
- Read: as text on the public site, Dec 16 2026, with the WebFetch tool (a digest of the page, from
  a cached copy dated Dec 10 2026; numbers kept as given). The source text has several typos, so a few
  details are ambiguous.
- Status: read. One annotated daily EURJPY chart (not seen).

## Brooks (our paraphrase)
- The market is in a channel or a trading range about **90%** of the time; buying support and selling
  resistance is sound in every market. The other **10%** is the successful breakout phase of a trend:
  then enter as soon as the breakout looks successful instead of waiting for a pullback that may not
  come for many bars. Breakout stops are often far away, so size and targets must be adjusted.
- Example: daily EURJPY in a **broad** bull channel until November, then a **tight** bull channel;
  the two are traded differently.
- Broad bull channel: higher highs and lows, but pullbacks are deep, often **more than 50%** of the prior
  leg (his example retraced about **75%**). Traders trade both ways ("buy low, sell high") and scalp.
- Ways bulls buy: stop orders above strong bull reversal bars, especially **second entries**, entry
  1 pip above the bar and stop 1 pip below it, for a swing; or fixed steps down (100 or 200 pips, or
  25% / 50% / 75% of the move, or Fibonacci levels); or buying the closes of strong bear bars in the
  bottom third of the prior leg.
- Ways bears sell: short at the prior high and scale in higher (perhaps 100 pips higher), with a
  protective stop of 50–100% of the range height (about 200 pips for a 400-pip leg). Some get out when
  **two or three consecutive bull bars close near their highs**, a possible breakout (his example had
  five such bars).
- Once a breakout starts, switch to trend trading: after a bull breakout, only buy.

## Ours
- "Broad vs tight channel" maps onto rules.md phases P3 vs P2; F55b already restricts direction by
  phase. Brooks here allows **both** directions in P3 and with-trend only after a breakout (P1/P2),
  which matches F55b.
- His bear stop (50–100% of the range) is far too wide for our $100 fixed-risk sizing unless the
  position is tiny; we keep his entry and early exit and use our own stop.

## Candidate rules (untested)
**A4. Deep-pullback buy in a broad bull channel.** Untested.
- Basis (Brooks): broad channel pullbacks often retrace > 50%; buy above strong bull reversal bars,
  especially second entries; swing target.
- Rule: phase P3 bull; the current pullback retraces 50–80% (O) of the prior bull leg (last k = 2
  swing low to swing high) and stays above that leg's start. Trigger: the first good bull signal bar
  (variant A4b: only the second good bull signal in the pullback, Brooks's preference).
- Entry: buy stop 1 tick above it. Stop: 1 tick below the signal bar (Brooks); variant below the
  pullback low (X10).
- Target: the prior swing high (the channel's top); variant 2R.
- Overlap: B99 (pullback to the breakout point in P3; A4 is the deeper pullback), B4 (higher-low
  double bottom). Allowed by F55b (P3 with-trend).

**A5. Short the prior high in a broad bull channel, out on two strong bull bars.** Untested.
- Basis (Brooks): bears short at the prior high in a broad channel; exit on 2–3 consecutive bull bars
  closing near their highs.
- Rule: phase P3 bull; price trades to within 0.25 × R20 (O) of the last k = 2 swing high, or above it
  by ≤ 0.5 × R20 (O). Sell limit at that swing high, live 3 bars (O). Variant A5b: pre-budgeted second
  unit 0.5 × R20 higher, one shared stop, total ≤ $100 (conflict 7).
- Stop: 50% of the prior bull leg's height above entry (O, the low end of Brooks's 50–100%).
- Target: the midpoint of the prior bull leg (O); variant 1R.
- Early exit: at the close of the second consecutive good bull trend bar (close in top third) after
  entry (Brooks "two or three"; variant three = X1's count).
- Overlap: F55b (P3 counter-trend, 1R only), B40 (limit fade with scale-in, but on trading-range
  opens), X1 (three-bar exit).
