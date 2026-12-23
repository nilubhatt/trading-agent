# Rule: how tests are counted for new ideas (Nil, Dec 23 2026)

Nil, Dec 23 2026, to the question whether to start the test count fresh for new ideas so a modest edge can pass,
with each idea written down before testing, still having to pass the locked years and paper, and nothing that failed
getting a second try: "Yes, start fresh".

Why: with 3,552 tests counted, the deflated Sharpe check needed a yearly Sharpe of about 1.75 over 9 years (2.15
over 6), far above what a real but modest edge shows (diagnosis, knowledge-base/research/patterns/diagnosis-2026-12-23.md).

## The rule

1. New ideas are counted from Dec 23 2026 in their own file, knowledge-base/research/patterns/trials-new.jsonl
   (code: src/trading_agent/research/trial_count.py). Every version of a new idea counts, and so does every
   combination that is judged.
2. The old count (knowledge-base/research/patterns/trials.jsonl, 3,552 on Dec 23 2026) stays on record. Every new
   result quotes it beside the fresh count, and says what the deflated Sharpe would be under the old count.
3. Nothing that already failed is re-scored under the fresh count. A small change to a failed rule (other numbers,
   another fund, another exit) is not a new idea and stays under the old count.
4. Each new idea is written down, with its reason for making money, before its first test; the list is committed
   before the first run.
5. All other checks are unchanged: net profit, years up, beating random entries, PBO, the random-walk gate, the trade
   count; then the locked years once (only on Nil's yes), three reviewers, and 50 paper trades.
6. Keep the list short: every test raises the bar again.
