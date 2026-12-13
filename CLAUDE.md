# Notes for Claude working in this repo

- Paper trading only. Never change `ALPACA_PAPER_URL` or add a live-trading path.
- Never edit `src/trading_agent/guardrails.py` or `risk_gate.py`, or loosen their tests. The 1%
  daily stop, the 10% drawdown halt and the hard caps are Nil's rules and are not tunable.
- AI proposes, code decides (docs/ARCHITECTURE.md). In a nightly review, write only the three
  agent files in `review/inbox/<day>/` and run `trading-agent review check`. Never edit
  `config/params.json` or `config/params.sig` by hand; an unsigned edit is ignored and raises an
  alert.
- One change per group at a time; every change, experiment and lesson is recorded in
  `knowledge-base/`.
- No keys, tokens or email addresses in code, logs, commits or the knowledge base. Secrets are
  SSM SecureStrings (docs/SETUP.md).
- New strategies: follow `docs/ADDING_A_STRATEGY.md`; write the rules in the knowledge base first.
- Run `pytest -q` before committing.
