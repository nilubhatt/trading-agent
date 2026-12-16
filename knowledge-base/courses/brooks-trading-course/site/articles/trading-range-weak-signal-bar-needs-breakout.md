# Weak signals need strong breakouts

- URL: https://www.brookstradingcourse.com/trading-strategies/trading-range-weak-signal-bar-needs-breakout/
- Date: April 14, 2014. Author: Al Brooks. Category: Trading Strategies.
- Citation id: **Brooks site, article: Weak signals need strong breakouts**
- Read: as text on the public site, Dec 16 2026, with the WebFetch tool (a digest of the page, from
  a cached copy dated Oct 26 2026; numbers kept as given).
- Status: read. One annotated Emini 5-minute chart (bar numbers referenced; the chart itself was not
  seen).

## Brooks (our paraphrase)
- On a trading range day, when a strong sell-off reverses up from a **weak** buy signal bar, bulls
  should wait for a strong upside breakout before buying; the odds are better then.
- Earlier in the day a strong bull breakout (his bars 12–18) made the market always in long. A
  higher-high major trend reversal top followed. Because the momentum up had been strong, staying
  inside the range that started at bar 19 was more likely than a full reversal.
- Major trend reversals work **about 40%** of the time but can still be reasonable trades: a short
  with roughly a 2-point stop could have made about 16 points, so the large reward offsets the low
  win rate and the trader's equation stays positive. A **second entry** short usually has a higher
  probability than the first.
- When momentum against a buy is strong, wait for a second-entry buy or a strong bull breakout. The
  sell-off to his bar 69 was strong enough that the first reversal up was likely to be limited and a
  retest of that low likely. On a trading range day such a sell-off may be a sell vacuum test of
  yesterday's low that becomes the low of the day; the signal bar at bar 70 was not strong enough to
  end the last leg down. Cautious bulls waited for a test of the low or a strong breakout; most began
  buying closes at bars 72–73.
- After strong momentum up (to bar 18), at least a test of that high after the first pullback was
  likely, so the first attempt down below bar 19 would likely fail. Bulls scaled in lower with stops
  below bars 14 or 12; many put profit-taking limit orders at their highest entry (bar 18's close),
  which creates overhead supply and often a retest and more range. Bulls who bought that close could
  get out at breakeven, paid for by lower entries.
- Scaling in raises the chance of profit but needs a bigger position and a wider stop, so more risk.

## Ours
- The useful, codeable idea: a **weak first reversal signal after strong opposite momentum is a skip**;
  take either the second entry or a strong breakout the new way.
- The 40% MTR figure and the 2-point risk vs 16-point reward match rules.md B5 and Brooks's "big
  reward, low probability" framing; no new rule from that part.
- "First attempt down after a strong rally fails" is measurement #9 / B8b in rules.md.
- Scaling in stays pre-budgeted only (rules.md conflict 7).

## Candidate rules (untested)
**A2. Skip the weak first buy after a strong sell-off; buy the second entry or the strong breakout.**
Untested.
- Basis (Brooks): weak signal bar after strong selling → wait for a second entry or a strong bull
  breakout.
- Setup (bull side): price makes a new low of the day after a strong bear leg: ≥ 3 good bear trend
  bars within the last 6 bars and the leg ≥ 2 × R20 (both O). The first buy signal bar S1 is weak (not
  a good bull signal bar per rules.md: close not in the top third, or body < 40%): **no trade on S1**.
- Then, within 12 bars (O), take whichever comes first:
  (a) second entry: a good bull signal bar with low ≥ the day's low − 0.25 × R20 (O) → buy stop
  1 tick above it; this leg is **same as B90's S2** and is not counted again;
  (b) strong breakout: a bull strong breakout (SBO, rules.md) starting above the day's low → buy at
  the close of its last bar (Brooks's bulls "buying closes").
- Stop: 1 tick below the day's low. Target: 2R; variant for (b): X12 measured move.
- Mirror for sells after a strong rally.
- Overlap: F10 (skip the first reversal after big bars), B90 (second entry), B41 (buy the close after
  a breakout). New here: the weak-S1 gate and leg (b).
