# How the later mix analysis will guard against luck (written Dec 23 2026, before any analysis)

With thousands of tries on record, some mix will always look good on past data. The analysis waits until the record
is complete, and then:

1. **Choose on part of the history only.** Mixes are built and weighted on 2016-2021 only.
2. **Prove on years it hasn't seen.** The chosen few (at most 5, fixed in writing before the check) are checked once on
   2022-2024. Anything that loses or falls apart there is dropped, with no re-weighting.
3. **Count every look.** Every mix tried in step 1 counts as a trial; the luck check (deflated Sharpe) uses that count,
   and the probability-of-overfitting check compares the chosen mix's rank in the choosing years with its rank in the
   proving years.
4. **Hindsight is banned.** Only A-tags (known at the time) may decide when a piece trades; H-tags only explain.
5. **The 2025-2026 locked years stay untouched** for this analysis; any piece already used on them (the QQQ pair, the
   overnight hold) is marked, and its 2025-2026 result is not used to choose.
6. **Then paper**, at small size, before any real money, as with every strategy (Nil's Dec 13 rule).
7. **Same costs and limits** as the live system: spread, fees, stop slippage, the 1% and 10% stops, the risk caps.
