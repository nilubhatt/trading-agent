# Ask Al: Handling a losing trade
- URL: https://www.brookstradingcourse.com/ask-al/handling-losing-trade/
- Date: April 17, 2016 (trading room Q&A of Feb 10, 2016; 2:41 video with transcript)
- Citation id: "Brooks site, Ask Al: Handling a losing trade"
- Read as text (transcript) on the public site, Dec 16 2026. Paraphrase below.

## Questions and Al's answers
**Q1. Shorted above the bar-7 high expecting a wedge top, added near the bar-12 high, stopped near the top
of bar 13: how to manage better?** [wedges, measured-moves, stops, scaling, breakouts]
- The problem: a gap between the bar-12 low and the bar-7 high (the pullback stayed above the prior high).
  He flagged it as a possible measuring gap leading to a measured move up, so he would not sell more above
  12 (and not add at the 11 close).
- If short from bar 10, he would buy back above 12 as soon as the market tested down to 12 and turned up.
  Bar 13 was a big bull bar because shorts saw that gap and covered. At bar 13's close: exhaustion or
  measuring gap? Possibly short later around 13–14, but 13 was where everyone exited, so get out there.
  If flat, buy above 12 for a measured move up.

## Ours (interpretation for 5-minute ETF code)
- A measurable warning for fades: once a pullback low stays above the prior swing high (a gap), a
  counter-trend wedge short is likely wrong; exit, and the with-trend side has a measured-move target.
- This is the single-gap exit form of QA18's gap-count filter.

## Candidate rules
- **QA26 (untested; exit).** For an open short (mirror for longs) taken against a rising market (B1, B4b,
  B13, B21, QA4, QA14, QA17): if a k = 1 pullback low stays above the prior k = 2 swing high (gap) and the
  next bar trades above the pullback bar's high, exit at market (stop-order 1 tick above). Variant QA26b
  also buy there, stop below the pullback low, target the measuring-gap projection (X12-style, gap
  midpoint + leg). Basis Q1. Overlaps QA18, X12.
- Do not add to a fade after a gap: implement as part of QA26 (block the planned add).
