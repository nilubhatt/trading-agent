# Lessons

Short lessons in plain language, newest at the bottom. Each line is dated.
- 2026-12-14: 2026-12-14: Two trades in one session from a placeholder strategy are noise; outperforming SPY buy-and-hold on a down day came from being mostly flat, not from edge.
- 2026-12-14: 2026-12-14: On UNG, round-trip spread was about a third of a small losing trade; on low-priced volatile ETFs, costs dominate quick exits.
- 2026-12-14: 2026-12-14: Check the journal against the Facts before judging a group. Positions in GLD, XLE and XLF appeared in the journal (with failed stop updates and a late flatten) but not in the trade facts.
- 2026-12-15: 2026-12-15: Simultaneous opening-range signals on SPY, QQQ and IWM are one correlated bet, not three; on Dec 15 the three index shorts at 14:50 gave two stop-outs within a minute.
- 2026-12-15: 2026-12-15: When the entry fill drifts toward the stop, the real stop gets much tighter than intended (IWM initial risk 40.76 vs budget 91.21) and noise takes it out; compare initial_risk_usd with risk_usd when reviewing losers.
- 2026-12-15: 2026-12-15: A breakeven stop can still net almost nothing after spread and stop-fill slippage: XLK reached 141.83 open profit and closed at +1.71 with 3.78 spread paid.
- 2026-12-16 (execution, R27, R37, R1): 2026-12-16: A leftover short can outlive more than one session. GLD -105 from Dec 14 could not be closed at the Dec 15 open because open orders still held the shares. It was only closed at the Dec 16 session start, at 333.942381. A safety close is not done until the broker confirms the position is flat.
- 2026-12-16 (execution, R1): 2026-12-16: The GLD leftover's P&L before costs ($335.35) is an execution outcome from an unmanaged position. It is not evidence for or against any strategy and stays out of strategy statistics.
- 2026-12-16 (execution, R30, R31, R32, R33, R34, R35, R36): 2026-12-16: When Alpaca answers a stop change with 422 'order is not open', sending the same change to the same order id again cannot work. On Dec 15 the XLF stop move hit order d9ec77ac seven times between 16:50 and 17:50 UTC. Why that order was no longer open is not stated in the report.
- 2026-12-16 (execution, R2): 2026-12-16: When positions carry over from an earlier session, the reconciler skips the equity comparison. Tonight's $519.79 equity change was therefore not checked against recorded P&L. A matching share and P&L table does not by itself prove the account matches.
- 2026-12-16: 2026-12-16: The 14:50 index cluster repeated: SPY, QQQ and IWM shorted together and SPY+QQQ stopped in the same minute (15:06), as on Dec 15. Count simultaneous index signals as one bet when reading the win rate.
- 2026-12-16: 2026-12-16: All four winners today exited far below their best open profit after the breakeven/trail engaged: IWM 135.52 to 17.7, GLD 163.71 to 72.54, XLK 121.24 to 36.82, XLF 144.16 to 84.10. Track this give-back pattern across sessions before drawing any conclusion.
- 2026-12-16: 2026-12-16: An XLE entry 20 minutes before the 10:30 ET EIA release was exited at the release minute. Note scheduled-event timing when reviewing energy trades.
