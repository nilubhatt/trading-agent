# Notes for Claude working in this repo

- Paper trading only. Never change `ALPACA_PAPER_URL` or add a live-trading path.
- Never edit `src/trading_agent/guardrails.py` or loosen its tests. The 1% daily stop and the
  10% drawdown halt are Nil's rules and are not tunable.
- The nightly review changes settings only by writing `review/inbox/<day>/proposal.json` and
  running `trading-agent review run`. Don't edit `config/params.json` by hand in a review.
- One change at a time; record every change, experiment and lesson in `knowledge-base/`.
- No keys, tokens or email addresses in code, logs, commits or the knowledge base.
- New strategies: follow `docs/ADDING_A_STRATEGY.md`; write the rules in the knowledge base first.
- Run `pytest -q` before committing.
