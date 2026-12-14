# Brooks rules, written to be tested

Status: **written down before any test** (Dec 14 2026). Nothing here has been run on price data.
The strategy research thread (knowledge-base/research/patterns/) pre-registers these in its trial
log before scanning; changing a parameter after a scan makes it a new, separately counted rule.

Sources so far: [5 Steps to Finding Today's Trades](videos/5-steps-to-finding-todays-trades.md).
More rules are added here as each playlist video is read (see README.md for the index).

Each rule says where it comes from: **Brooks** (he states it) or **Ours** (our choice of number
or definition, because he leaves it to judgement). Every "Ours" number is a parameter to fix
before the test, with the variants listed so the trial count is honest.

## Common setup (applies to every rule)
- Bars: 5-minute regular-session bars, 09:30–16:00 ET, 78 per day. **Ours** (Brooks uses the
  Emini, 81 bars incl. 15 minutes after the cash close; ETFs trade the cash session only).
- Comparison timeframes: the same rule on 15-minute and 60-minute bars, as separate counted
  variants. **Brief**
- ETFs: SPY, QQQ, IWM, XLK, XLF, XLE, UNG, GLD. Intraday only, flat at 15:55. **Agreed design**
- No signal bar after 15:00 (not enough day left for a 2R target). **Ours**
- Moving average: 20-bar EMA of closes on the bar timeframe, carried over from the prior day.
  **Brooks** (20-bar EMA on his chart)
- Average range `R20` = mean high−low of the last 20 bars (across days). Used to scale "big",
  "small" and tolerances so one rule fits all eight ETFs. **Ours**

## Bar types
| Name | Definition | Source |
|---|---|---|
| Bull bar | close > open | Brooks |
| Bear bar | close < open | Brooks |
| Good bull signal bar | bull bar, close in the top third of its range, body ≥ 40% of range | Brooks ("closing near its high"); thresholds Ours |
| Good bear signal bar | mirror image | same |
| Inside bar (i) | high ≤ prior high and low ≥ prior low | Brooks |
| Outside bar (o) | high > prior high and low < prior low | Brooks |
| ii | two inside bars in a row | Brooks |
| oo | two outside bars in a row | Brooks |
| ioi | inside, outside, inside | Brooks |
| Big bar | range ≥ 2.0 × R20 (variant 1.5) | Brooks (idea); number Ours |
| Surprise bar | big bar, body ≥ 60% of range, closing in its top/bottom fifth | Brooks (idea); numbers Ours |
| Strong run | three trend bars in a row, same direction, each closing in its top (bottom) third, each overlapping the prior bar by < 50% of its range | Brooks ("little overlap, closing on their highs") ; numbers Ours |

## Order mechanics (shared by all setups)
- **Entry: stop order 1 tick ($0.01) beyond the signal bar** (above the high to buy, below the
  low to sell), live for the next bar only; cancelled if not filled. **Brooks**
- **Stop: 1 tick beyond the other end of the signal bar.** **Brooks** ("just below the signal bar")
- **Target: 2 × the risk** (entry − stop). **Brooks** ("at least twice your risk")
- **Early exit: an opposite good signal bar that triggers** closes the trade. **Brooks** ("get
  out… because at this point there's a sell")
- Otherwise flat at 15:55. **Agreed design**
- Sizing: our existing ~$100 risk per trade and the risk gate apply unchanged. **Agreed design**
- Scan form (for the stage-1 scan, which only takes a direction and an entry/exit time): direction
  of the setup, entered at the open of the bar after the signal bar, held to 15:55. The full form
  above (stop entry, stop, 2R) is tested second, as its own counted variant. **Ours**

## Swings (needed for lines, Wedges, Double Tops/Bottoms, Triangles)
- Swing high: a bar whose high is the highest of the `k` bars on each side; swing low likewise.
  `k = 2` (variant `k = 3`). A swing is confirmed only `k` bars later, and is used only from then on
  (no looking ahead). **Ours**
- Small swings (`k = 1`) are used only for the Micro patterns. **Ours**

## Setups

### B1. Wedge reversal (three pushes)
- **Brooks:** a Wedge is a channel with three or more pushes; sell a reversal down from the top of a
  rising Wedge, "especially below a bear bar closing on its low" (buy the mirror at a falling Wedge).
- **Ours:** three consecutive swing highs H1 < H2 < H3 (each higher), with the swing lows between
  them also rising, all within the last 30 bars. The trigger is a good bear signal bar within 3
  bars after H3 is confirmed (or that forms H3). Sell on the stop below it. Mirror for a falling
  Wedge (three lower swing lows), buy.
- Variant B1b: also require the third push to overshoot the line drawn through H1 and H2
  (Brooks: "choose the line where there's an overshoot").

### B2. Failed Wedge (breakout continuation)
- **Brooks:** if a Parabolic Wedge top keeps going in a tight channel and there is no reversal below
  the bear bar, "buy above the high of this bar, betting that the Wedge Top has failed".
- **Ours:** a B1 short triggers condition (signal bar printed) but the sell stop is not filled on
  the next bar, and the market then trades 1 tick above the high of the signal bar within 2 bars:
  buy there. Mirror for a failed Wedge bottom.

### B3. Micro Double Bottom / Top after a Wedge (his worked example)
- **Brooks:** Wedge, breakout below the channel, reversal up, Micro Double Bottom (2–4 bars), then a
  bull bar closing on its high, the second bull bar in a row; buy 1 tick above its high, stop below
  the signal bar, target 2× risk.
- **Ours:** a falling Wedge (B1 mirror) whose third push breaks below the line through its first
  two lows; then two lows within 2–4 bars of each other whose prices differ by ≤ 0.25 × R20; then a
  good bull signal bar that is the second bull bar in a row. Buy on the stop above it. Mirror for
  tops.

### B4. Double Bottom / Double Top
- **Brooks:** rarely perfect; the second test can be a Higher Low or a Lower Low; "look to the left";
  a Double Top bear flag is a failed rally to near a prior high.
- **Ours:** two swing lows 5–40 bars apart, with a swing high between them at least 1.0 × R20
  above both; second low within ±0.5 × R20 of the first (Higher Low DB if above, Lower Low DB if
  below; tested together and split). Trigger: a good bull signal bar within 3 bars of the second
  low. Buy on the stop above it. Mirror for tops.
- Variant B4b (Double Top bear flag): only when the day is below the 20 EMA and the second high is
  a rally back up to within 0.5 × R20 of a prior swing high.

### B5. Major Trend Reversal (higher-low form)
- **Brooks:** a big Higher Low Double Bottom above the low of a bear trend can be a Major Trend
  Reversal.
- **Ours:** a bear trend = at least 20 bars mostly below the 20 EMA (≥ 75% of closes) making a low L;
  then a break above the 20 EMA; then a pullback that makes a Higher Low above L (B4 rules, Higher
  Low only); buy on the stop above the good bull signal bar. Mirror for tops.

### B6. Triangles
- **Brooks:** contracting triangles; expanding triangles with five points and false breakouts; "sell
  below that bar" at the fifth point.
- **Ours, contracting:** at least two lower swing highs and two higher swing lows in the last 30
  bars; trade the breakout as a stop order 1 tick beyond the triangle's last swing in the
  direction of the 20 EMA slope (scan both directions as separate counted variants).
- **Ours, expanding:** five alternating swing points each beyond the previous one on its side
  (higher highs and lower lows); at the fifth point, fade it: a good signal bar back toward the
  middle, stop entry beyond it.

### B7. Breakout mode bars (oo, ii, ioi)
- **Brooks:** oo is a BreakOut Mode pattern: buy above, sell below. "OO pattern below the Moving
  Average… especially good sell… or sell the first pullback."
- **Ours:** after an oo, ii or ioi, place both stop orders 1 tick beyond the pattern's high and low;
  whichever fills first is the trade, the other is cancelled; stop at the other side of the
  pattern; target 2R. Variant B7b: only take the side matching where the pattern sits relative to
  the 20 EMA (below → sell only, above → buy only).

### B8. Strong run continuation
- **Brooks:** three bull bars in a row with little overlap closing on their highs mean "sustained,
  strong buying"; a "bull surprise rally… tends to have higher prices".
- **Ours:** after a strong run (or a surprise bar), buy the first pullback: the first bar whose low
  is below the prior bar's low, then a buy stop above that bar. Stop below its low. Mirror for bear
  runs.

### B9. Confluence score (Brooks's "higher probability")
- **Brooks:** several patterns in the same place (Wedge + Double Top + Micro Double Top, nested
  Wedges, expanding triangle) make him "more inclined" to take the trade.
- **Ours:** count how many of B1, B3, B4, B6 fire at the same bar in the same direction. Test
  "score ≥ 2" against "score = 1" to see whether confluence actually improves results. This is the
  cleanest test of his central claim.

## Overlap with the existing research rules
- Research rule **C15** (Al Brooks, failed breakouts of the prior day's extreme) is a different
  setup and stays as it is.
- B7 is close to the opening-range and inside-day rules already in the scan; the difference is that
  it uses any oo/ii/ioi in the day, not just the first bars or the daily bar.

## Trial count
Base setups B1–B9 with listed variants: about 14 rules, each in scan form and full form, on three
timeframes: about 84 counted trials before splitting by ETF group. The research thread's
multiple-testing correction (BH q ≤ 0.05) must use the full count.

## Open questions (Ours)
- Brooks trades the Emini with 1-point stops; our ETFs move in cents, and spread matters more. The
  ≥ 2.0 bp per trade after spread bar in the research ladder is the check for that.
- He says the more traders see a pattern, the more reliable it is; ETFs and the Emini track the
  same index for SPY, but sector ETFs and UNG are thinner. Expect weaker results there.
