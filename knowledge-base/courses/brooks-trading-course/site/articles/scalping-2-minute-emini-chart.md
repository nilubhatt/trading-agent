# Scalping series: #02 Scalping 2-minute Emini chart

- URL: https://www.brookstradingcourse.com/trading-strategies/scalping-2-minute-emini-chart/
- Date: March 14, 2021. Author: Al Brooks (posted by BTC Admin). Category: Trading Strategies.
- Citation id: **Brooks site, article: Scalping series: #02 Scalping 2-minute Emini chart**
- Read: as text on the public site, Dec 16 2026, with the WebFetch tool (a digest of the full video
  transcript on the page; numbers kept as given). The 46:04 video and its charts were not seen.
- Status: read.

## Brooks (our paraphrase)
Scope: a 2-minute Emini chart with a **10-bar EMA** (his scalping chart); he trades all time frames the
same way. All point and tick figures are Emini.
- **Sell The Close bear trend**: the minimum signal is a big bear bar closing on or near its low after
  another bear bar ("always in short"). Sell near the close, on a stop 1 tick below the low, or with
  limit orders on very big fast bars (a bar can change in its last seconds).
- **ii** (two inside bars) is a small triangle, i.e. breakout mode. If the second inside bar is a
  strong bear bar closing near its low, favour **only** the sell below. If a buy triggers and fails,
  longs exit and some reverse; if a sell triggers and price then goes above the ii's first bar, shorts
  exit and many buy. An ii in a bear trend is often the **final bear flag**: price breaks out, comes
  back to the ii (a magnet) and reverses.
- **Scalp size** ≈ half the average bar range (4-point bars → 2-point scalp; 20-point bars → 5–10;
  2–3-point bars → about 1). Sell 1 tick below the signal bar, target 8 ticks with a bracket; a limit
  usually needs 1 extra tick to fill, so price must fall 10+ ticks below the bar for a 2-point scalp.
- Three legs down on a smaller time frame (micro wedge) or accelerating bodies (parabolic wedge)
  attract profit-taking; shorts must decide fast.
- The first reversal up from a 7-bar bear micro channel after three big bear bars is usually
  **minor**. Bears may hold and sell higher; scalpers don't, they get in and out.
- **Near the moving average**, bear reversal bars are sell signals. **Far from it**, a strong bull
  bar often starts a climactic reversal up toward the moving average (a magnet); a parabolic wedge can
  give a couple of legs sideways to up.
- Reversing is emotionally hard; most traders exit, wait a bar or two, then trade the new way. If not
  at your best, don't trade.
- Consecutive bull bars with decent bodies closing on their highs = always in long. A smaller bull bar
  with a top tail has less momentum but is still a buy-the-close signal.
- After a sell climax, three bull bars suggest a second leg up. A 5-bar bull micro channel and a low 1
  sell can precede a small-pullback bull trend. Scalpers often buy a point or two below a bar with a
  stop below it rather than at its low.
- **9-tick trap**: stop-entry bears 1 tick below a bar need 10 ticks for 2 points; limit bulls
  scaling in 2 points lower need only 9.
- Consecutive dojis can signal a **tight trading range**: buy low, sell high, scalp. Two bear bars
  inside a tight range are not a good stop-entry buy (limit buyers sit below). In an 8-bar tight range
  even a 1-point scalp needed limit orders and quick exits. Small-bar tight ranges are a limit-order
  market most traders should avoid.
- A bear bar closing at its low but not below the prior low is less bearish. Four bars with no bull
  body after a parabolic wedge and reversal still favour a second leg sideways to up; no stop-entry
  sell there.
- A big tail reversing up from a close traps bears. A **higher-low double bottom after a parabolic
  wedge sell-off** is a common, reliable buy. On a 2-minute chart a major trend reversal means 10+
  bars up (about 20 minutes); on 5- or 15-minute bars it would be minor. Entry: stop above the signal
  bar, stop below it.
- **ioi** (the bar before the outside bar must be an inside bar) and **ioii** are breakout mode. If the
  third bar is a bull bar closing near its high, favour buys only; a bar closing near its low below the
  moving average favours sells only. Buying at the top of a range or triangle is lower probability. In
  his example the bias was "better than 50%, but not 60%"; at 60–70% price would already have broken
  out.
