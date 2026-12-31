# The quiet-market rule switched off (written down before any run, Dec 31 2026)

Nil, Dec 31 2026, to "Should I ready and test turning the quiet-market rule off for QQQ only?": "Yes", then "And also
the quiet days rule". Read as: this same rule; QQQ is the change to sign, and the other funds are tested as research
only so he can compare. Design years 2016-2024 only; 2025-2026 stay locked. Fresh trial count: 2 trials (Q, A).

The rule: `sit_out.enabled` (sit_out.py). Off means no "market too quiet" check, no "first 15 minutes" wait and no
morning-bias floor on pace for that fund. Setup-quality floor, trend filter, news blackout, guardrails unchanged.

## Q: QQQ only (the change Nil would sign)
- The QQQ pair, as live (v16 pair: noise-band + Brooks hourly, flat by 3:55 PM), with the rule on vs off for QQQ.
- At today's sizes: the pair's $50 trades scaled to 0.2% of the account, the overnight hold at a third of the
  account a fund (grow_test's G1 path), and also at fixed option-2 dollars ($200 pair, $33,333 a fund).
- Reported: end balance, dollars a year, worst drop ($ and %), years up, day stops, the pair's trades.
- QQQ's overnight hold doesn't use the rule (it has its own trend check), so it is the same in both.

## A: every fund (research only, not for signing)
- The whole live desk at v16 (climax-range fade on SPY, IWM, GLD, UNG; opening-range on XLK, XLF, XLE; the QQQ pair
  at $200), fixed sizes at $100,000, one-index-bet limit off as live. Rule on everywhere vs off everywhere, plus QQQ
  off only. Reported per fund and in total: dollars a year, worst drop, years up.

## What would count
- Q supports the change if off makes more a year than on, with a worst drop no more than 10% deeper and at least as
  many years up. Otherwise I say so and recommend leaving the rule on.
- A is a comparison only. A fund where off does better is a lead for a later written-down test, not a change.
