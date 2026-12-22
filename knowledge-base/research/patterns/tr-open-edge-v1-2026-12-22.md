# Trading-range open: edge reversal inside the opening range, target the middle: history test (2026-12-22)

SPY, QQQ, IWM, design years 2016-2024 (2025-2026 locked, not read). Live engine with settings v5, risk 0.05% of the account ($50 on $100,000), fixed stop, target the opening-range middle (traded through by 1 cent at a bar close) or out after the close of bar 36 (12:30), one fresh $100,000 account a year, spread, fees and stop slippage counted. Rule and pass rules written first: knowledge-base/strategies/tr_open_edge/README.md. Rank 2 on knowledge-base/sme/ranked.md (Dec 21 2026).

## Verdict

FAILED: the rule version did not pass every check. The rule stays off; no re-tuning.

PBO across the 2 versions: 1.00 (needs under 0.2). Only the rule version can pass; close (same entries held to 15:55) is the control. Trials counted for deflated Sharpe: 3497.

desk_bar (rule net > 0 and beat random >= 95%; the combined desk's joining test, not a pass rule): no.

Target-hit rate (rule version): 0% on real data vs - on the random walk (must be higher): FAIL.

| Version | Net | Trades | Win rate | Avg trade | Years up | Beat random | Deflated Sharpe | Random-walk gate | Target hit | 300+ trades | desk_bar | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rule | -$629 | 17 | 12% | -$37 | 0/9 | 0% | 0.00 | ok | 0% | FAIL | no | no |
| close (control) | -$586 | 17 | 6% | -$34 | 0/9 | 6% | 0.00 | ok | 0% | FAIL | no | no |

## Checks (rule version)

- net: FAIL
- years: FAIL
- beat_random: FAIL
- pbo: FAIL
- deflated_sharpe: FAIL
- min_trades: FAIL
- random_walk_gate: ok
- target_above_random_walk: FAIL

## Net by year

| Year | rule | close |
|---|---|---|
| 2016 | -$45 | -$45 |
| 2017 | $0 | $0 |
| 2018 | $0 | $0 |
| 2019 | -$44 | -$44 |
| 2020 | -$156 | -$178 |
| 2021 | $0 | $0 |
| 2022 | -$45 | -$45 |
| 2023 | -$212 | -$116 |
| 2024 | -$127 | -$157 |

## Facts

| Version | Avg win | Avg loss | Avg cost | Cost / risk | Net by ETF | Exits |
|---|---|---|---|---|---|---|
| rule | $6 | -$43 | $1 | 2% | IWM -$271, QQQ -$221, SPY -$137 | stop loss 14, 12:30 time exit 3 |
| close | $100 | -$43 | $1 | 2% | IWM -$228, QQQ -$221, SPY -$137 | stop loss 15, flat by the close 2 |

## Random-walk gate

| Version | Trades | Net | Beat random | Target hit | OK |
|---|---|---|---|---|---|
| rule | 0 | $0 | - | - | yes |
| close | 0 | $0 | - | - | yes |
