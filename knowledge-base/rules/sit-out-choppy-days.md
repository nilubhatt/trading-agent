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
