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

B12 (18-bar breakout) was already tested as O1. B30 (gap-day EMA flag), B71/B60 and B4/B5 with
X10/X80 exits are next. Every version above is one logged trial on each ETF; the luck bar rises with them.
