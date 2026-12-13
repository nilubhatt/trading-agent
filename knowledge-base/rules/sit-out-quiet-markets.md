# Rule: sit out quiet markets

**Nil's standing trading rule, Dec 13 2026, in his words:**

> "I think one discipline to add is that we don't need to trade every day. If the market is not
> moving enough we should sit on the sidelines. It's fine. There will be days we can make 2,000,
> 3,000, who knows, but we don't need to trade every day unless the setup is favorable"

## What the system does

- Each ETF trades only while it is moving enough. From 15 minutes after the open, before any new
  entry, the engine compares today's range so far with what a normal day would have covered by
  then (its average range over the last 10 sessions, scaled by the square root of the time since
  the open). Below **75% of normal pace**, that ETF sits out. Code: `src/trading_agent/sit_out.py`.
- With fewer than 5 sessions of history, it sits out (it can't tell what quiet is yet).
- Signals that carry a setup score below 0.5 are not taken (only for strategies that score setups).
- The same rule covers TradingView alerts.
- The morning market-bias note can make the filter stricter on a day it expects to be quiet. It
  can never make it looser.
- The journal ("Market movement") and the evening report say which ETFs sat out and why. When
  every ETF sits out, the report says "Sat out: market too quiet".

## How the rest of the system treats it

- A day with no trades because of this rule is a **good** result. The discipline auditor reports
  it and never flags it.
- The nightly review agents are told the rule, may not propose changes aimed at trading more on
  quiet days, and cannot change these settings at all. Only a named person can, with
  `sign-params` (settings `groups.<group>.sit_out.*`, or per ETF under `symbols.<SYM>.sit_out`).

## Settings (defaults)

| Setting | Default | Meaning |
|---|---|---|
| `enabled` | true | the rule is on |
| `min_pace` | 0.75 | today's range must be at least 75% of a normal day's pace so far |
| `check_from_minutes` | 15 | no entries in the first 15 minutes |
| `lookback_days` | 10 | sessions that define a normal day |
| `min_history_days` | 5 | fewer than this and the ETF sits out |
| `min_setup_quality` | 0.5 | minimum setup score, for strategies that score their setups |

## Why the square root

Ranges grow with the square root of time when prices wander at random, so on an ordinary day the
pace stays near 100% whether it is 10:00 or 15:00. Real days are busier at the open, so the pace
tends to read high early and drift toward 100% by the afternoon; 75% leaves room for that.
These numbers are a first guess and will be checked against real paper results.
