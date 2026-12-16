# Independent review of the climax-range fade (Q60f_5), Dec 16 2026: FAILED, the edge was a test bug

Three reviewers worked separately (rebuild from the written rule alone, stress test, look-ahead hunt),
on 2016-2024 only. Their scripts are in reviews/; their outputs are in this folder.

## Verdict
The rule has no edge. Its whole result came from a bug in the research engine, and the "pass" on the
locked 2025-2026 years came from the same bug. The lead is dead.

## The bug
- A buy signal bar only needs its low near the pair low, so the whole bar can sit below the pair.
  Then the buy-stop entry is BELOW its own protective stop (pair low - 1c). The engine saw "low <= stop"
  in the entry bar and booked an exit at stop - 1c, above the entry: a sure win at a price the bar
  often never traded. Same for sells. A real broker would not accept such a bracket at all.
- Code: research/brooks.py manage (stop check in the fill bar), brooks_more.py full (only skipped
  entry == stop) and manage_m1 (the 1-minute recheck had the same rule, so it could not catch it).
- Size (design years): trades past their stop were about half of all trades and carried 110-141%
  of the total. With them skipped, every ETF loses: SPY -1.5, QQQ -1.5, IWM -3.3, GLD -3.8,
  UNG -5.8 net bps a trade; with realistic stop slippage, worse (-3.8 to -14.7).
- On a pure random walk the old engine showed +14 to +47 bps a trade for this rule.

## Other findings
- Rebuild from words matched our engine on 2,833 of 2,849 trades (differences: days with missing
  bars), so the written rule and the code agreed; the flaw was in the rule's fill handling itself.
- UNG: split-adjusted prices made the fixed cent costs about a quarter of real in early years.
- Stop slippage in universe.py (1-5 bps) was never charged in these research tests.
- Process: the PBO check was widened (|wide, Dec 16) after the narrow one failed. With an engine
  bug that favours one form, a wide family passes by construction. Lesson below.
- Other ETFs (XLK, XLF, XLE) with the base rule: no edge even with the bug.

## Fixed (commit after this page)
- brooks.py full_form, brooks_more.py full and manage_m1 now skip any fill at or past its own stop.
- New test: every full-form entry and exit price must lie within the traded bar's range.
- Rules that failed before can only do worse after the fix, so earlier failures stand.

## Lessons for the lab
1. Run every new engine and rule on a pure random walk first; any edge there is a bug.
2. Check that every fill and exit price is one the bar actually traded.
3. Don't change a pass rule after a lead fails it. If a check seems wrong, decide that before
   seeing which leads it would let through.
4. Charge stop slippage and use real (unadjusted) cents for costs.
5. Independent reviewers before the locked-years run, not after: the vault cannot catch a bug that
   the same engine carries into the locked years.
