# 50% pullback of a trend leg with a symmetric 1:1 bracket: history test (2026-12-22)

SPY, QQQ, IWM, design years 2016-2024 (2025-2026 locked, not read). Step 1 measures the resting-limit orders without the engine; step 2 runs the live engine with settings v5, risk 0.05% of the account ($50 on $100,000), fixed stop, one fresh $100,000 account a year, spread, fees and stop slippage counted. Rule, steps and pass rules written first: knowledge-base/strategies/half_pullback/README.md. Candidate 4 on knowledge-base/sme/ranked.md.

## Verdict

FAILED at step 1: the 50% pullback did not win often enough against the random walk (needs a target-first rate above 55% and z >= 2.0). Step 2's numbers are below for the record and cannot pass. The rule stays off and the 50%-pullback idea is closed; no re-tuning.

desk_bar (rule version net > 0 and beat random >= 95%; the combined desk's joining test, not a pass rule): no.

## Step 1: target first or stop first (Brooks: about 60/40)

Target-first rate on real bars 46.6% vs random walk 48.5%; z = -0.953 (needs a rate above 55% and z >= 2.0). Step 1 FAILED.

| Bars | Fills | Target first | Stop first | Open at 15:55 | Target-first rate | Orders used up while a position was open or after 2 fills |
|---|---|---|---|---|---|---|
| real | 2005 | 752 | 863 | 390 | 46.6% | 5 |
| random walk | 1016 | 434 | 460 | 122 | 48.5% | 5 |

| Real bars by | Fills | Target | Stop | Open | Rate |
|---|---|---|---|---|---|
| IWM | 623 | 226 | 248 | 149 | 47.7% |
| QQQ | 657 | 241 | 292 | 124 | 45.2% |
| SPY | 725 | 285 | 323 | 117 | 46.9% |
| long | 1048 | 404 | 465 | 179 | 46.5% |
| short | 957 | 348 | 398 | 211 | 46.7% |
| 2016 | 216 | 71 | 103 | 42 | 40.8% |
| 2017 | 213 | 72 | 83 | 58 | 46.5% |
| 2018 | 217 | 84 | 86 | 47 | 49.4% |
| 2019 | 229 | 86 | 97 | 46 | 47.0% |
| 2020 | 198 | 80 | 88 | 30 | 47.6% |
| 2021 | 240 | 106 | 87 | 47 | 54.9% |
| 2022 | 203 | 78 | 104 | 21 | 42.9% |
| 2023 | 247 | 88 | 119 | 40 | 42.5% |
| 2024 | 242 | 87 | 96 | 59 | 47.5% |

## Step 2: trading test

PBO across the 2 versions: 0.01 (needs under 0.2). Only the rule version can pass; close is the control (same entries held to 15:55). Needs at least 300 trades. Trials counted for deflated Sharpe: 3515.

| Version | Net | Trades | Win rate | Avg trade | Years up | Beat random | Deflated Sharpe | Random-walk gate | Step 1 | Pass |
|---|---|---|---|---|---|---|---|---|---|---|
| rule | -$961 | 99 | 29% | -$10 | 2/9 | 8% | 0.00 | ok | FAIL | no |
| close | -$1,923 | 98 | 22% | -$20 | 2/9 | 2% | 0.00 | ok | FAIL | no |

## Net by year

| Year | rule | close |
|---|---|---|
| 2016 | -$63 | -$160 |
| 2017 | -$45 | -$45 |
| 2018 | -$61 | -$116 |
| 2019 | -$8 | -$125 |
| 2020 | $183 | $191 |
| 2021 | -$203 | -$425 |
| 2022 | -$591 | -$630 |
| 2023 | -$230 | -$622 |
| 2024 | $57 | $8 |

## Facts

| Version | Avg win | Avg loss | Avg cost | Cost / risk | Net by ETF | Exits |
|---|---|---|---|---|---|---|
| rule | $72 | -$43 | $1 | 1% | IWM -$396, QQQ -$32, SPY -$533 | stop loss 67, setup no longer valid 23, flat by the close 9 |
| close | $62 | -$43 | $1 | 1% | IWM -$755, QQQ -$403, SPY -$765 | stop loss 72, flat by the close 26 |

## Random-walk gate

| Version | Trades | Net | Beat random | OK |
|---|---|---|---|---|
| rule | 99 | $305 | 70% | yes |
| close | 99 | $195 | 64% | yes |
