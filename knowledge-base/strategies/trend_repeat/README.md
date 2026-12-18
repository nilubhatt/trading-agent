# Trend-day repeat: many small fixed-target trades with the trend (pre-registered Dec 18 2026)

Written and committed BEFORE any test. Nothing below changes after a result; a fail is final.

## Why

Nil, Dec 18 2026 (after the trend-day pullback rule failed, strategies/trend_day_pullback/README.md):
"the target for each trade is around 0.1% and there's no upward limit of how many trades we can do in a
day... it can even be the same instrument as many time as possible... we buy then sell and if it's still
upward buy again and sell again.. then the issue with losing to trailing stop goes away", and "it's same
way other side on shorts.. sell and buy again sell and buy..". He asked for it to be tested now.

The earlier 0.1% scalps (research/patterns/scalp-facts-2026-12-16.md) all lost, mostly to costs: they
traded every day in both directions. This rule differs in two ways: it only trades once the day is
already a one-way day (Always In), and only in that direction.

## The rule (SPY, QQQ, IWM; 5-minute bars; long and short are mirror images)

Same day context as the pullback rule (strategies/trend_day.py):
- Daily ATR D = average true range of the last 14 completed sessions. R = 14-bar 5-minute ATR.
- Opening range (OR) = first 6 bars (09:30-10:00).
- **Always In Long** (all three): the last two closes above the OR high; close - day's open at least
  0.5 x D; at least 70% of today's closes above the 20-bar EMA. Always In Short is the mirror.

Entry (every time, including re-entries): while Always In Long, after at least one pullback bar (a bar
that does not make a new high of the day), the first bull bar that closes above the prior bar's high.
Market order at the next bar's open. Signal bars ending 10:05 to 15:30 ET.

Stop: 1 cent below the pullback's low, and at least 0.6 x R below the signal close. Size: the engine's
$100 risk per trade (settings v5). The stop does not move: no breakeven, no trailing stop, no giveback,
no profit lock (Nil: the fixed target replaces the trailing stop).

Target (two versions, below): fixed take-profit. The engine checks it at each bar's close and exits at
the next open (the live engine has no resting limit order; this is how it would trade live).

Re-entry: straight after a target exit, the next qualifying signal is taken (same ETF, same day), with no
limit of our own on entries per ETF.

Stop re-entering that ETF for the day when: (a) the day is no longer Always In that way, or
(b) two trades in a row on it hit their stop, or (c) after 15:30. Flat by 15:55 as always.

Everything else is the live engine with settings v5: risk gate, 1% day stop, 10% halt, sit-out rule, the
five Dec 16 lessons (one index bet per direction, fill > 40% of stop room closes, skip if costs > 10% of
risk, news blackout), $50,000 notional cap, fill buffer, spread, fees and stop slippage. Trades per day:
the signed settings allow 12; Nil said no upper limit, so the test uses the code's hard cap of 30
(in memory only; going live above 12 needs his signature).

## Versions (4)

| Version | Target | Needs a tight channel |
|---|---|---|
| acct | $100 profit (0.1% of the $100k account, = 1 x the $100 risk) | no |
| acct_tight | $100 profit | yes (pullbacks <= 3 bars, <= 2R deep, <= half the leg, as in the pullback rule) |
| price | price moves 0.1% from the fill in our favour | no |
| price_tight | price moves 0.1% | yes |

## Pass rules (each version on its own; all must hold)

1. Net profit after all costs over 2016-2024 (one fresh $100,000 account a year).
2. Made money in at least 70% of the 9 years.
3. Beat random entries in at least 95% of 200 draws: the same number of trades, each on a random index
   ETF design day, at a random bar from 10:05 to 15:30, a random way, held for the same number of bars
   (flat by 15:55), same notional, same costs.
4. PBO across the 4 versions (daily P&L) under 0.2.
5. Deflated Sharpe at least 0.95, counting every trial in research/patterns/trials.jsonl.
6. Random-walk gate: on a random walk with jumping daily volatility it must NOT beat random 95%.

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper only on Nil's
signature. A fail is final: no re-tuning; a new idea needs a new page.

## Also reported (facts)

- Trades per day when it trades, win rate, average win and loss, cost per trade in $ and as a share of
  the $100 target, and how that compares with the earlier 0.1% scalps.
- Strong trend days (open to close 1%+, close in the outer fifth): how many traded, net on them, net on
  other days.
- Dec 17 2026 worked example (SPY, QQQ, IWM), from the 1-minute bars in data/bars/1min/ made into
  5-minute bars. Only 3 earlier sessions are in the repo, so that day's daily ATR is from 3 sessions:
  an illustration, not part of the test.

Code: src/trading_agent/strategies/trend_repeat.py, test src/trading_agent/research/trend_test.py
(`--name repeat`, action `trend`).
