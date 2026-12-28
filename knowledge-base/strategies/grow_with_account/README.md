# Option 2 with sizes that grow with the account (written Dec 28 2026, before any run)

Nil, Dec 28 2026: "We should let it grow" (sizes are fixed dollars today, so gains don't compound). This sizes two
pieces already tested and live on paper; it is not a new strategy. Design years 2016-2024 only; 2025-2026 stay locked.
Counted under the fresh count (2 sizing rules). Nothing live changes; any change needs Nil's yes to exact lines and his
signature.

## Versions

- F, fixed dollars (option 2 as it runs now): overnight hold $33,333 a fund ($100,000 in all), QQQ pair $200 risk a
  trade trimmed at $100,000 a trade.
- G1, grow both ways: overnight hold one third of the equity at the prior close per fund; QQQ pair 0.2% of that equity
  a trade, trimmed at 100% of that equity a trade. Sizes rise after gains and fall after losses.
- G2, shrink only: as G1, but never above today's fixed sizes (so it falls after losses and comes back, never past
  $33,333, $200 and $100,000).

Equity is read once a day, at the prior close, as the live system reads it at the session start; nothing is resized
during a day.

## Stops (as live under option 2, all already shares of equity)

1% day stop (of the day's starting equity; the night does not count), 15% total stop from the high (the test stops
trading there), and the night review stop (a whole night losing over 3.5% of what was held; counted, not applied,
because live it pauses the hold for Nil's review).

## Reported

For each: end balance, average a month and a day in 2016-2018 and in 2022-2024, worst drop in dollars and percent,
days the 1% stop hit, nights the night stop would hit, whether the 15% stop hit. Also how long growth alone would take
from option 2's average daily result to $250 a day.

## Result (Dec 28 2026, report knowledge-base/research/patterns/grow-2026-12-28.md)

Grow both ways: $354,876 at the end of 2024 against $229,119 for fixed dollars; $57 a day in 2016-2018 and $148 a day
in 2022-2024 (fixed: $48 and $51); worst drop -$17,465 (-8.6% from the high; fixed -$8,892, -6.4%); worst day -$9,288
(a night, which the 1% day stop leaves out under option 2); 9 of 9 years up; no 1% day stop, 1 night review stop, the
15% stop never hit. Shrink only: same as fixed dollars (the account never fell below $100,000). Fixed dollars made
14.4% a year on $100,000, so growth alone takes about 11 years to reach $250 a day. Fresh count 53. Sized on the same
years it is judged on, so it flatters. Draft lines: knowledge-base/plans/grow-with-account-lines.md on branch
claude/grow-draft (not merged).
