# Course strategies: what the 10-year test showed

Full tables: ../test-results/strategies-2026-12-14.md (written by the strategy lab, 2026-12-14). Rules for each setup are in the folders beside this page.

## Findings, 2026-12-14

- No edge in any of the 18 strategy-group pairs. Every one lost money over the 11 years, and none passed the deflated Sharpe check (all 0.00).
- Closest: **fib_pullback** lost least in every group, beat the placeholder in 7, 11 and 10 of 11 years, and beat 84%, 100% and 90% of random-entry runs. **bollinger_third_pierce** trades rarely and lost little. **ma_cross_trend** on commodities beat 99% of random runs. All still lost money.
- Common pattern: the average winning trade was $50-91 and the average loser $33-87, with win rates of 28-49%. Winners rarely reach the $100 aim before the breakeven stop, trailing stop or the 15:55 close takes them out, and spread and fees cost a few dollars a trade. The shared exit rules may be the drag, not only the entries.
- Random entries with the same exits also lose money in every group (median about -$1,000 to -$9,800 over the last two years), which points the same way.
- Sectors had the most trades whose loss went above the $100 budget (137-349 per strategy), from fills worse than the sizing price: the pending sizing buffer decision.
- Machinery checks held: 180 of 180 replayed sessions identical; no overnight holds and no trades after a stop.

## Next ideas to test (not started)

- The same entries with different exits (for example a fixed profit target at 1.5-2 times the risk, or a later breakeven), starting with fib_pullback.
- Fewer, larger-timeframe setups (15-minute or hourly bars), closer to how the course trades.
