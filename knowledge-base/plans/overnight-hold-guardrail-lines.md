# Overnight hold: the exact guardrail lines, before and after (DRAFT for Nil's own words; not applied)

src/trading_agent/guardrails.py is a locked file: no session edits it without Nil's yes in his own words to these exact
lines. Nothing here is applied. After the three reviews, the 1% day stop needs NO change (it already starts from the
prior close's value), so the only guardrail change is the one exception to flat by the close.

## Before (lines 24-25 and 38-42 today)

```python
# Flat by the close: every position is closed by this time (US/Eastern). No overnight risk.
FLATTEN_BY_ET = time(15, 55)
```

```python
LOCKED_NAMES = frozenset(
    {"DAILY_LOSS_LIMIT_PCT", "MAX_DRAWDOWN_PCT", "FLATTEN_BY_ET", "ALPACA_PAPER_URL",
     "HARD_MAX_RISK_PER_TRADE_USD", "HARD_MAX_NOTIONAL_PER_TRADE", "HARD_MAX_OPEN_POSITIONS",
     "HARD_MAX_TRADES_PER_DAY"}
)
```

## After

```python
# Flat by the close: every position is closed by this time (US/Eastern), except the overnight hold below.
FLATTEN_BY_ET = time(15, 55)

# The one exception to flat by the close (Nil, <date he signs>): the overnight hold may keep SPY, QQQ and IWM from
# its 15:55 buy to the next session's open, at most $5,000 a fund and $15,000 in all. Every other strategy, and
# anything above these caps, is still closed by FLATTEN_BY_ET.
OVERNIGHT_STRATEGY = "overnight_hold"
OVERNIGHT_SYMBOLS = frozenset({"SPY", "QQQ", "IWM"})
OVERNIGHT_MAX_NOTIONAL_PER_SYMBOL = 5_000.0
OVERNIGHT_MAX_NOTIONAL_TOTAL = 15_000.0
```

```python
LOCKED_NAMES = frozenset(
    {"DAILY_LOSS_LIMIT_PCT", "MAX_DRAWDOWN_PCT", "FLATTEN_BY_ET", "ALPACA_PAPER_URL",
     "HARD_MAX_RISK_PER_TRADE_USD", "HARD_MAX_NOTIONAL_PER_TRADE", "HARD_MAX_OPEN_POSITIONS",
     "HARD_MAX_TRADES_PER_DAY", "OVERNIGHT_STRATEGY", "OVERNIGHT_SYMBOLS",
     "OVERNIGHT_MAX_NOTIONAL_PER_SYMBOL", "OVERNIGHT_MAX_NOTIONAL_TOTAL"}
)
```

Unchanged: DAILY_LOSS_LIMIT_PCT (1%), MAX_DRAWDOWN_PCT (10%), ALPACA_PAPER_URL, the per-trade caps.

## What the other code would then do (not guardrails; reviewed and tested before any deploy)

- A dedicated step at 15:55, after every exit, buys the overnight hold's funds; it is checked against the caps above on
  every order and skips (and counts) a fund another strategy still holds.
- A step before the open (from 9:00 AM ET) places the opening sell and treats the overnight shares as the engine's own,
  so a halt or the 1% day stop sells them too.
- end_of_day's safety close and its "positions still open" alert leave these positions alone; everything else stays
  flat by the close.
