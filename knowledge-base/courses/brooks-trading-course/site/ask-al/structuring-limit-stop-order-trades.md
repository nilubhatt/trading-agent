# Ask Al: Structuring limit and stop order trades
- URL: https://www.brookstradingcourse.com/ask-al/structuring-limit-stop-order-trades/
- Date: January 8, 2017 (trading room of Jan 27, 2016; 2:32 video with short written answer)
- Citation id: "Brooks site, Ask Al: Structuring limit and stop order trades"
- Read as text on the public site, Dec 16 2026. Paraphrase below.

## Questions and Al's answers
**Q1. Buying with limits vs stops: does the probability need to be 40% or 60%?** [orders, risk, scaling, stops, trading-ranges]
- "a little bit tricky." With limit orders he usually uses a wide stop and scales in, so risk is large;
  that is justified only by high probability, which scaling in creates.
- On about 90% of bars you can buy or sell at any instant and make money if structured well; about 10%
  of bars (e.g. his bars 25–27) only buying works. On that day only 3 of 81 bars (about 4%) gave him a
  very high (well above 60%) confidence in the next move.
- Rule of thumb: about 10% of bars have ≥ 60% probability of direction over the next few bars; on the
  other 90% he is never sure it is above 60%, sometimes only 40%. On those bars, bull or bear probability
  is 40–60%, so either side can be structured; when it is 40–60%, a well-structured and managed trade
  "probably" has a 90% chance of ending profitable (his claim; no data given).

## Ours (interpretation for 5-minute ETF code)
- The 10% / 90% split is a measurable prior: in our data the share of bars after which a 1-bar-ahead or
  few-bar direction is ≥ 60% predictable (e.g. P1 bars) should be ~10%.
- The "90% profitable if managed" claim relies on wide stops plus scale-ins: our pre-budgeted scale-in
  (B40, B85b) is the only form we allow; treat his 90% as untested and likely cost-sensitive.

## Candidate rules
- Limit + wide stop + scale-in: same as B40 (pre-budgeted).
- Only-buy bars (10%): same as F55 P1/P2.
