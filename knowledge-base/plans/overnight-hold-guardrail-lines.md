# Overnight hold and QQQ pair size: exact lines and steps for each choice (DRAFT for Nil's own words; not applied)

src/trading_agent/guardrails.py is locked: nothing below is merged until Nil says yes, in his own words, to the exact
lines for the size he picks. Order for every step: merge and deploy first, then Nil signs. Signing before the merge
can't buy (the hold needs the locked exception), but the merge would then switch it on with no second signature.

## Part 1: the overnight hold (lets the hold start Monday Dec 28 on its own)

Prepared on two branches, one per size; each adds the same four locked names, differing only in the two caps:
- claude/overnight-guardrail-9700: $9,700 a fund, $29,100 in all.
- claude/overnight-guardrail-33333: $33,333 a fund, $100,000 in all.

Before (guardrails.py today):

```python
# Flat by the close: every position is closed by this time (US/Eastern). No overnight risk.
FLATTEN_BY_ET = time(15, 55)
```

After (shown for $9,700; the $33,333 branch has 33_333.0 and 100_000.0):

```python
# Flat by the close: every position is closed by this time (US/Eastern), except the overnight hold below.
FLATTEN_BY_ET = time(15, 55)

# The one exception to flat by the close (Nil, <date he says yes>): the overnight hold may keep SPY, QQQ and IWM from
# its 15:55 buy to the next session's open, at most $9,700 a fund and $29,100 in all. Every other strategy, and
# anything above these caps, is still closed by FLATTEN_BY_ET.
OVERNIGHT_STRATEGY = "overnight_hold"
OVERNIGHT_SYMBOLS = frozenset({"SPY", "QQQ", "IWM"})
OVERNIGHT_MAX_NOTIONAL_PER_SYMBOL = 9_700.0
OVERNIGHT_MAX_NOTIONAL_TOTAL = 29_100.0
```

and the four names added to LOCKED_NAMES (and pinned in tests/test_guardrails.py). Unchanged: the 1% day stop, the
10% total stop, the per-trade caps, paper only.

Night review stop (in the hold's code, not the guardrails; shown here so it is seen before it goes live): buys stop for
a review when a whole night (all three funds) loses more than 3.5% of what was held: $1,019 at $9,700 a fund (the
approved plan said $1,000), $3,500 at $33,333. 2016-2024: never fired at either size (worst night 3.3% of what was held,
Feb 24 2020). Also: fills averaging more than 0.015% worse than the test over 10 or more nights.

Steps: (1) Nil's yes to the lines for one size; (2) merge that branch, deploy (SIP kept), copy the code to AWS;
(3) Nil signs on his laptop:

```
rm -rf ~/ta/src && aws s3 sync s3://trading-agent-489642051562-state/repo/src ~/ta/src --exclude "*__pycache__*"
python3 -c "import boto3" 2>/dev/null || pip3 install --user boto3
cd ~/ta && PYTHONPATH=src python3 -m trading_agent sign-params --s3 --bucket trading-agent-489642051562-state --who nil --enable symbols.SPY.strategies.overnight_hold --enable symbols.QQQ.strategies.overnight_hold --enable symbols.IWM.strategies.overnight_hold
```

Settings v7 -> v10; nothing else changes. First possible buy: Mon Dec 28, 3:55 PM ET.

## Part 2: the QQQ pair's risk (separate; the hold doesn't wait for it)

- Pair at $100: branch claude/pair-risk-setting (reviewed; not merged). The pair's share of the $100 risk budget
  becomes a setting only a named person can change (risk_share, 0.25-1.0, default 0.5 = $50 as today; the nightly review
  can't touch it), and sign-params gains --set and --dry-run. Steps: Nil's yes to merging it; merge, deploy, copy to
  AWS; then Nil signs (can be the same command as Part 1, with this added):
  `--set symbols.QQQ.strategies.qqq_pair.params.risk_share=1.0`
  At $100, 13% of the pair's trades are above the $50,000 per-trade cap in the settings and get trimmed: 2016-2024
  with the hold at $9,700 a fund, $449 a month trimmed vs $452 untrimmed (the $452 quoted was untrimmed).
- Pair at $200: not prepared. It needs, in Nil's own words, the locked per-trade risk cap raised from $150, the account's
  risk budget raised above its $150 range (with the other ETFs scaled back so only the pair grows), and it runs into the
  locked $100,000 per-trade notional cap on 13% of trades. 2016-2024 with the hold at $33,333 a fund: $1,177 a month
  trimmed at $100,000 vs $1,182 untrimmed (the ~$1,200 quoted was untrimmed); $1,104 if trimmed at $50,000.
- The larger choice also asked for a 15% total stop and the night left out of the day stop; those are further locked
  lines, not prepared, written only after Nil picks it.
