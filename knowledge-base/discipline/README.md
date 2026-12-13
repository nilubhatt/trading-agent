# Discipline auditor

Built December 13, 2026 because Nil asked for it after the trading-psychology video
(see `knowledge-base/research/2026-12-13-nav-trading-psychology-video.md`). Code:
`src/trading_agent/review/discipline.py`. Plain code, no AI.

## What it is allowed to do

- **Report** on each session: the journal gets a "Discipline" section, the review agents see it
  in their packet, and the evening email has a "Discipline" section.
- **Hold back** a change the review agents proposed, before it is tested. A held change is not
  applied that night and is written to the change log as "held" with the reason.
- It can **never** accept a change, edit the settings, or touch the risk gate and guardrails
  ($100 risk per trade, 1% daily stop, 10% drawdown halt). The validator stays in charge and
  calls the auditor as one more check.

## The seven checks

| # | Check | What it looks at | Effect |
|---|---|---|---|
| 1 | Revenge sizing | Risk per trade 25% above its usual level, or trades per day 50% above usual (and at least 2 more), when one of the last 3 sessions lost money. Needs 3 sessions of history. | Flag |
| 2 | Overtrading after a strong morning | Morning = entries before noon ET. Strong = morning net of $200 or more. Counts afternoon trades against the usual afternoon count on normal days, and keeps a running total of how afternoon trades after strong mornings have done. | Flag |
| 3 | Spike entries | Entries taken right after a 1-minute bar at least 3 times the median range of the 30 bars before it. Tracked separately so we can see whether they help or hurt. | Flag |
| 4 | Cutting winners | For each winning trade, how far price kept going our way after the exit, up to the close, in dollars. This is the most the trade could have made, not a sure thing. | Flag |
| 5 | Recency bias | A change needs at least 20 live paper trades in its group (or account) over the review window, at least 5 sessions since the last accepted change in that scope, and evidence beyond today's trades. | Hold |
| 6 | Rule drift | A change that would make 3 changes in a row pushing one setting the same way, or move it more than half its allowed range within 20 sessions. | Hold |
| 7 | Manual overrides | Every manual action is logged: pause, resume, signing settings, clearing the drawdown halt, and anything done by hand at Alpaca (logged with `trading-agent override`). On a day with an override, the day is replayed from its saved bars without the override and the email compares the two. | Flag and compare |

## What this means in practice

- In the first weeks of paper trading, check 5 holds every proposed change: there aren't 20 live
  trades in a group yet. That is deliberate. Settings change only once real paper results back
  the change.
- Size is already fixed by the risk gate, so check 1 should rarely fire. It is there to catch a
  change in settings or a manual change that raises size after losses.

## Manual controls (human only)

```
trading-agent pause  --s3 --who nil --reason "CPI at 8:30"   # no new trades; stops and exits still run
trading-agent resume --s3 --who nil
trading-agent override manual-close --s3 --who nil --symbol XLE --note "closed by hand in Alpaca"
trading-agent discipline --s3 --day 2026-12-14                 # rerun the audit for a day
```

Pause also refuses new TradingView entries; TradingView exits still go through.

## Files

- `data/overrides/<day>.jsonl`: one line per manual action
- `control/pause.json`: the pause switch the runner reads every minute
- `review/discipline/<day>.json`: the day's audit

## Thresholds

All thresholds are constants at the top of `discipline.py`. Like the guardrails, only a code
change that Nil deploys can change them. The nightly review can't.
