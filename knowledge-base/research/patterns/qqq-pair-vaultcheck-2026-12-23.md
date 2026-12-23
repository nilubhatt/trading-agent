# QQQ pair vault code: dry run on 2024 (already seen; not the vault) (2026-12-23)

Sessions 2024-01-02 to 2024-12-31 (252). Plan fixed before the run: knowledge-base/research/patterns/vault-plan-qqq-pair.md. $50 risk a trade (0.05% of $100,000), spread, fees, stop slippage. Nothing live changes.

## Verdict: UNCLEAR

Judged version (as first tested): net $1,225, beat random entries in 90% of 200 draws.

| | $ a year | Net | Trades | Win rate | Green days | Worst drop | Sharpe (a year) |
|---|---|---|---|---|---|---|---|
| Pair, as tested (judged) | $1,225 | $1,225 | 228 | 40% | 43% | -$1,413 | 0.86 |
| Noise-band part alone | $361 | $361 | 169 | 38% | 44% | -$726 | 0.33 |
| Brooks part alone | $1,179 | $1,179 | 124 | 50% | 50% | -$682 | 1.12 |
| Pair, live version (not judged) | $362 | $362 | 215 | 39% | 43% | -$981 | 0.38 |

Design years for comparison: Sharpe 1.27, worst drop -$2,237 (2016-2024), $1,972 a year (2019-2024).

| Year | Pair, as tested | Noise-band part | Brooks part | Live version | SPY bought and held ($100,000) |
|---|---|---|---|---|---|
| 2024 | $1,225 | $361 | $1,179 | $362 | $25,617 |

SPY bought and held, same dates: $25,617, worst drop -$10,076.
Overlap: {'days_both': 66, 'skipped_open': {'NB': 41, 'BH': 16}, 'same_bar_agree': 16, 'same_bar_clash': 0}

The design test's own path, 2024 alone: 1,187.16 net.
