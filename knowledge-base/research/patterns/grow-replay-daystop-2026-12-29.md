# Growing sizes: replay of the live code against the sizing test (2026-12-29)

Reporting only, design years 2016-2024; no trial counted. Sizing value each morning = the account at the prior close in the sizing test's G1.

| | sizing test | live code | difference |
|---|---|---|---|
| grows (G1) | $354,876 | $220,908 | -37.75% |
| fixed (option 2) | $229,119 | $229,161 | 0.02% |

The clean check, the QQQ pair alone sized from its own account each morning: live code $171,110 (1800 trades) vs the test's sizing $167,082 (1728 trades), 2.41%.

In the combined rows each year starts at the sizing value and each day's 1% stop is worked from that morning's sizing value, as live; the engine still sees only the pair's own results within a year.

Live, growing: worst drop -6.94%, pair 794 trades, net $43,828; largest pair risk 0.237% of the sizing value (lock 0.21%), largest notional 100.0% (lock 100%); trades over the lock: 1.
Live, fixed: pair 1737 trades, net $52,082.

By year, live growing: 2016 $6,975, 2017 $12,500, 2018 $7,485, 2019 $2,881, 2020 $24,243, 2021 $10,200, 2022 $24,014, 2023 $18,538, 2024 $14,070
