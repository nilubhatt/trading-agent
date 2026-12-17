# Trend-day pullback (Al Brooks "Always In" + tight channel): rule written before any test

**Status: written Dec 17 2026, before the history test. OFF. Paper trading only after Nil signs it on
(`sign-params`).** Asked for by Nil on Dec 17 2026, after a strong up day on which the agent made $61.78:
"today we should have easily made the 1% target across [QQQ] or SPY etc". He then narrowed the study
to the regular index ETFs only (SPY, QQQ, IWM), not the 3x ones, at the usual $100 risk.

Honesty note: Dec 17 2026 itself was looked at (bar by bar) before this page was written. It is not
in the test: the test uses 2016-2024 only, and Dec 17 is used only as an illustration afterwards.

## Why this is not a rerun of what already failed

Simple trend-day rules were scanned on Dec 14 and failed (C05 "trend day" first hour, C10 "move of 0.5-1
ATR by 14:00, hold to the close", C16 opening drive, C08p VWAP pullback, Brooks B1-B9, O1-O5). Those were
one entry held to the close (or a fixed 2R target), judged in basis points. This rule is different in the
three ways Brooks stresses for trading a tight bull channel (lessons 43A, 43B):

1. It waits until the day is plainly **Always In** (two closes beyond the opening range, a big move from
   the open, most closes on one side of the EMA) and the channel is **tight** (small, short pullbacks).
2. It enters on **pullbacks**, buying the reversal up after a dip (43A-041, 43B-017/018), with the stop
   below the pullback's low (the most recent higher low, 43B-028), so the stop is small and the size at
   $100 risk is bigger.
3. It **re-enters** after being stopped out while the day is still Always In (up to 3 times a day,
   43B-023), and it is run through the real engine (sizing, risk gate, live exits, costs and stop
   slippage), judged in dollars on a $100,000 account.

## The rule (bull side; shorts are the mirror image)

5-minute bars, regular session. Index ETFs SPY, QQQ, IWM. Fixed numbers below are our choices (O)
written before the test; nothing is tuned to the results, and the nightly review cannot change them.

- **Daily ATR (D):** average true range of the last 14 completed sessions. No trade without 14.
- **Average bar (R):** the engine's 14-bar ATR on 5-minute bars.
- **EMA:** 20-bar EMA of 5-minute closes, carried over from earlier days.
- **Opening range (OR):** high and low of the first 6 bars (09:30-10:00).
- **Always In Long** at a bar's close (from the 7th bar on), all of:
  1. the last two closes are above the OR high (B, 43B-016);
  2. close minus today's open is at least 0.5 x D (O: a big day so far);
  3. at least 70% of today's closes are above the EMA (O).
- **Tight channel**, measured from the first close above the OR high to now (B checklist 43A-008/010/012,
  numbers O): no pullback lasted more than 3 bars, none was deeper than 2 x R, and none gave back more
  than half of the move from the day's low to the high before it. A pullback = the bars after a new
  high of the day until the next new high.
- **Entry:** while Always In Long and tight, after a pullback of at least one bar (a bar whose high
  stayed below the day's high), the first bull bar (close above open) that closes above the prior bar's
  high: buy at the next bar's open (the engine's market entry) (B: "buy above a bull bar", 43A-041).
- **Stop:** 1 cent below the pullback's low (B: below the most recent higher low), but at least 0.6 x R
  below the signal close (O: the engine rejects stops tighter than 0.5 R).
- **Window:** signal bars ending 10:05 to 14:30 ET. At most 3 entries per ETF per day.
- **Exit:** the stop, the engine's stop moves (see versions), or the 15:55 flatten. No target.
- Everything else is the live engine as signed (settings v5): $100 risk sizing, $50,000 notional cap,
  3 positions at once, the sit-out rule, the five Dec 16 lessons (one index bet per direction, profit
  lock, fill drift, cost check, macro-release blackout), the 1% day stop and 10% halt.

## Versions (4, all counted; the family for PBO)

| Version | Entry | Exits for the index group |
|---|---|---|
| `live` | the rule above (`trend_day_pullback`) | live settings v5 (swing trail 3 bars, lock from 1R keeping 50%) |
| `wide` | the rule above | Brooks-style room: breakeven at $100, trail from $200 below the lowest low of the last 12 bars (1 hour) less 0.2 R, giveback cap from $2,000 at 90%, profit lock off |
| `ctx_live` | + prior day and pre-market context (`trend_day_pullback_ctx`): longs only when the signal close is above the prior day's high and today opened at or above the prior close (no gap against the move) | live v5 |
| `ctx_wide` | the context rule | wide |

## Pass rules (judged on the index group, each version on its own; all must hold)

1. Net profit after spread, fees and stop slippage over 2016-2024 (one fresh $100,000 account a year).
2. Made money in at least 70% of the 9 years.
3. Beat random entries in at least 95% of 200 draws: the same number of trades, each on a random index
   ETF design day, at a random bar from 10:05 to 14:30, a random way, held for the same number of bars
   (flat by 15:55), with the same notional and the same costs.
4. PBO across the 4 versions (daily P&L) under 0.2.
5. Deflated Sharpe at least 0.95, counting every trial in `trials.jsonl`.
6. Random-walk gate: on a random walk with jumping daily volatility, the same version must NOT beat
   random entries 95% of the time (if it does, the test engine is fooling us).

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper trading only on
Nil's signature. A fail is final for this rule: no re-tuning; a new idea needs a new page.

## Also reported (facts, not pass rules)

- How many index ETF-days in 2016-2024 were strong trend days (open to close 1% or more, closing in
  the outer fifth of the range), how many the rule traded, and what it made on them.
- The per-trade risk that would have been needed to make 1% ($1,000) on an average strong trend day the
  rule traded. The $100 risk per trade, the $150 hard cap, the 1% day stop and the 10% halt are Nil's
  rules; this number is information for him, not a change.

Code: `src/trading_agent/strategies/trend_day.py`, test `src/trading_agent/research/trend_test.py`,
GitHub Actions "pattern research", action `trend`.

## Implementation notes (added when coding, before any history result; not rule changes)

- The engine keeps only 10 prior sessions for strategies, and the 14-session daily ATR needs 15, so the
  strategy keeps its own list of completed sessions. Going live would need the warm-up seeded with 15+.
- "Pullback bar" = a bar that does not make a new high (low for shorts); a bar that only equals the high
  counts as a pullback bar, and the pullback starts after the first bar that set the high.

## Status: FAILED (history test Dec 17 2026, final, no re-tuning)

Result: knowledge-base/research/patterns/trend-day-v1-2026-12-17.md (GitHub Actions run 50171654652).

- Net 2016-2024: live -$770, wide +$121, ctx_live +$262, ctx_wide +$1,096 (285-497 trades); 4-5 of 9
  years up; beat random entries only 53-70% (needs 95%); PBO 0.56 (needs < 0.2); deflated Sharpe 0.00.
- The rule does make money on strong trend days (+$4.5k to +$8.6k on the 82-158 it traded) but loses about
  the same on the days that looked like trend days at the time and then did not carry on. Same lesson as
  the choppy-day filter: the morning shape does not tell a trend day early enough.
- To make $1,000 on an average traded strong trend day it would need $1,105-$2,449 risk per trade (above
  the $150 hard cap), and the other days would lose about as much. Information only; the $100 risk, the
  $150 cap and the 1%/10% guardrails are Nil's rules.
- Random-walk gate fine (no false edge). Vault not read. Stays off.
