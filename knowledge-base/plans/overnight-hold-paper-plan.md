# Overnight hold on paper: plan for Nil's review (Dec 23 2026)

Nil, Dec 23 2026: "go on. .. let's do it.. every step we take we come closer to find out what will work for us.. I am ok
to start maing 3000 a month and we will grow from there". This is a written plan only. No code, settings, guardrail or
deploy changes until he signs.

## In plain words

**What changes**
- Today every position is closed by 3:55 PM, and that rule is locked in the code. The change adds one narrow exception:
  a strategy called the overnight hold may keep SPY, QQQ and IWM overnight, at most $5,000 in each, $15,000 in all.
- It buys at 3:55 PM only on days a fund is in an up-trend, and sells at the next morning's open. Nothing else is held
  overnight.
- What stays locked: the 1% day stop, the 10% stop, the risk caps, paper only, and flat by 3:55 PM for every other
  strategy, the QQQ pair included.

**What can happen overnight**
- Worst nights in the tests at this size: -$494 in 2016-2024 (Feb 24, 2020) and -$305 in 2025-2026.
- A night like March 16, 2020 would cost about -$1,650, and a 1987-size fall about -$3,000. The 10% stop is $10,000.
- No stop works while the market is closed: the loss is wherever the price opens.
- Today the 1% day stop doesn't count a night's loss, because the day's starting value is taken after the opening gap.
  I suggest counting it: the day starts from the value at the prior close. A night that loses over $1,000 then stops
  trading for that day at the open, and the shares are sold.

**How orders go in and out**
- In: a market order at 3:55 PM, as tested. If it isn't filled by 3:58 PM, it's cancelled and nothing is held that night.
- Out: an order for the opening auction, placed before 9:28 AM. If that fails, a market order at 9:31 AM, tried again each
  minute, with an alert.
- A fund halted at 3:55 PM isn't bought. A fund halted at the open is sold when trading starts again, with an alert.
- Half days (1 PM close) are skipped, as in the tests. I'll confirm how the system handles half days before building.
- Weekends and holidays: Friday's hold is sold at Monday's open. The tests included those nights.
- The QQQ pair is always flat by 3:55 PM and starts no earlier than 10:00 AM, so the two never hold QQQ at the same time.
  If the pair is closing QQQ at 3:55 PM, its sale goes first.

**Switching it off, and what you sign**
- One CloudShell line turns it off. Anything already held is sold at the next open. The manual pause also stops new buys.
- You would sign three things, in order:
  1. Your yes, in your own words, to the exact guardrail lines, which I'll show you. The guardrail file is one I may not
     edit without that.
  2. Your yes to the deploy.
  3. The settings that switch it on for SPY, QQQ and IWM at $5,000 each.

**When the paper trial ends**
- It stops at once for a review if a night loses more than $1,000, or if fills come in worse than the tests by more
  than 0.05% a trade on average. The 10% stop halts everything anyway.
- Your rule: 50 paper trades, then you decide. At about two funds held a night, that's around five weeks.
- Before it starts, I'll write down what 50 trades made in 2016-2024, so the paper result is judged against a number fixed
  in advance.
- The bounce exit (waiting for half the fall back) places no orders. Each bad morning the system notes what it would have
  done with that day's real prices, and the nightly report shows it beside the actual sale at the open, the way the
  UNG/GLD overnight shadow already works.

**The three independent reviews (your Dec 14 rule)**
- Not done yet: not for the overnight hold, and not for the QQQ pair, which went to paper on your decision without
  passing every check.
- Plan: before the overnight hold trades, three separate reviewers, each given the code and data but not my
  conclusions, check that nothing uses information from after 3:55 PM, that fills and costs are right, and that the
  locked-years run and its dry run match. Their findings come to you. I suggest doing the same for the QQQ pair.

**Your $3,000 a month**
- At today's sizes, the QQQ pair and the overnight hold together made about $228 a month in 2016-2024 and $166 a month in
  2025-2026.
- $3,000 a month is $36,000 a year, 13 to 18 times that.
- Making them bigger runs into limits: the pair's risk per trade can't go above $150 (the hard cap, 3 times today), and
  $5,000 a fund was the largest overnight size with room inside your rules.
