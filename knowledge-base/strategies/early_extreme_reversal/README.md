# Early-extreme reversal after 11:00 (pre-registered Dec 18 2026)

Written and committed BEFORE any test. Nothing below changes after a result; a fail is final.

## Why

Candidate 1 on the senior expert's first ranked list (knowledge-base/sme/ranked.md, Dec 18), written
from the whole knowledge base after Nil asked (Dec 18) that "our agents can formulate different
strategies and come out with one that works". Brooks (failed new low/high of the day, reversals at the
18-bar range edge, reversals only at a level) and Nison (spring/upthrust) say a probe of an established
extreme tends to fail. Our own measurements of the open back it (research/patterns/brooks-open-facts-2026-12-14.md):
the day's high or low is in by 10:05 on 69% of days vs 37% on a random walk, and after an 18-bar break
the other end holds 87% vs 63%.

Context (Nil, Dec 16: test strategies in their context): index ETFs only, after 11:00, ordinary days.

Closest earlier tests and why this is a new idea, not a re-tune: Q90 (second entry at a new 20-bar
extreme) and Q53 (two-bar reversal at a 12-bar extreme) lost on sector ETFs; O3f (fade the first 30
minutes back to the open) lost everywhere; the course false_break_fade at prior-day and opening-range
levels had no edge. Those were anchored to rolling bar extremes, prior-day levels or fixed early
times. This rule is anchored only to the day's own high and low as they stand at 11:00, trades only
after 11:00, only SPY/QQQ/IWM, and aims at the day's midpoint.

## The rule (SPY, QQQ, IWM; 5-minute regular-hours bars; long is the mirror of short)

- Bar n is the n-th 5-minute bar of the day (bar 1 = 09:30-09:35). R20 = mean high-low range of the
  last 20 bars of the day (all bars so far when fewer than 20).
- At the close of bar 18 (11:00 ET): H18 = day high, L18 = day low.
- Signal bar (short), bars 19-60 (closing 11:05-14:30): a bear bar (close < open) whose body is at
  least 40% of its range and whose close is in the lower third of its range, with its high at least
  H18 - 0.25 x R20 and at most H18 + 0.5 x R20 (a small new day high is allowed).
- Trigger: the live engine has no resting stop entry, so a sell stop 1 cent below the signal bar's
  low becomes: the very next bar closes below the signal bar's low -> sell short at the open of the bar
  after it (market order, as the engine trades live). If the next bar does not close below, the signal
  is dropped.
- Stop: 1 cent above the highest high of the day at the trigger bar's close. It never moves (no
  breakeven, no trailing, no giveback, no profit lock).
- Skip if risk (stop - trigger close) is more than 1.5 x R20, or if the target is less than 1 x risk
  from the trigger close.
- One trade per ETF per day. The engine's one-index-bet-per-direction lesson applies.
- Size: risk 0.05% of the account ($50 on $100,000), Nil's Dec 18 cap, whole shares.
- Ordinary days only, decided at the open from data known then: skip the day if the ETF opened 1.5%
  or more from its prior close, if the prior day's range was more than 2.5 x the average range of the
  20 days before it, or if it is a scheduled FOMC day. The engine's release blackout (no entries 30
  minutes before to 10 after CPI, jobs, FOMC) also applies.

## Versions (2, differing only in the exit)

| Version | Exit |
|---|---|
| mid | target: the midpoint of the day's high-low range at the signal bar's close; checked at each bar's close, out at the next open. Otherwise 15:55. |
| close | no target: hold to 15:55 unless stopped. |

## Everything else

The live engine with settings v5: risk gate, 1% day stop, 10% halt, sit-out rule, the five Dec 16 lessons,
$50,000 notional cap, fill buffer, spread, fees and stop slippage. One fresh $100,000 account a year,
design years 2016-2024 only; 2025-2026 stays locked.

## Pass rules (each version on its own; all must hold)

1. Net profit after all costs over 2016-2024.
2. Made money in at least 70% of the 9 years.
3. Beat random entries in at least 95% of 200 draws (same number of trades, random index ETF design
   day, random bar 11:05-14:30, random way, same hold in bars, same notional, same costs).
4. PBO across the 2 versions (daily P&L) under 0.2.
5. Deflated Sharpe at least 0.95, counting every trial in research/patterns/trials.jsonl.
6. Random-walk gate: on a random walk with jumping daily volatility it must NOT beat random 95%.

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper only on Nil's
signature. A fail is final: no re-tuning; a new idea needs a new page.

## Also reported (facts)

Trades, win rate, average win and loss, share of stops hit, cost per trade as a share of risk, results
by year and by ETF.

## Result (Dec 18 2026, run 50225696701): FAILED, final

Both versions lost over 2016-2024: mid -$95 on 191 trades (37% wins, 4/9 years up, beat random 48%),
close -$562 (28% wins, 4/9 years, 38%). PBO 0.39; deflated Sharpe 0. QQQ lost in both (-$640 to -$740);
SPY made $242-502. Wins averaged $75-101 against $43-44 losses, but only about a third of trades won:
the probe of the early extreme usually kept going (117-129 of 191 trades hit the stop). Full report:
knowledge-base/research/patterns/early-extreme-v1-2026-12-18.md. The rule stays off; no re-tuning.