- A big bull bar closing above the high of the last **15 bars** is a strong breakout even after a bad
  buy signal; buy the close, above its high, or after a follow-through bar. Consecutive big bull bars
  above a range = a "bull surprise", clear trend resumption; scale in if the account allows.
- **Stops on the 2-minute chart**: get out 1 tick below a **strong bear bar**, and about **4 ticks** below
  a bull bar or a weak bear bar.
- A 7-bar bull micro channel with shrinking bodies suggests profit-taking and a coming tight range.
  A third-leg-up high 1 is a credible buy but a quick exit is likely. Bears starting to make money in a
  bull trend raises the chance of a trading range.
- Numbers: two hours of scalping made about **18 points** (about **$900 per contract** before
  commissions). The 2-minute chart offers at least **50** reasonable scalps a day; an aggressive scalper
  might take a third to a half of them for an hour or two. A few very skilled scalpers win **80–90%**
  over **10–30** trades a day. Most traders should swing with stops instead. He has never scalped a full
  day perfectly in close to **35 years**.

## Ours
- Our bars are 5-minute and our costs are ETF spreads; Brooks's scalps (half a bar) are measurement
  #7 territory and likely fail costs. What transfers is the bar logic, not the target size.
- He uses a 10-bar EMA for scalping vs the 20-bar EMA everywhere else in rules.md; keep 20 (a 10-bar
  EMA would be a new counted variant).
- Already in rules.md: sell/buy the close (B41, B20b), ii/ioi breakout mode (B7, B7b), higher-low
  double bottom after a parabolic wedge (B4hl, B5), first reversal after a strong micro channel is
  minor (F10), tight trading range = no stop entries (F81), strong breakout bar beyond the last 15
  bars (SBO, B12b), shrinking bodies → profit-taking (F75).

## Candidate rules (untested)
**A6. ii breakout mode, side chosen by the second inside bar.** Untested.
- Basis (Brooks): if the second inside bar of an ii is a strong bear bar closing near its low, favour
  only the sell below (mirror for bulls).
- Rule: an ii (two consecutive inside bars). If the second inside bar is a good bear signal bar →
  only a sell stop 1 tick below the ii's low; if a good bull signal bar → only a buy stop 1 tick above
  the ii's high; otherwise no trade. Live for the next bar (variant 3 bars, O).
- Stop: 1 tick beyond the first inside bar's far extreme (Brooks: shorts exit above the ii's first
  bar). Target: 2R.
- Overlap: a variant of **B7 / B7b** (B7 trades both sides; B7b picks the side by the EMA).

**A7. Strong reversal bar far from the EMA, target the EMA.** Untested.
- Basis (Brooks): far from the moving average, a strong bull bar often starts a climactic reversal up
  toward the moving average, a magnet.
- Rule (bull side): bear trend context; the bar's low is ≥ 2.0 × R20 below the EMA (O); a good bull
  signal bar with range ≥ 1.0 × R20 (O, for "strong") → buy stop 1 tick above it.
- Stop: 1 tick below its low; variant below the leg's low (X10). Target: the EMA value at entry; skip
  if it is < 1R away (O). Mirror for shorts.
- Overlap: B52 (needs two consecutive climaxes; same EMA target), B21 (opening, at levels), B50 (EMA
  test from the other side). Near the EMA the same bar is a with-trend signal instead (B4b, A12).

**A8. Exit: stop to 1 tick beyond any strong opposite bar.** Untested.
- Basis (Brooks): on the 2-minute chart, get out 1 tick below a strong bear bar, and about 4 ticks
  below a bull bar or weak bear bar.
- Rule (long): after entry, at each bar close, if the bar is a good bear trend bar, move the stop to
  1 tick below its low (only upward); otherwise trail the stop to 0.25 × R20 (O, for "about 4 ticks"
  when Emini 2-minute bars are about 4 points) below the low of the latest bar. Target 2R.
- Mirror for shorts. Overlap: X40, X85, X86 (other bar-by-bar trails); test as its own exit set on the
  bench (B4, B8, B12, B21).
