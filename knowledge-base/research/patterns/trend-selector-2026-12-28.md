# Before-the-open trend-day selector, then trend-from-the-open (2026-12-28)

Design years 2016-2024 only (2025-2026 locked). Rules written first: knowledge-base/strategies/trend_day_selector/README.md. SPY, QQQ, IWM; $250 risk a bet; spread, fees and stop slippage. History only.

## Verdict

Nothing passed.

Fresh count: 44 trials (old count on record: 3558). PBO 0.83.

## Step 1: the prediction

Strong trend days (1%+ open to close, close in the outer fifth): 15.2% of fund-days in 2016-2020, 23.5% in 2021-2024.

| Rule | Flagged 2016-20 | Strong rate | Lift | Flagged 2021-24 | Strong rate | Lift |
|---|---|---|---|---|---|---|
| S1 | 765 | 20.0% | 1.32 | 614 | 24.8% | 1.05 |
| S2 | 863 | 15.1% | 0.99 | 653 | 23.3% | 0.99 |
| S3 (chosen) | 120 | 30.8% | 2.03 | 105 | 22.9% | 0.97 |
| S4 | 1464 | 16.9% | 1.12 | 1149 | 23.6% | 1.00 |

Judged on 2021-2024: beat random days 33%; failed (needs lift 1.2 and 95%).

## Step 2: the trade

| | $ a day | $ a month | Trades | Years up | Green days | Worst drop | Worst day | Days losing over $1,000 | Win rate | Long | Short | Beat random | Deflated Sharpe | Passed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TRADE | -$2 | -$43 | 136 | 2/9 | 26% | -$5,346 | -$357 | 0 | 29% | -$3,168 (70) | -$1,520 (66) | 1% | 0.00 | no |
| CONTROL | -$1 | -$27 | 4512 | 5/9 | 39% | -$10,579 | -$474 | 0 | 37% | -$2,140 (2310) | -$759 (2202) | - | 0.01 | no |

Option 2 alone: $57 a day, worst drop -$8,892.

- TRADE + option 2: $55 a day, $1,152 a month, worst drop -$9,003, worst day -$3,373, days losing over $1,000: 42, 9/9 years up.
- CONTROL + option 2: $56 a day, $1,169 a month, worst drop -$9,424, worst day -$3,396, days losing over $1,000: 54, 9/9 years up.

Failed checks: TRADE: selector, net, years, beat_random, deflated_sharpe, pbo; CONTROL: control (not a pick)

```
{
 "years": [
  "2016",
  "2017",
  "2018",
  "2019",
  "2020",
  "2021",
  "2022",
  "2023",
  "2024"
 ],
 "n_new": 44,
 "n_old": 3558,
 "pbo": 0.831,
 "selector": {
  "base_pick": 0.1518,
  "base_judge": 0.2352,
  "rules": {
   "S1": {
    "flagged_pick": 765,
    "rate_pick": 0.2,
    "lift_pick": 1.318,
    "flagged_judge": 614,
    "rate_judge": 0.2476,
    "lift_judge": 1.053
   },
   "S2": {
    "flagged_pick": 863,
    "rate_pick": 0.1506,
    "lift_pick": 0.992,
    "flagged_judge": 653,
    "rate_judge": 0.2328,
    "lift_judge": 0.99
   },
   "S3": {
    "flagged_pick": 120,
    "rate_pick": 0.3083,
    "lift_pick": 2.031,
    "flagged_judge": 105,
    "rate_judge": 0.2286,
    "lift_judge": 0.972
   },
   "S4": {
    "flagged_pick": 1464,
    "rate_pick": 0.1694,
    "lift_pick": 1.116,
    "flagged_judge": 1149,
    "rate_judge": 0.2359,
    "lift_judge": 1.003
   }
  },
  "chosen": "S3",
  "judge": {
   "strong_flagged": 24,
   "flagged": 105,
   "beat_random": 0.328,
   "passed": false
  }
 },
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
 "passed_any": []
}
```
