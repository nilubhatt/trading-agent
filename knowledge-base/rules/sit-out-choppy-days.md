# Rule: sit out wild, choppy days (unless the day is going one way)

**Nil's rule, Dec 17 2026, in his words:**

> "it is important to sit out on a very volatile day unless we know it is not volatile. It is just
> going one way"

The other end of [sit-out-quiet-markets.md](sit-out-quiet-markets.md): a day that moves much more than
usual is a day to stand aside, unless it is plainly a one-way (trend) day.

## Status

Built Dec 17 2026, **off** (`chop_filter: false`). Goes live only when Nil signs it on with
`sign-params`, after the history test (plan: `knowledge-base/research/patterns/chop-filter-plan.md`).

## What the system does when it is on

- **Wild:** today's range so far is at least `wild_pace` (1.5) times the ETF's usual range by the same
  time of day over the last 10 sessions.
- **Too early to tell:** on a wild day, no entries until `chop_min_bars` (6) bars are in.
- **One-way:** efficiency of today's closes at least `trend_efficiency` (0.5), last close in the outer
  third of the range on the side of the move, closes crossed the middle at most
  `trend_max_mid_crosses` (2) times. Entries allowed (with `wild_trend_with_only`, only with the move).
- **Choppy:** wild and not one-way. No new entries while it stays choppy; open trades are managed as
  usual. Rejected signals carry the reason ("wild choppy day ...") into the journal and evening report.
- Code: `src/trading_agent/chop.py`; settings `groups.<g>.sit_out.*` (human-only, like the quiet-day
  settings; the nightly review can't change them).

## Result (Dec 17 2026): failed, stays off

History test on 2016-2024 (chop-filter-live-v5-2026-12-17.md), live settings v5, costs incl. stop
slippage, pass rules fixed beforehand:

- Whole account: -$14,673 off vs -$12,347 on (+$2,326 over 9 years, about $260 a year), better in 7
  of 9 years, but its removed trades beat random removals only 91% of the time (needs 95%) and PBO
  was 0.88 (needs under 0.2). Fail.
- Sectors (opening-range rule, the money-loser) carry almost all of the gain: +$2,193. Index group
  -$5 (slightly worse). Commodities +$138 on just 17 trades.
- The "wider" version passed on commodities only (+$244 from 12 removed trades in 4 years): too few
  trades to mean anything, and one pass in 12 group/version tries is what luck gives. Not used.
- The key finding: a day labelled one-way at 10:30 ET did NOT keep going one way more than other days
  (morning direction carried on 51%, same as ordinary days; rest-of-day efficiency the same). So the
  early-morning shape doesn't tell a trend day from a choppy one, which is what the rule needs.
- `with_move` gave the same trades as `main` (no against-the-move entries happened on one-way days).
- Random-walk gate passed (beat random 12% on fake data, so no built-in false edge).

Per the lesson "never change a pass rule after a failure", no re-tune. A new attempt needs a new
definition written down first (for example a later check time, or using the prior day and pre-market).
