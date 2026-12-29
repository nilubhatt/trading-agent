# Growing sizes: replay of the live code against the sizing test (2026-12-29)

Reporting only, design years 2016-2024; no trial counted. Sizing value each morning = the account at the prior close in the sizing test's G1.

| | sizing test | live code | difference |
|---|---|---|---|
| grows (G1) | $354,876 | $278,223 | -21.6% |
| fixed (option 2) | $229,119 | $229,161 | 0.02% |

The clean check, the QQQ pair alone sized from its own account each morning: live code $171,110 (1800 trades) vs the test's sizing $167,082 (1728 trades), 2.41%.

In the combined rows the engine's own 1% day stop is worked from the pair's own account, not the whole account, so a growing pair is held back more there than it would be live.

Live, growing: worst drop -6.32%, pair 1673 trades, net $101,143; largest pair risk 0.237% of the sizing value (lock 0.21%), largest notional 100.0% (lock 100%); trades over the lock: 1.
Live, fixed: pair 1737 trades, net $52,082.

By year, live growing: 2016 $6,210, 2017 $14,058, 2018 $19,599, 2019 $3,156, 2020 $29,887, 2021 $42,827, 2022 $25,256, 2023 $13,007, 2024 $24,223
