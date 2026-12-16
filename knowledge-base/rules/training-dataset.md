# Training-ready knowledge (built Dec 16; was a proposal, Dec 16)

Nil, Dec 16: "later we are going to use a local model to train on this so that we can be live the
whole time without depending on any other model. Create our own repository of knowledge the way
that we can train models."

Next to the readable pages, the knowledge base keeps a machine-readable dataset under
`knowledge-base/dataset/` in this private repo. Plain JSON Lines, one record per line, versioned by git.

| File | One record per | Written by |
|---|---|---|
| `rules.jsonl` | setup, rule, principle, risk or fact from a source | knowledge analyst |
| `rulings.jsonl` | ruling where sources disagree, and each ranked setup | senior trading expert |
| `trades.jsonl` | paper trade: inputs at decision time, action, outcome, review verdict, Alpaca match | reconciler + nightly review |
| `tests.jsonl` | past-data or paper test of a rule, with the numbers | validator / research |
| `qa.jsonl` | question and answer built from the records above, citing their ids | built in plain code from the others |
| `manifest.json` | dataset version, schema version, counts, date | builder |

Every record carries: `id` (stable hash of source + quote, so re-reads don't duplicate),
`kind`, `text` (plain words), structured fields (instruments, timeframe, entry, stop, exit, avoid),
`source` (file path), `citation` (exact quote, 300 characters at most, checked in code),
`source_date`, `added_at`, `confidence` (how many independent sources agree, and whether a test
backs it), `status` (untested / passed / failed / live) with `test_ids`, and `supersedes` when a
newer record replaces an older one.

Paid course text stays only as short quotes inside this private repo; the full lessons are never
copied into the dataset.

## Status (Dec 16)
Built on Nil's "Let's get it done and then test". Code: src/trading_agent/knowledge/dataset.py, tests in
tests/test_dataset.py. Rebuilt by plain code after each evening expert run (no model writes a record).
`python -m trading_agent sme dataset` rebuilds it by hand. Files only change when their content does,
and manifest.json's dataset_version goes up by one each time.
