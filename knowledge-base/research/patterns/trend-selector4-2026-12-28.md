# Trend-day selector, version 4: opening-range breakout on predicted trend days (2026-12-28)

Rules written first: knowledge-base/strategies/trend_day_selector/README.md (Version 4). SPY, QQQ, IWM; $250 a bet. History only.

## Verdict

Nothing passed.

Fresh count: 55 (old count on record: 3554). PBO 0.00. Flagged fund-days: 1601.

| | $ a day | $ a month | Trades | 2016-20 | 2021-24 | Years up | Worst drop | Worst day | Days losing over $1,000 | Win rate | Long | Short | Beat random | Deflated Sharpe | Passed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TRADE | -$5 | -$95 | 1489 | -$4,949 | -$5,320 | 3/9 | -$11,519 | -$505 | 0 | 42% | -$2,974 | -$7,296 | 36% | 0.00 | no |
| CONTROL | -$15 | -$309 | 5846 | -$15,763 | -$17,587 | 0/9 | -$35,733 | -$506 | 0 | 40% | -$13,505 | -$19,845 | - | 0.00 | no |

Option 2 alone: $57 a day, worst drop -$8,892.

- TRADE + option 2: $53 a day, worst drop -$9,039, worst day -$3,519, days losing over $1,000: 43, 9/9 years up.
- CONTROL + option 2: $42 a day, worst drop -$9,874, worst day -$3,519, days losing over $1,000: 48, 9/9 years up.

Failed checks: TRADE: net, years, beat_random, deflated_sharpe, 2021-2024; CONTROL: control (not a pick)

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
 "n_new": 55,
 "n_old": 3554,
 "pbo": 0.0,
 "flagged_days": 1601,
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
