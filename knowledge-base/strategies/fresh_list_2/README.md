# Fresh list 2: daytime rules that put the idle money to work (written Dec 28 2026, before any run)

Nil, Dec 28 2026: "if we cannot make 1000$$ yet per day we are atleast making 250$ which 0.25% of our 100K to start
with consistenty averaged over the month", and "Yes, start the tests" to daytime strategies judged on the full
$100,000. Flat by the close. No single trade risks 1% of the account. Design years 2016-2024 only; 2025-2026 stay
locked. Counted under the fresh test count (knowledge-base/rules/trial-count.md); the old count is quoted beside every
result. Nothing that already failed is retried, and nothing live changes.

Already known (Dec 23 diagnosis, mix sizing): during regular hours the money in SPY, QQQ, XLK and XLF rose mostly
from 09:30 to 10:00 and from 14:00 to 15:30, and fell from 12:00 to 14:00 and in the last half hour. IWM, XLE, GLD and
UNG lost during regular hours. Both ideas below come from that pattern, so 2016-2024 are NOT unseen years for them:
only the random-days check (does the condition add anything?) and later paper trading can show an edge.

## Ideas (2 versions plus the two together = 3 trials)

- DW1, opening half hour in an up-trend: buy SPY, QQQ, XLK and XLF at the 09:30 open, $25,000 each, and sell at the
  10:00 open, only on days when the fund was in an up-trend at the prior session's 15:55 (the 100-day rule of the
  swing test). Reason: the diagnosis; Brooks, the opening move on a trend day often runs before the first pause.
- DW2, afternoon window in an up-trend: buy the same four at the 14:00 open, $25,000 each, and sell at the 15:30 open,
  only when the fund was in an up-trend at the prior 15:55 and the 14:00 open is above the day's 09:30 open. Reason:
  the diagnosis; Brooks, "always in long" on a trend day often resumes after the midday pause.
- DW1+DW2 together.

No stop (the hold is 30 or 90 minutes); costs are the usual spread and fees. Long only.

## Pass rules (unchanged)

Net profit after costs; beat random entries in at least 95% of 200 draws, where a random entry is the same fund in
the same window on a random day of the same year with no up-trend or price condition (so a pass means the condition
adds something); deflated Sharpe at least 0.95 under the fresh count; PBO under 0.2; up in at least 70% of years.

## Reported

For each: average profit a day against Nil's $250, years up, green days, worst drop, worst day, days losing over
$1,000 (his 1% day stop), and the same together with option 2 as it runs now (QQQ pair $200, hold $33,333 a fund).

## Also reported (sizing and capacity only, not trials)

- What $100,000 held long in each of these windows every day would have made, per fund ($ a day), as a ceiling.
- The QQQ pair at $50, $200, $500 and $1,000 a trade, trimmed at the $100,000 per-trade cap and untrimmed: $ a month,
  average money per trade against $50, share of trades trimmed, days losing over $1,000.

## Result (Dec 28 2026, report knowledge-base/research/patterns/fresh-list2-2026-12-28.md)

Nothing passed. DW1 -$11 a day (2/9 years up, beat random 18%), DW2 -$11 a day (1/9, 22%), both -$22 a day. Fresh
count now 38 (old count on record 3,555). Costs of XLK and XLF ate most of the windows. Ceiling: $100,000 held long
all day every day made $17 a day in SPY and $24 in QQQ after costs, and lost in the other six funds.
Correction: that run's QQQ pair trades were already $200 trades (v12) before being scaled as $50 ones, so its option 2
lines and pair-size table were wrong. Corrected, reporting only: knowledge-base/research/patterns/fresh-list2-sizing-*.md.
