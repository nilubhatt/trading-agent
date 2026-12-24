# Option 2 on paper: the exact locked lines, before and after (DRAFT for Nil's own words; not applied)

Nil, Dec 24 2026: "Start with 2" = overnight hold $33,333 a fund, QQQ pair $200 a trade, 15% total stop, the hold's
night left out of the 1% day stop. Paper account only. guardrails.py and risk_gate.py are locked: nothing below is
merged until Nil says yes, in his own words, to these exact lines. Two branches, either can go first:
claude/option2-hold and claude/option2-pair; tested alone and merged together (458 tests pass).

## Hold part (branch claude/option2-hold), guardrails.py

Before:
```python
DAILY_LOSS_LIMIT_PCT = 0.01

# Stop trading entirely once the account falls 10% below its highest value.
MAX_DRAWDOWN_PCT = 0.10

# Flat by the close: every position is closed by this time (US/Eastern). No overnight risk.
FLATTEN_BY_ET = time(15, 55)
```
After:
```python
DAILY_LOSS_LIMIT_PCT = 0.01

# The overnight hold's night (its shares from the prior close to their sale at the open) does not count toward the
# 1% day stop (Nil, <date>: option 2). It still counts toward the total stop below.
DAY_STOP_COUNTS_OVERNIGHT_HOLD = False

# Stop trading entirely once the account falls 15% below its highest value (10% until Nil's option 2).
MAX_DRAWDOWN_PCT = 0.15

# Flat by the close: every position is closed by this time (US/Eastern), except the overnight hold below.
FLATTEN_BY_ET = time(15, 55)

# The one exception to flat by the close (Nil, <date>): the overnight hold may keep SPY, QQQ and IWM from its 15:55 buy
# to the next session's open, at most $33,333 a fund and $100,000 in all. Every other strategy is still flat by 15:55.
OVERNIGHT_STRATEGY = "overnight_hold"
OVERNIGHT_SYMBOLS = frozenset({"SPY", "QQQ", "IWM"})
OVERNIGHT_MAX_NOTIONAL_PER_SYMBOL = 33_333.0
OVERNIGHT_MAX_NOTIONAL_TOTAL = 100_000.0
```
Plus: the day stop's arithmetic subtracts the night (GuardState.night_usd, RiskGuard.set_night_result, day_pnl), the
new names join LOCKED_NAMES, and the pins in tests/test_guardrails.py change to match. The night = each fund from the
prior session's official close to its sale fill (or, if not yet sold, its price at the open, frozen then). A gain at
night is left out too, so a good night can no longer cushion the day's losses.

## Pair part (branch claude/option2-pair), guardrails.py and risk_gate.py

guardrails.py, after `HARD_MAX_RISK_PER_TRADE_USD = 150.0` (unchanged):
```python
# The one higher cap (Nil, <date>: option 2): a strategy whose own risk share a person has signed above 1
# (only the QQQ pair has one), $200 a trade plus 5% for fills. Every other trade keeps the $150 cap above.
HARD_MAX_RISK_SIGNED_SHARE_USD = 210.0
```
risk_gate.py, before:
```python
cap = min(settings["risk_per_trade_usd"] * RISK_ROUNDING_ALLOWANCE, guardrails.HARD_MAX_RISK_PER_TRADE_USD)
```
after:
```python
share = signed_share(engine, a.symbol, a.strategy)
hard = guardrails.HARD_MAX_RISK_SIGNED_SHARE_USD if share > 1.0 else guardrails.HARD_MAX_RISK_PER_TRADE_USD
cap = min(settings["risk_per_trade_usd"] * share * RISK_ROUNDING_ALLOWANCE, hard)
```
and pending pair entries count at their share in the worst-case day-stop check. Not locked but in the same branch:
the pair's share becomes a setting only a person can change (0.25-2.0, default 0.5 = $50 as today; the nightly review
can't touch it), sign-params gets --set and --dry-run, and the engine sizes the pair down to the cap, never above it.

## In the hold's code (not locked; shown so it is seen before it goes live)

Buys stop for a review when a whole night loses more than 3.5% of what was held ($3,500 at $33,333 a fund; never fired
2016-2024, worst 3.3%), or fills average more than 0.015% worse than the test over 10+ nights.

## 2016-2024 with these exact rules (report knowledge-base/research/patterns/option2-check-2026-12-24.md)

Both together, pair trimmed at the $100,000 per-trade cap: $1,196 a month, worst drop -$8,892 (59% of the 15% stop),
worst night -$3,294 (Feb 24 2020), 9/9 years up, 0 day-stop days, total stop never hit. Shown to Nil: ~$1,200 (untrimmed,
today's stops: $1,182). Keeping the settings' $50,000 per-trade cap instead: $1,116 a month. Hold alone: $714 a month,
worst drop -$9,514. Pair alone: $482 a month, worst drop -$7,262.

## Steps, in order

1. Nil's yes, in his own words, to the lines above (either part, or both).
2. Merge the approved branch(es), full test suite, deploy (SIP kept), copy the code to AWS.
3. Nil signs on his laptop (dry run first if he wants: add --dry-run):
```
rm -rf ~/ta/src && aws s3 sync s3://trading-agent-489642051562-state/repo/src ~/ta/src --exclude "*__pycache__*"
python3 -c "import boto3" 2>/dev/null || pip3 install --user boto3
cd ~/ta && PYTHONPATH=src python3 -m trading_agent sign-params --s3 --bucket trading-agent-489642051562-state --who nil --enable symbols.SPY.strategies.overnight_hold --enable symbols.QQQ.strategies.overnight_hold --enable symbols.IWM.strategies.overnight_hold --set symbols.QQQ.strategies.qqq_pair.params.risk_share=2.0 --set account.max_notional_per_trade=100000
```
Settings v7 -> v12 (dry run checked on a copy of v7). Only the hold: drop the two --set parts. The last --set raises
the $50,000 per-trade cap to $100,000 for every strategy (trades are still sized by their $ risk); without it the pair
is trimmed on 55% of its trades.
