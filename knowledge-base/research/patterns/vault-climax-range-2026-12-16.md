> **Invalid (Dec 16 review):** these results come from an engine bug that booked fills past their own stop as sure wins. With the bug fixed the rule loses on every ETF. See knowledge-base/research/reviews/climax-range-review-2026-12-16.md.

# One-time vault run (2026-12-16)

Sessions from 2025-01-01 on, never used in design. Each lead ran once, exactly as written. Pass (fixed beforehand): made money after costs and beat 95% of 200 random-entry runs.

| Lead | Sessions | Trades | Net bps a trade | Win rate | Net bps total | Beat random | Design net bps a trade | Passed |
|---|---|---|---|---|---|---|---|---|
| Q60f_5|SPY | 490 | 107 | 10.38 | 66% | 1110.6 | 100% | 6.54 | yes |
| Q60f_5|QQQ | 490 | 168 | 13.04 | 66% | 2191.5 | 100% | 8.82 | yes |
| Q60f_5|IWM | 488 | 178 | 16.53 | 71% | 2942.5 | 100% | 10.5 | yes |
| Q60f_5|GLD | 488 | 185 | 8.48 | 62% | 1569.6 | 100% | 4.56 | yes |
| Q60f_5|UNG | 487 | 90 | 1.16 | 50% | 104.6 | 100% | 19.52 | yes |

- Q60f_5|SPY: by year (bps) 2025 495.5, 2026 615.1; sessions 2025-01-02 to 2026-12-15.
- Q60f_5|QQQ: by year (bps) 2025 710.6, 2026 1481.0; sessions 2025-01-02 to 2026-12-15.
- Q60f_5|IWM: by year (bps) 2025 1075.2, 2026 1867.2; sessions 2025-01-02 to 2026-12-15.
- Q60f_5|GLD: by year (bps) 2025 465.6, 2026 1104.0; sessions 2025-01-02 to 2026-12-15.
- Q60f_5|UNG: by year (bps) 2025 128.8, 2026 -24.2; sessions 2025-01-02 to 2026-12-15.

A lead that passed goes next to the 3 independent reviewers, then shadow and at least 50 paper trades (Nil, Dec 14). A lead that failed is not retried on the vault.
