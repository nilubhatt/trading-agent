# DRAFT for Nil's review: sizes that grow with the account (Dec 28 2026)

Nil, Dec 28 2026: "We should let it grow". This is a draft on a branch. Nothing here is merged, deployed or signed.
It needs Nil's yes, in his own words, to these exact lines, then a deploy, then his signature on the settings.

## In plain words

- The overnight hold: one third of the account a fund (now a fixed $33,333), all three funds at most the whole account
  (no borrowing).
- The QQQ pair: 0.2% of the account a trade (now a fixed $200), never more than the whole account in one trade.
- Sizes are worked out once a day from the account's value at the prior close, as Alpaca reports it at the session
  start. To stop a bad reading from oversizing a trade, the value used is never more than 10% above the end-of-day
  value our own end-of-day job recorded the day before; if it is, the smaller one is used and an alert is raised.
- The 1% day stop and the 15% total stop already move with the account (they are shares of the day's starting value
  and of the high), so they need no change.
- Every other strategy keeps its fixed $100 budget and the $150 cap.

## Guardrail lines (src/trading_agent/guardrails.py)

Before:
```
OVERNIGHT_MAX_NOTIONAL_PER_SYMBOL = 33_333.0
OVERNIGHT_MAX_NOTIONAL_TOTAL = 100_000.0
...
HARD_MAX_RISK_SIGNED_SHARE_USD = 210.0
HARD_MAX_NOTIONAL_PER_TRADE = 100_000.0
```
After:
```
# The overnight hold's caps as shares of the account at the prior close (Nil, <date>: "We should let it grow"):
# a third of it a fund, the whole of it in all (no borrowing).
OVERNIGHT_MAX_SHARE_PER_SYMBOL = 1 / 3
OVERNIGHT_MAX_SHARE_TOTAL = 1.0
...
# The QQQ pair's cap as a share of the account: 0.2% a trade plus 5% for fills.
HARD_MAX_RISK_SIGNED_SHARE_PCT = 0.0021
# One trade never holds more than the whole account (at $100,000 this is today's $100,000 cap).
HARD_MAX_NOTIONAL_SHARE_PER_TRADE = 1.0
# Sizing reads the account once a day; a reading more than 10% above our own last recorded end-of-day value is not
# trusted: the smaller value is used and an alert is raised.
SIZING_EQUITY_MAX_JUMP = 0.10
```
LOCKED_NAMES swaps the three dollar names for the four new ones. HARD_MAX_RISK_PER_TRADE_USD (150), the 1% and 15%
stops, flat by the close and the paper-only address are unchanged.

## Signed settings change (sign-params, after the deploy)

- account.max_notional_per_trade (now $100,000) becomes account.max_notional_share = 1.0.
- symbols.QQQ.strategies.qqq_pair.params.risk_share stays 2.0, but the pair's budget becomes 0.1% of the account
  (account.pair_budget_share = 0.001), so 2.0 x 0.1% = 0.2%.
- No change to the hold's switches.

The code for this is not written yet; it would be built and reviewed only after Nil's yes to the lines above.
