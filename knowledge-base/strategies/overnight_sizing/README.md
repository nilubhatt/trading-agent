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
