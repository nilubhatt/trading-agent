# Fresh list 2, corrected sizing tables (reporting only, 2026-12-28)

The Dec 28 run's pair trades were already $200 trades (v12) before being scaled as $50 ones; this corrects the option 2 lines and the pair-size table. The DW1/DW2 verdicts stand as run.

Option 2 alone (no stops applied): $57 a day, $1,196 a month, worst drop -$8,892, worst day -$3,373, 9/9 years up.

- DW1 + option 2: $46 a day, $958 a month, worst drop -$7,222, worst day -$3,003, days losing over $1,000: 48, 9/9 years up.
- DW2 + option 2: $46 a day, $967 a month, worst drop -$10,480, worst day -$3,296, days losing over $1,000: 52, 9/9 years up.
- DW1+DW2 + option 2: $35 a day, $730 a month, worst drop -$12,313, worst day -$3,128, days losing over $1,000: 65, 6/9 years up.

| QQQ pair | $ a month | $ a day | Worst drop | Worst day | Days losing over $1,000 | Money per trade vs $50 | Share trimmed |
|---|---|---|---|---|---|---|---|
| $50 untrimmed | $122 | $6 | -$1,821 | -$178 | 0 | 1.00x | 0% |
| $50 trimmed at $100,000 | $122 | $6 | -$1,821 | -$178 | 0 | 1.00x | 0% |
| $200 untrimmed | $488 | $23 | -$7,283 | -$712 | 0 | 4.00x | 0% |
| $200 trimmed at $100,000 | $482 | $23 | -$7,262 | -$699 | 0 | 3.83x | 13% |
| $500 untrimmed | $1,220 | $58 | -$18,206 | -$1,780 | 32 | 10.00x | 0% |
| $500 trimmed at $100,000 | $882 | $42 | -$11,283 | -$1,340 | 11 | 5.95x | 67% |
| $1000 untrimmed | $2,440 | $116 | -$36,413 | -$3,560 | 134 | 20.00x | 0% |
| $1000 trimmed at $100,000 | $1,098 | $52 | -$11,700 | -$2,022 | 24 | 6.56x | 93% |

```
{
 "option2_alone": {
  "net": 129118.92,
  "per_day": 57.08,
  "per_month": 1195.55,
  "by_year": {
   "2016": 6210.08,
   "2017": 14589.57,
   "2018": 15525.4,
   "2019": 3553.95,
   "2020": 26005.19,
   "2021": 24703.5,
   "2022": 8111.68,
   "2023": 8016.59,
   "2024": 22402.96
  },
  "up": 9,
  "years_up": "9/9",
  "green_days": 0.546,
  "worst_drop": -8891.85,
  "worst_day": -3372.61,
  "days_over_1000_loss": 40,
  "sharpe": 1.91
 },
 "with_option2": {
  "DW1": {
   "net": 103489.36,
   "per_day": 45.75,
   "per_month": 958.23,
   "by_year": {
    "2016": 1695.2,
    "2017": 1444.39,
    "2018": 13950.71,
    "2019": 1995.94,
    "2020": 27634.61,
    "2021": 22289.48,
    "2022": 6908.8,
    "2023": 12847.13,
    "2024": 14723.1
   },
   "up": 9,
   "years_up": "9/9",
   "green_days": 0.518,
   "worst_drop": -7221.71,
   "worst_day": -3003.34,
   "days_over_1000_loss": 48,
   "sharpe": 1.43
  },
  "DW2": {
   "net": 104421.7,
   "per_day": 46.16,
   "per_month": 966.87,
   "by_year": {
    "2016": 3005.34,
    "2017": 9331.63,
    "2018": 12249.54,
    "2019": 486.59,
    "2020": 23079.77,
    "2021": 25994.14,
    "2022": 7969.64,
    "2023": 5873.67,
    "2024": 16431.38
   },
   "up": 9,
   "years_up": "9/9",
   "green_days": 0.534,
   "worst_drop": -10479.74,
   "worst_day": -3296.12,
   "days_over_1000_loss": 52,
   "sharpe": 1.45
  },
  "DW1+DW2": {
   "net": 78792.14,
   "per_day": 34.83,
   "per_month": 729.56,
   "by_year": {
    "2016": -1509.54,
    "2017": -3813.55,
    "2018": 10674.85,
    "2019": -1071.42,
    "2020": 24709.19,
    "2021": 23580.12,
    "2022": 6766.76,
    "2023": 10704.21,
    "2024": 8751.52
   },
   "up": 6,
   "years_up": "6/9",
   "green_days": 0.504,
   "worst_drop": -12312.56,
   "worst_day": -3128.49,
   "days_over_1000_loss": 65,
   "sharpe": 1.03
  }
 },
 "pair_sizes": {
  "$50 untrimmed": {
   "per_month": 122.01,
   "per_day": 5.83,
   "worst_drop": -1820.63,
   "worst_day": -177.99,
   "days_over_1000_loss": 0,
   "money_per_trade_vs_50": 1.0,
   "share_trimmed": 0.0
  },
  "$50 trimmed at $100,000": {
   "per_month": 122.01,
   "per_day": 5.83,
   "worst_drop": -1820.63,
   "worst_day": -177.99,
   "days_over_1000_loss": 0,
   "money_per_trade_vs_50": 1.0,
   "share_trimmed": 0.0
  },
  "$200 untrimmed": {
   "per_month": 488.02,
   "per_day": 23.3,
   "worst_drop": -7282.52,
   "worst_day": -711.96,
   "days_over_1000_loss": 0,
   "money_per_trade_vs_50": 4.0,
   "share_trimmed": 0.0
  },
  "$200 trimmed at $100,000": {
   "per_month": 481.84,
   "per_day": 23.01,
   "worst_drop": -7262.02,
   "worst_day": -699.24,
   "days_over_1000_loss": 0,
   "money_per_trade_vs_50": 3.83,
   "share_trimmed": 0.13
  },
  "$500 untrimmed": {
   "per_month": 1220.06,
   "per_day": 58.25,
   "worst_drop": -18206.3,
   "worst_day": -1779.9,
   "days_over_1000_loss": 32,
   "money_per_trade_vs_50": 10.0,
   "share_trimmed": 0.0
  },
  "$500 trimmed at $100,000": {
   "per_month": 882.13,
   "per_day": 42.12,
   "worst_drop": -11283.14,
   "worst_day": -1339.6,
   "days_over_1000_loss": 11,
   "money_per_trade_vs_50": 5.95,
   "share_trimmed": 0.669
  },
  "$1000 untrimmed": {
   "per_month": 2440.12,
   "per_day": 116.5,
   "worst_drop": -36412.6,
   "worst_day": -3559.8,
   "days_over_1000_loss": 134,
   "money_per_trade_vs_50": 20.0,
   "share_trimmed": 0.0
  },
  "$1000 trimmed at $100,000": {
   "per_month": 1097.51,
   "per_day": 52.4,
   "worst_drop": -11700.29,
   "worst_day": -2022.2,
   "days_over_1000_loss": 24,
   "money_per_trade_vs_50": 6.56,
   "share_trimmed": 0.929
  }
 }
}
```
