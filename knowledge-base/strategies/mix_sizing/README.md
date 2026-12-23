# The most a mix of tested pieces could make inside the 10% stop (written Dec 23 2026, before any run)

Nil, Dec 23 2026: "1100 is a start" / "not the destination" ($1,100 a month as a first milestone, $3,000 later).
This sizes pieces already tested; it is not a new strategy and not a second try at anything that failed. Design years
2016-2024 only; 2025-2026 are used for the pair and the overnight hold and are not used here. Nothing live changes.
Mixes sized on these years will look better than they would do later.

## Pieces (daily profit and loss, 2016-2024)

- PAIR: the QQQ pair as it trades live ($50 risk a trade).
- ON: the overnight hold, sell at the open (knowledge-base/strategies/overnight_sizing), $5,000 a fund.
- SUP: SPY held only in an up-trend (knowledge-base/strategies/trend_hold, configuration HS), $10,000.
- SPY: SPY bought and held, $10,000.

## Mixes (4, counted in the fresh count)

M1 PAIR + ON; M2 PAIR + ON + SUP; M3 PAIR + SPY; M4 PAIR + ON + SPY.
Weights: each piece is first set to the size at which its own 2016-2024 worst drop is $1,000 (equal worst drops).
The whole mix is then scaled by one number, as far as the room rule allows. Sizes scale linearly (whole shares
ignored).

## Room rule (fixed now) on a $100,000 account

1. Worst drop over 2016-2024 at most $6,000 (leaves 40% of the 10% stop spare).
2. No day losing more than $1,000 (his 1% day stop, counting the night before, as the paper plan proposes).
3. At most $100,000 held overnight (no borrowing).
4. The pair at most 3 times today's size (the $150 hard cap per trade).
The binding limit is reported. As information only, the same mixes are also shown with rule 2 left out, to show what
his 1% day stop costs; that is not a pick.

## Reported

For each mix at its largest allowed size: average month, worst drop, worst year, years up, worst day, each piece's
size, and the limit that binds; how far the best is from $1,100 a month.
