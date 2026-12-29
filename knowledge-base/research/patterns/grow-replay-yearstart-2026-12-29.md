# Growing sizes: replay of the live code against the sizing test (2026-12-29)

Reporting only, design years 2016-2024; no trial counted. Sizing value each morning = the account at the prior close in the sizing test's G1.

| | sizing test | live code | difference |
|---|---|---|---|
| grows (G1) | $354,876 | $283,141 | -20.21% |
| fixed (option 2) | $229,119 | $229,161 | 0.02% |

The clean check, the QQQ pair alone sized from its own account each morning: live code $171,110 (1800 trades) vs the test's sizing $167,082 (1728 trades), 2.41%.

In the combined rows each year starts at that year's sizing value; within a year the engine's 1% day stop is worked from the pair's own results only, so it is close to live but not the same.

Live, growing: worst drop -6.32%, pair 1737 trades, net $106,062; largest pair risk 0.237% of the sizing value (lock 0.21%), largest notional 100.0% (lock 100%); trades over the lock: 1.
Live, fixed: pair 1737 trades, net $52,082.

By year, live growing: 2016 $6,210, 2017 $14,058, 2018 $19,599, 2019 $3,156, 2020 $29,887, 2021 $42,784, 2022 $24,014, 2023 $15,661, 2024 $27,772
