# Trend-day repeat without the one-index-bet limit (pre-registered Dec 18 2026)

Written and committed BEFORE any test. Nothing below changes after a result; a fail is final.

## Why

The trend-day repeat rule (strategies/trend_repeat/README.md) FAILED on Dec 18 2026. In that test the live
Dec 16 lesson "one index bet per direction" (SPY, QQQ and IWM move together) turned down about 5,600
re-entry signals, which kept it to 1.7 trades a traded day. Nil asked on Dec 18 to test the same rule without
that limit ("Test it").

This is a NEW idea with its own page, not a re-tune of the failed rule: the rule itself is unchanged.
Expected risk, written down before the test: on days that look like trend days but are not, the extra
trades should lose too, since the failed test lost $21,181 on such days.

## The rule

Exactly strategies/trend_repeat/README.md (Always In context, pullback entry, stop past the pullback and at
least 0.6 x R, risk 0.05% of the account, fixed target 2R = 0.1% of the account, re-entry with no limit of
its own, stop re-entering after Always In is lost, two stop-outs in a row or 15:30, flat by 15:55, both
ways), with one change: the "one index bet per direction" check is switched off for this test, in memory
only. SPY, QQQ and IWM can then each hold a trade the same way at the same time (still at most 3 open
positions, the signed setting).

Everything else stays: risk gate, 1% day stop, 10% halt, sit-out rule, the other four Dec 16 lessons (fill >
40% of stop room closes, skip if costs > 10% of risk, news blackout, profit lock is off here as before
because the stop never moves), $50,000 notional cap, fill buffer, spread, fees and stop slippage, up to 30
trades a day in memory.

## Versions (2)

| Version | Needs a tight channel |
|---|---|
| free | no |
| free_tight | yes |

## Pass rules (each version on its own; all must hold)

1. Net profit after all costs over 2016-2024 (one fresh $100,000 account a year).
2. Made money in at least 70% of the 9 years.
3. Beat random entries in at least 95% of 200 draws (same method as trend_repeat).
4. PBO across the 2 versions under 0.2.
5. Deflated Sharpe at least 0.95, counting every trial in research/patterns/trials.jsonl (the 4 trend-day
   repeat trials so far included).
6. Random-walk gate: on a random walk with jumping daily volatility it must NOT beat random 95%.

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper only on Nil's
signature. Going live would also need the one-index-bet lesson changed in code, which is Nil's call.
A fail is final.

## Also reported

The same facts as trend_repeat (win rate vs needed, cost share, trades a day on winning vs losing days,
days +1%, days at the 1% stop, strong vs other days, signals turned down) and the $10,000 account case.

Code: src/trading_agent/research/trend_test.py (`--name repeat-free`, action `trend`).

## Status: FAILED (Dec 18 2026, run 50231507922; final, no re-tuning)

Results: knowledge-base/research/patterns/trend-day-repeat-free-v1-2026-12-18.md.

- free: -$2,036 over 2016-2024 (3,270 trades), 4/9 years up, beat random 48%, PBO 0.68, deflated Sharpe 0.00.
- free_tight: +$27 (575 trades), 4/9 years up, beat random 57%.
- Lifting the limit raised trades from 1.7 to 2.7 a traded day (most 13) and made the loss bigger, as written
  down beforehand: +$31,081 on strong trend ETF-days, -$33,117 on other days.
- Win rate 38% against 38% needed; only 15% of trades reached the target. No day reached +1% (best +$616),
  none hit the 1% stop. Costs (spread and fees) about $1 a trade, 1% of the $100 target.
- $10,000 account: free -$159, free_tight +$118 (6/9 years, beat random 85%; facts only, not judged).
