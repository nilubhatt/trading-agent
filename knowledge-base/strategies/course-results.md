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

## Exits test (started 2026-12-14, Nil chose "Test new exits")

Each course setup runs on every exit set below for all years; the set with the best total then goes through the full ladder (walk-forward, 200 random-entry runs with the same exits, deflated Sharpe counting every set tried, overfitting check including the other sets). Results: ../test-results/strategies-exits-<date>.md.

- current: breakeven and trail from $100 profit (live rules).
- later_breakeven: breakeven and trail from $150.
- late_wide_trail: breakeven from $200, then a trail 3 ATRs behind the best price.
- target_1.5x: take profit at $150 (1.5x the risk budget), current breakeven and trail before that.
- target_2x: take profit at $200, breakeven from $100, no trail before the target.

The profit target (`exits.target_r`, default 0 = none) is new and human-only: Nil's design has no profit cap, so the nightly review can never propose it; only a signed settings change by Nil could turn it on. It closes at the next open after a 5-minute bar ends at or past the target.

### Exits test results (run 2026-12-14, commit 4bd9a43; results ../test-results/strategies-exits-2026-12-14.md)

- **No strategy passed.** Unit tests and behaviour fingerprints passed in every job; 180 of 180 sampled replays identical; no crashes.
- Exit rules moved totals by roughly 5 to 25%, never enough to turn a group profitable except one case. The entries, not the exits, are the main problem: the average win stays close to the average loss (sectors fib_pullback $71 win vs $67 loss at 40% wins; commodities $55 vs $50).
- Only profitable case: **fib_pullback on SPY/QQQ/IWM with late_wide_trail** (breakeven from $200, trail 3 ATRs): +$2,205 over 11 years (about $0.47 a trade, 4,703 trades), 6 of 11 years positive, lost in 2026, beat 84% of random entries (needs 95%), beat the placeholder 7 of 11 years, overfitting probability 0.18, deflated Sharpe 0.00 after 42 variants. Average win $91, average loss $74, 45% wins. Effectively break-even.
- The wider, later trail won most often, which fits Nil's "let winners run". The take-profit sets won only for the weakest setups and are not recommended (they also conflict with his no-cap rule).
- Sectors: every strategy lost in every year; commodities: only one strategy-year was positive. Sectors also show far more trades over the risk budget (137 to 347 per strategy vs 1 to 37 elsewhere), worth a separate look at sizing and spread on XLF.
- Suggested next test (not started): fib_pullback on the equity group with a trend filter (trade only in the direction of the daily trend), past data only.