- At the mix's ratio of yearly profit to worst drop, about 2 to 1, $36,000 a year would come with a worst drop near
  $18,000, almost twice your 10% stop.
- What it would take: more earners like these that make money on different days, and later a larger account, as you
  plan with real money. Your first milestone of $1,100 a month is next: I'll work out the most a mix of what we have could
  have made inside the 10% stop.

## Technical part

- guardrails.py (locked file, needs Nil's own words): new locked constants OVERNIGHT_STRATEGY = "overnight_hold",
  OVERNIGHT_SYMBOLS = ("SPY", "QQQ", "IWM"), OVERNIGHT_MAX_NOTIONAL_PER_SYMBOL = 5_000, OVERNIGHT_MAX_TOTAL = 15_000, all
  added to LOCKED_NAMES. FLATTEN_BY_ET stays 15:55 for everything else. The 1% day stop's baseline becomes the prior
  close's equity (RiskGuard.start_day takes it from the end-of-day state).
- engine.py: the flat-by-close exit and the "too close to the close" entry block skip only overnight_hold positions, and
  only within the caps above; risk_gate.py checks the overnight caps on every order.
- strategies/overnight_hold.py: the rule as tested (15:55 trend check on SPY, QQQ, IWM; out at the next open),
  hold_exits = True, behind a symbol-level setting that is off by default.
- live/runner.py: the morning leftover closer leaves overnight_hold positions alone until the exit time, then closes
  them as usual; end_of_day() no longer treats them as a safety flatten. Half days: skipped.
- live/broker.py: an opening-auction order (time_in_force "opg") for the exit, with the market-order fallback.
- shadow: a bounce-exit shadow beside shadow_overnight.py, no orders, in the nightly report.
- Tests: the guardrail lock test updated for the new names; new tests for the caps, the exit timing, the leftover
  handling and the 1% baseline; behavior fingerprints refreshed. pytest -q before any commit.
- Costs left out of the tests: opening-auction price impact (small at $5,000) and taxes once money is real. Dividends are
  in (adjusted prices; a holder over the ex-date gets them).

## Corrections after the three reviews (Dec 23 2026; knowledge-base/reviews/2026-12-23-overnight-hold.md)

- **The 1% day stop already counts a night's loss.** I said it didn't; that was wrong. The day starts from Alpaca's value
  at the prior close. No guardrail change is needed for it. Two side effects to handle: a halt must also sell the
  overnight shares (today the morning halt only sells what the engine opened that day), and a bad night leaves less room
  for the day's other trades, so the QQQ pair can be blocked that day.
- **The 15:55 buy needs its own step.** As the code stands, the 3:30 PM no-new-trades time, the one-position-per-fund
  rule (the pair or the climax-bar strategy holding a fund at 3:55), the open-position cap and the quiet-market and news
  filters would block or skip it. It gets a dedicated step after the day's exits, a written list of what it bypasses,
  and a count of skipped nights. A market order at 3:55 PM, not a market-on-close order (those must be in by 3:50 PM).
- **A step before the open** places the sale at the opening auction; today nothing runs before 9:30 AM.
- **A ledger of each night**: the fills beside the test's prices, so the 50 trades and the fill check can be counted.
- **The fill trigger was too loose.** The edge is about $2.60 a trade (0.05% of $5,000), so fills 0.05% worse would wipe
  it out. Stop for a review if fills average more than 0.015% worse than the test, and review any night past $500. Fifty
  trades can't judge profit (one night swings $40-50); the trial checks that fills and operations match the test.
- **Dividends:** about $100 a year of the tested $1,270 is dividends; paper trading may not credit them, so paper runs a
  little low.
- **Half days:** the test held through them; live will sell at the half day's open (with the early-close fix).
- **Trend inputs:** the live trend check needs about 125 adjusted daily closes; the live system loads 45 unadjusted.
- **Counting:** under the test-count rules the overnight hold's deflated Sharpe belongs on the old count (0.66, a fail),
  because it reuses the up-trend rule of tests that failed. It stays what it was called: owning the market overnight.
- **The exact guardrail lines** are in knowledge-base/plans/overnight-hold-guardrail-lines.md: only the exception to
  flat by the close, four locked numbers.
