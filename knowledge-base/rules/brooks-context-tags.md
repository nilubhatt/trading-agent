# Market-context tags from the Brooks lessons (definitions written Dec 23 2026, before any tagging)

Two kinds, always kept apart:
- **At the time (A-tags):** built only from bars that had closed by the moment of the trade or the decision. A rule may
  use them.
- **Hindsight (H-tags):** what the day turned out to be, known only after the close. For explanation only; no rule may
  use them, and a test that does is void.

Numbers marked (O) are our choices, fixed here before any tagging; terms follow the Brooks course pages in
knowledge-base/courses/brooks-trading-course/ and the definitions already used in
knowledge-base/strategies/trend_day_pullback/README.md. 5-minute bars, regular session. D = average daily range of the
last 14 sessions; R = 14-bar average 5-minute range; EMA = 20-bar EMA of 5-minute closes; OR = first 6 bars.

## A-tags, at each bar's close

1. **Always In Long / Short / Neither:** Long when the last two closes are above the OR high, close minus today's
   open is at least 0.5 x D (O), and at least 70% of today's closes are above the EMA (O). Short mirrored.
2. **Tight channel / Broad channel / No channel:** while Always In, tight when no pullback since the breakout lasted
   more than 3 bars, none was deeper than 2 x R, and none gave back more than half the move (O); broad when Always In
   but not tight.
3. **Trading range:** Neither Always In and the day's range so far under 0.6 x D (O), with at least 3 crosses of the
   EMA (O).
4. **Breakout mode:** inside a trading range and the last 6 bars' range under 1.5 x R (O).
5. **Possible reversal:** a new high or low of the day in the last 3 bars that then closed back inside the prior
   6 bars' range, against the Always In side (O).
6. **Time of day:** first hour (to 10:30), middle (10:30-14:00), last two hours.
7. **Gap:** open versus prior close in units of D: down over 0.5, down 0.2-0.5, flat, up 0.2-0.5, up over 0.5 (O).
8. **Higher time frame:** above or below the 20-day average of daily closes at the open.

## H-tags, per day (after the close)

1. **Trend day:** close within the top or bottom 20% of the day's range and range at least 1 x D (O).
2. **Trend from the open:** a trend day whose extreme opposite to the trend was set in the first 30 minutes.
3. **Trading range day:** range under 0.8 x D and close in the middle 50% of the range (O).
4. **Reversal day:** made a new high or low beyond the OR by at least 0.3 x D, then closed beyond the other side of
   the OR (O).
5. **Other.**

## Where they go

A-tags at entry go on every trade row (knowledge-base/rules/test-records.md); H-tags go on every day row. The
tagging code will be written to these definitions and tested so that A-tags never read a later bar.
