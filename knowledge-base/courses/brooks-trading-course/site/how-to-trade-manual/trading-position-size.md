# What should my trading position size be?

- URL: https://www.brookstradingcourse.com/how-to-trade-manual/trading-position-size/
- Published: April 24, 2020 (metadata: last modified May 31, 2022). Author: Al Brooks.
- Citation id: **Brooks site, How To Trade Manual: What should my trading position size be?**
- Read as text on the public site (free chapter), Dec 16 2026.
- Status: read

## Brooks
- Beginners extrapolate small daily gains (e.g. $100 a day per contract to 100 contracts) and trade too
  big even when they think they are small.
- Test: if you exited early that day out of fear of what the stop would cost, you cared, so you were too
  big. Find your **"I don't care" size** and trade **50-75% smaller**; increase slowly; back off if you
  went too fast.
- Priorities of successful traders: first doing the right thing all day, second making money (which
  follows), third big profits, which they don't worry about.
- **Size is set by the distance to the protective stop**, in ticks/pips; the entry price is irrelevant,
  only where the stop is.
- Worked example: normal = $100,000 Forex risking **20 pips**. A strong breakout whose bottom is
  **40 pips** below → trade half, **$50,000**. If it then rises **40 more pips** without a pullback, the
  stop is **80 pips** away; risking 80 when you normally risk 20, take profits to cut to **25%** of normal
  size (sell half of the $50,000, keep **$25,000**).
- If a pullback then gives a new buy signal with a stop only **20 pips** below, scale back up to
  **$100,000**: buy **$75,000** more and put the stop for the whole position **1 pip below the new
  signal bar** (20 pips under the latest entry).

## Ours (interpretation, not Brooks)
- Our sizing rule (shares = floor($100 / (entry - stop))) is the same principle. What is new here is
  keeping the open risk to the stop near a fixed budget as price runs away from the stop.
- In his example, open risk in pips x size = 20 x 100k at the start, 40 x 50k at entry, 80 x 50k after
  the run (double), cut to 80 x 25k (back to normal). So his rule is: when risk-to-stop doubles, sell
  down to the normal risk. With an unmoved stop and $100 initial risk, open risk reaches $200 at +1R
  open profit; after a half cut it reaches $200 again at +3R; then +7R. So HM9 is a scale-out ladder at
  +1R, +3R, +7R that never moves the stop.
- His re-add moves the whole position's stop up to below the new signal bar. That keeps risk from the
  new stop at the normal amount, but rules.md conflict 7 only allows scale-ins whose total risk from the
  first entry's stop is ≤ $100. HM10 needs a decision on that before it is tested.

## Candidate rules (all untested)
- **Sizing by stop distance: same as rules.md section 1** (~$100 risk on the initial stop).
- **HM9. Constant open-risk scale-out (untested).** An exit set for swing entries (bench, B20, B41).
  At each bar close, open risk = (close - stop) x shares held (long). If open risk ≥ 2 x $100 (B: in his example
  the stop distance doubled from 40 to 80 pips on the same size and he cut the size in half; trigger
  multiple 2.0 B, variant 1.5 O), sell at the
  next bar's open enough shares to bring open risk back to ≤ $100. Stop never moves; no fixed target;
  opposite-signal exit and 15:55 for the rest. Compare with X55 (1/2 at 2R, 1/4 at 3R).
- **HM10. Re-add on a new with-trend signal with a moved common stop (untested; needs conflict-7
  decision).** While holding a long reduced by HM9, after a pullback of ≥ 3 bars (O) a good bull signal
  bar appears → buy stop 1 tick above it; move the stop of the whole position to 1 tick below that
  signal bar; size the add so total risk from the new stop is ≤ $100, counting each unit as max(0, its entry -
  new stop) x its shares (units already above the new stop count 0). Skip if the new stop is below the
  original stop. Mirror for shorts.
