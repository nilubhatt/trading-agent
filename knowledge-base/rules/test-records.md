# Records of every test (Nil, Dec 23 2026: "we should be recording all tries so later we can do a deep analysis to
# find out a mix that can work.. along with all the chart knowledge from brooks")

## What is kept today (audit, Dec 23 2026)

| Kept | Coverage |
|---|---|
| The rule | Code for every test is in the repo (src/trading_agent/research/). Tests from Dec 17 on also have a page written before the run (knowledge-base/strategies/<name>/README.md). The Dec 14-16 scans have no pages; their rules exist only as code and short names (e.g. C01a). |
| Settings and data | Partly: the commit that ran each test is in git history, but the trial line doesn't name it. |
| Summary result | All 3,572 tests (3,552 old count + 20 fresh) have one line in knowledge-base/research/patterns/trials.jsonl or trials-new.jsonl. 3,479 of them (the Dec 14-16 scans) keep only trade count, average gross basis points, t and p; the other 93 keep dollars and pass/fail. |
| Round report | 66 report pages and 55 result files in knowledge-base/research/patterns/. |
| Day-by-day results | Only 3 rounds kept a daily series. Missing for almost every test. |
| Trade-by-trade results | Not kept for any test (computed in the run, then dropped). |
| Market context | Not kept. |

## The common format from now on

Every test run writes, beside its report, one folder: knowledge-base/research/records/<prefix>-<date>/ with
- `index.jsonl`: one line per tested version: key, stage, rule page, code commit, settings used, design years, whether
  it counts in the old or fresh trial count, the summary numbers and pass/fail, and the file names below.
- `daily.csv.gz`: one row per day and version: date, key, profit and loss in dollars after costs.
- `trades.csv.gz`: one row per trade: key, fund, side, entry and exit time and price, shares, costs, net, exit reason,
  and the context tags at entry (knowledge-base/rules/brooks-context-tags.md).
Failures are kept the same way as passes. The 2025-2026 locked years never appear in these files except through a
logged vault run. Code: src/trading_agent/research/records.py (the cand handler writes them when a test module
provides `records(result)`).

## How to read it

Join daily.csv.gz files on the date to see how any two tests earned on the same days; join trades.csv.gz on the
context tags to see where a rule earns. The index says which count a version belongs to, so a later analysis can
count every try it looks at.
