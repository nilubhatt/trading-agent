# Overnight hold beside the QQQ pair: how much to hold (plan written Dec 23 2026, before any run)

Nil, Dec 23 2026: "Yes, work it out", answering the suggestion to look at the overnight hold as a second, boring earner
beside the QQQ pair: how much to hold, how the two do together, and the worst nights. Paper stays flat by the close
until he signs a change. History only; nothing is built live or deployed.

**Label that stays on every result:** this is a choice of how much market to own overnight. The rule FAILED the
random-entry check in fresh list 1 (random nights earned as much): it is paid for owning the market, not for timing.

## The rule, unchanged from fresh list 1 (knowledge-base/strategies/fresh_list_1, "ON")

SPY, QQQ, IWM. On a session the fund is in an up-trend (15:55 price above its 100-day average, the average higher than
twenty sessions earlier), buy at the 15:55 open, sell at the next session's first open. Spread and fees as before.
Nothing re-tuned. Design years 2016-2024 only; 2025-2026 stay locked unless Nil says yes.

## What is worked out

1. **Sizes** (per fund; three funds): $5,000, $10,000, $15,000 (as tested), $25,000, $33,000 (about $100,000 in all, the
   most without borrowing on a $100,000 account). For each: dollars a year, years up, green days, worst drop, the ten
   worst nights with dates.
2. **With the QQQ pair as it trades live** (quiet-market rule on, real Brooks stop, fill buffer, $50 risk): the same
   numbers for both together at each size; against SPY bought and held with $100,000, in dollars and scaled to the
   same worst drop.
3. **Against his hard rules** (they don't change), on a $100,000 account: nights that lost over 1% of the account,
   days that lost over 1% counting the night, and whether the 10% drop from the high was ever hit. Stress nights
   worse than the data: the largest one-night fall of each fund in 2016-2024 on every night (trend check or not),
   a March-2020-size fall (SPY's open on Mar 16 2020 against Mar 13's close), and a 1987-size fall (-20% overnight on
   all three). Name the largest size that stays inside his rules with room to spare, defined before the run as: the
   worst night in the data under 0.5% of the account, and a 1987-size night under 5% (half the 10% stop).
4. **Every night instead of the trend check** (same funds and times, no check): profit and drops, as information
   only, not a new pick.
5. **Fills:** the tested entry is the 15:55 bar's open; a real market-on-close order fills at the 4:00 close. Same run
   with entry at the close price, to show the difference. Exit at the first open stands for the opening auction.
6. **What paper would take:** the code, guardrails and settings that would change, how the system treats a position
   held over the close, close and open orders, whether the 1% and 10% stops still work overnight, and what Nil signs.

## Counted trials (fresh count)

Sizes alone scale one rule already counted (FL1|ON) and change none of its ratios, so they add no trial. Counted as new
versions: every night (FL2|ON_EVERY), and the pair together with each of the five sizes (FL2|PAIR+ON_5k ... _33k):
6 new trials. The fill check (close price entry) is a cost check, not a version.

## Recommendation rule (fixed before the run)

Pick the largest size that stays inside his rules with room to spare (point 3). If even $5,000 a fund fails that, or
the mix with the pair at that size has a lower Sharpe than the pair alone, the report says it isn't worth it.

## Result (Dec 23 2026, run 51247757683; two earlier runs crashed before any result, at trial logging)

Report: knowledge-base/research/patterns/overnight-sizing-2026-12-23.md. Fresh count now 10 (old count on record 3,558).
- Pick by the rule above: **$5,000 a fund** ($15,000 overnight in all). Worst night in the data -$494 (Feb 24 2020);
  a March-2020-size night -$1,654; a 1987-size night -$3,000. Larger sizes fail the room rule.
- With the QQQ pair as it trades live: $2,749 a year, up 9 of 9 years, worst drop -$1,360 (smaller than the pair alone,
  -$1,821), Sharpe 1.98 (pair alone 1.44); no day over 1%; 10% stop never hit. SPY held, scaled to the same worst drop,
  made $555 a year.
- Every night instead of the trend check ($15,000 a fund): $5,262 a year but worst drop -$15,617 and the 10% stop hit
  on Mar 16 2020; the trend check kept the hold out of March 2020.
- Fills: buying at the 4:00 close made slightly more than the tested 15:55 bar ($37,212 vs $35,316 at $15,000 a fund).

## What paper would take (from reading the code, Dec 23)

- guardrails.py: FLATTEN_BY_ET = 15:55 is a locked guardrail ("No overnight risk"). The repo rules forbid editing it;
  any overnight sleeve needs Nil's explicit decision and a reviewed change to that guardrail and its lock test.
- live/runner.py treats any position left from an earlier session as a leftover and closes it each morning; it would
  have to know the sleeve's positions.
- live/broker.py sends only market/day orders; the sleeve needs a market-on-close order (in before 3:50 PM ET) and an
  opening order (OPG, in before 9:28 AM ET) or a market order at 9:30.
- Stops: the 10% drop from the high is checked on account value every minute, so it sees an overnight loss at the open.
  The 1% day stop does not: the day's starting value is taken after the gap, so a night's loss never counts toward it,
  and nothing can stop a loss while the market is closed.
- Nil signs: the guardrail change (his decision), then new settings (overnight_hold on SPY, QQQ, IWM at $5,000 each).
- Left out of the costs: auction price impact (small at $5,000), taxes. Dividends are earned (adjusted prices).

## Correction (Dec 23 2026, after the three reviews)

Under knowledge-base/rules/trial-count.md rule 3, the overnight hold reuses the up-trend rule of tests that failed
(trend_hold, swing_trend), so its deflated Sharpe belongs on the old count: 0.66, a fail, not 1.00. The "Deflated
Sharpe (fresh)" figures for it, CR1, CR2 and never-sell are not support. "CH|CR2 passed: true" in trials-new.jsonl
means "helped on bad nights", not a strategy pass.
