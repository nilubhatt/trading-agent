# Brooks round 2: how the written setups were coded (Dec 14, before any result)

Source: knowledge-base/courses/brooks-trading-course/rules.md, section 7 order. Code:
src/trading_agent/research/brooks_more.py. 5-minute bars, one trade a day per rule, 2016-2024 only.

| Id | Rules page | Forms | Choices made here (Ours, fixed before testing) |
|---|---|---|---|
| Q14 | B14 second entry at yesterday's high/low | s, f (2R) | window bars 1-40; prior-week/month levels (B14c) left for later |
| Q20 | B20 trend from the open | s, f (2R), h (hold to 15:55: Nil's "let it run") | no re-entries yet; X12 target left for later |
| Q21 | B21 opening climax reversal | s, f (2R) | gap = open vs prior close either way; opposite signal bar within 6 bars of the climax end |
| Q31 | B31 middle-third fade to the open | s, f (target the open), r (2R) | trading-range daily context as defined in section 1 |
| Q50 | B50 first EMA test after 20 bars away | s, f (target the trend extreme), r (2R) | variant (b) only: buy stop above the touching bar, live 3 bars |
| Q75 | B75 one bracket swing in the first 2 hours | s, f (0.20% target), r (2R) | skip when risk > target; exit X65 not coded (stop, target or 15:55) |

Round 3 (added the same evening, also before any result):

| Id | Rules page | Forms | Choices made here (Ours) |
|---|---|---|---|
| Q20t | B20 with the X41 trail | t | stop past the day's other extreme, then 1 cent past each new swing low (high) confirmed by closed bars; no target; no half at 2R yet |
| Q70 | B70 failed strong breakout | s, f (bottom minus H), r (2R) | strong breakout as defined in section 1; order live until 24 bars after the breakout |
| Q71 | B71 breakout past a failed climax | s, f (that level plus H), r (2R) | stop past the extreme from the breakout to the bad follow-through bar |

B12 (18-bar breakout) was already tested as O1. B30 (gap-day EMA flag), B71/B60 and B4/B5 with
X10/X80 exits are next. Every version above is one logged trial on each ETF; the luck bar rises with them.

Round 4 (Dec 14 evening, before any result):

| Id | Rules page | Forms | Choices made here (Ours) |
|---|---|---|---|
| Q30 | B30 opening flag at the EMA on gap days | s, f (high plus the pullback), r (2R) | gap = today's open beyond yesterday's high/low; pullback >= 3 bars; double bottom / wedge flag not required (any good signal bar near the pullback low) |
| Q60 | B60 fade inside a climax pair's range | s, f (target the middle), r (2R) | climax pair = two bars in a row, each >= 2x the 20-bar average range, opposite directions; first pair of the day only; one trade |
| Q55 | B55 afternoon trend resumption | s, f (hold to 15:55), r (2R) | order placed after bar 54, live bars 55-66; B55b (failed break first) left for later |
| Q90 | B90 second entry after a new 20-bar low/high | s, f (1x risk, at least 10 cents), r (2R) | S2 within 10 bars of S1; stop past the lowest low since the new low; earliest chain of the day |

Round 5 (Dec 14 night, before any result; written while the climax-range fade Q60 waits on its 1-minute re-check):

| Id | Rules page | Forms | Choices made here (Ours) |
|---|---|---|---|
| Q61 | B61 fade the late climax bar at its close | s, f (target its open), r (1x risk, at least 10 cents) | late = range >= 2x the average, body >= 60% of the range, the 30-bar extreme, after a 20-bar move its way >= 2x the average range; entry = next bar's open; stop = close plus body; first one of the day |
| Q53 | B53 two-bar reversal at a 12-bar extreme | s, f (2R), r (1R) | B within 0.75-1.33x A's range, closing past A's midpoint; entry past both bars if B overlaps >= 75% of A, else past B; F43 skip not applied |
| Q65 | B65 reversal by close after a tight channel | s, f (2R), r (1R) | tight channel = 10 bars, net >= 2x the average range, >= 7 higher lows (lower highs), ending 1-3 bars before the reversal; 3 reversal bars each closing in the far third, bodies not shrinking; entry = next bar's open; stop past the channel's extreme |
