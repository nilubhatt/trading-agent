# Vault plan: climax-range fade (written before the run, 2026-12-16)

Nil's yes: "Run it" (Dec 16), after the lead passed every design-year check with the overfitting
check comparing all 24 tried versions ("Compare all versions", Dec 16).

## Leads, exactly as they passed on 2016-2024

Rule Q60f_5 (Al Brooks climax pair range: stop entry back toward the middle, stop past the end,
target the middle; 5-minute bars), every session (no big-news filter), on:

- Q60f_5|SPY
- Q60f_5|QQQ
- Q60f_5|IWM
- Q60f_5|GLD
- Q60f_5|UNG

Design results: leads-climax-range-wide-2026-12-16.md.

## Pass rules, fixed now

On vault sessions only (2025-01-01 to the latest stored day), with the same costs as design:

1. made money after costs (net bps total above 0), and
2. beat at least 95% of 200 random-entry runs (same number of trades, same holds, same spread).

Reported alongside, not part of pass or fail: net bps a trade against design, win rate, trades,
and each year.

## What happens next

- Pass: the 3 independent reviewers (rebuild from written rules; harsher costs and stress; flaw
  hunt), then shadow and at least 50 paper trades compared with the design ranges.
- Fail: the lead stops. It is never run on the vault again, and nothing is tuned on vault results.
- Each lead is logged in vault-runs.jsonl before any result is computed.
