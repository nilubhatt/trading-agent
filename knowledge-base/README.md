# Knowledge base

Everything the agent learns lives here, in plain Markdown, so any agent (or person) can
pick it up at any time. The nightly review reads it before every decision.

| Folder / file | What goes in it | Who writes it |
|---|---|---|
| `strategies/<name>/README.md` | The strategy's rules in plain words, its source, settings it uses | Person or Claude, when a strategy is added or changed in code |
| `strategies/<name>/results.md` | Running results history | The review loop |
| `changelog.md` | Every proposed change: what, why, the test result, kept or not | The review loop |
| `experiments/` | Full record of each nightly test | The review loop |
| `lessons.md` | Short plain-language lessons worth keeping | The reviewer |
| `journal/<day>.md` | Each session's trades, signals not taken, guardrail events | The AWS end-of-day job |
| `rules/` | Nil's standing trading rules, in his words, and how the code applies them | Claude, when Nil sets a rule |
| `calendar/economic-events.json` | FOMC, CPI and jobs-report days the morning bias flags | Claude, from the official schedules |
| `premarket/<day>.md` | The morning market-bias note and how it scored against the open | The AWS pre-market job |
| `research/` | Market research, articles, community notes | Claude, from sources Nil points to |
| `charts/` | Chart-reading notes from material Nil provides | Claude |
| `courses/` | Course notes (ArcisFX Swing Trading Blueprint, Brooks Trading Course) | Claude, as each course is read |
| `courses/brooks-trading-course/sources-reconciliation.md` | Where the Brooks course disagrees with itself, our rules, other sources and our data, and what we follow or test | Claude, after the Brooks lessons were read |
| `books/` | Book notes: key ideas, setups, rules, which strategies use them | Claude, as each book is read |

Rules for writing here
- Plain language. Say what was seen, what it means, and what to do differently.
- Every claim about performance cites the dated journal, experiment or backtest it comes from.
- Course and book notes are summaries in our own words, organised by setup and rule. This
  repository is private because those notes come from paid material.
- Nothing here can change the guardrails. Those live in code (`src/trading_agent/guardrails.py`).
- `trade-management/`: how trades are exited (stops, breakeven, trailing).
