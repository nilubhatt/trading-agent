# Decision loop: rule tables, decision log, replay, long-history tests, shadow lane

Nil, Dec 13 2026: "we need to look at paid if required but a good solution to build this decision
model so that it is deterministic for agents over time and fast to lookup in a fast moving market."
Then: "No build it now", "End to end.. TDD.. test extensively on past data". The design and the
research behind it are in `knowledge-base/research/2026-12-14-decision-and-feedback-loop-design.md`.
Nothing paid is used.

## 1. Rule table (`config/rulebook.json`, signed)
- One short list of rows per group (equity index, sectors, commodities). Each row has conditions on
  named features (morning bias, regime, today's movement, trend, time of day), and what it allows:
  which strategies, a size multiplier of at most 1, or a block.
- The first matching **paper** row decides. **Shadow** rows are only evaluated and logged. No
  matching row means no new entries. Rows can only restrict what the signed settings allow; the
  risk gate and the 1% / 10% stops sit after them and never change.
- Signed with the same key as the settings. A missing file means the default (one row per group
  allowing everything enabled, exactly what traded before). A bad or unsigned file falls back to
  the default and raises an alert.
- Lookup is a few dictionary checks per bar, in memory, no network and no AI.

## 2. Decision log and replay check
- Every bar, for every ETF, the live engine records the inputs it used (feature snapshot and its
  hash), the rule row that applied, the versions of settings and rule table, the signal and the
  action. Written each evening to `decisions/<day>.jsonl` (S3) and summarized in
  `data/decision-log/<day>.json`.
- The engine's state at the open and every call it received during the day are saved. After the
  close the whole day is replayed from them and must produce identical decisions. If not, the
  evening report says so and **every change is held that night**.

## 3. Testing a change (nightly validator, plain code)
A proposed change must pass, in order: shape, rules, evidence, critic, discipline auditor, the
60-day test, and then the **long-history test** on Alpaca 5-minute data since 2016:
- walk-forward by year: better in at least 70% of years, and in the most recent one;
- random entries: beats at least 95% of 200 runs with the same stops, sizing and risk gate on the
  last two years;
- deflated Sharpe at least 0.95, counting every variant ever tried (`knowledge-base/experiments/trials.jsonl`);
- probability of overfitting under 0.20.
If the long history isn't fully loaded, the change is **held**, never accepted on 60 days alone.

## 4. Shadow lane
- New rows start in shadow and run about two weeks without orders. They become eligible after 10+
  sessions and 20+ trades, no worse than the current rows and inside the band their testing promised.
  **Going live needs Nil's signature.** It is never automatic.
- A live row that carries its tested expectation is watched with a one-sided CUSUM on its live
  trades. If results run well below what testing promised, the validator pulls it back to shadow
  and re-signs the rule table (pulling back only restricts trading).

## 5. Past-data test (HistoryFunction, overnight)
Loads the history into S3, replays the whole $100k account over every year, checks invariants on
every trade (risk within budget, flat by the close, no entries after a stop), replays sample past
sessions, compares each group with random entries, and writes a performance summary to
`knowledge-base/test-results/`. While the strategy is the placeholder, these figures test the
machinery, not a trading edge.

## 6. First past-data results (Dec 14, 2026)

Full write-up: `knowledge-base/test-results/history-2026-12-14.md`. The strategy is still the opening-range placeholder, so this tests the machinery, not an edge.

- Machinery works: 20 of 20 sample sessions from 2016 to 2026 replayed identically (367 decisions); no trade held overnight; no entry after a daily stop or the drawdown halt.
- Risk at the fill: about 4% of trades risked $106 to $117 instead of $100, because the next bar opened further from the stop than the price the size was set at. Open item: size with a buffer or recheck at the fill.
- Placeholder result: each year as a fresh $100,000 account lost about $8,000 to $10,000 and hit the 10% drawdown halt, every year. Sectors (XLK, XLF, XLE) lost most; equity index made money in 2021 and 2026. The 1% daily stop never fired: three $100-risk trades a day can't lose $1,000.
- Random entries, last two years: the placeholder beat 82% to 92% of random runs per group, below the 95% bar. No edge, as expected.
