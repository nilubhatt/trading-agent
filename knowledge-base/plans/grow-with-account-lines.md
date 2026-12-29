# Growing sizes: the exact rule lines for Nil's approval (Dec 28 2026)

Nil, Dec 28: "We should let it grow", then "Build it" (code and tests only). Built on branch claude/grow-build.
Nothing is merged, deployed or signed. These lines change only after Nil approves them in his own words.

## The lines in guardrails.py

Replaced (Dec 24, option 2):

    OVERNIGHT_MAX_NOTIONAL_PER_SYMBOL = 33_333.0
    OVERNIGHT_MAX_NOTIONAL_TOTAL = 100_000.0
    HARD_MAX_RISK_SIGNED_SHARE_USD = 210.0

New:

    OVERNIGHT_MAX_SHARE_PER_SYMBOL = 1 / 3          # a third of the sizing value a fund, in whole dollars
    OVERNIGHT_MAX_SHARE_TOTAL = 1.0                 # all of it in all, no borrowing
    SIZING_BASE_EQUITY = 100_000.0                  # the sizing value unless growth is signed on
    SIZING_EQUITY_MAX_JUMP = 0.10                   # the account value may be trusted only 10% above our own record
    HARD_MAX_RISK_SIGNED_SHARE_PCT = 0.0021         # the QQQ pair: 0.2% of the sizing value plus 5% for fills
    HARD_MAX_NOTIONAL_SHARE_GROWING = 1.0           # a growing strategy may hold up to the whole sizing value

Unchanged: the 1% day stop, the 15% total stop, nights left out of the day stop, flat by 3:55 PM for everything
else, the $150 cap and $100,000 notional cap for every other strategy.

At a $100,000 sizing value these give exactly today's dollars: $33,333 a fund, $100,000 in all, $210 for the pair.

## How the sizing value is read

- Once a day, at the 9:30 AM ET start: the account at the prior close, as Alpaca reports it.
- Checked against our own end-of-day record. If the reading is more than 10% above the record, the record is used
  and an alert goes out. With no usable reading, the record is used (or $100,000 with no record), with an alert.
- With no record yet (the first day), a reading can lower sizes but not raise them above $100,000.
- The record itself can rise at most 10% above that day's sizing value, so a bad closing value can't be recorded
  and then trusted the next morning (found by the independent review, fixed).

## The signing step (corrected Dec 29 2026)

The first version of this command had `--params config/params.json`. That signs whatever file sits in CloudShell's
~/ta/config, which may be old: from a v5 copy it would sign v9 and drop option 2. Never use it. Without `--params`,
signing starts from the settings signed in AWS now (v12). In CloudShell:

    rm -rf ~/ta/src && aws s3 sync s3://trading-agent-489642051562-state/repo/src ~/ta/src --exclude "*__pycache__*"
    python3 -c "import boto3" 2>/dev/null || pip3 install --user boto3
    cd ~/ta && PYTHONPATH=src python3 -m trading_agent sign-params --s3 --bucket trading-agent-489642051562-state --who nil --set symbols.QQQ.strategies.qqq_pair.params.grow_with_account=1 --set symbols.SPY.strategies.overnight_hold.params.grow_with_account=1 --set symbols.QQQ.strategies.overnight_hold.params.grow_with_account=1 --set symbols.IWM.strategies.overnight_hold.params.grow_with_account=1 --dry-run

The dry run must print exactly the four grow_with_account lines (None -> 1), then `version: 12 -> 16` and
`dry run: nothing signed (would be v16)`. If it shows any other line or another version, stop. Then run the same last
line without `--dry-run`; it prints `signed settings v16 as nil`. Until signed, nothing grows.
