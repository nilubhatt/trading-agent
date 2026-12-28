# Trend-day selector, version 2: previous sessions, news and the first half hour (2026-12-28)

Design years 2016-2024 only (2025-2026 locked). Rules written first: knowledge-base/strategies/trend_day_selector/README.md (Version 2). Fit on 2016-2020, judged on 2021-2024. History only.

## Verdict

Nothing passed.

Fresh count: 51 trials (old count on record: 3559). PBO 0.48.

Strong trend days: 15.2% of fund-days in 2016-2020, 23.5% in 2021-2024.

## What each group of inputs tells, on 2021-2024 (unseen by the fit)

| Inputs | AUC 2016-20 | AUC 2021-24 | Flagged 2021-24 | Strong rate | Lift | Beat random | Passed |
|---|---|---|---|---|---|---|---|
| Previous sessions | 0.722 | 0.677 | 930 | 37.7% | 1.60 | 100% | yes |
| News and the open | 0.604 | 0.497 | 640 | 24.1% | 1.02 | 79% | no |
| First half hour | 0.601 | 0.568 | 650 | 29.5% | 1.26 | 100% | yes |
| Before the open (P+N) | 0.735 | 0.672 | 924 | 37.8% | 1.61 | 100% | yes |
| All three | 0.752 | 0.683 | 952 | 37.6% | 1.60 | 100% | yes |

News coverage: 134 sessions with a GDELT surge or build-up. Sources: cpi: not fetched yet; jobs: not fetched yet; earnings: 792 8-K item 2.02 filings from SEC EDGAR; insider: 2809 filing days from SEC insider transaction data sets; news: news surges or build-ups on 134 sessions (GDELT DOC 2.0 API, daily article counts (timelinevolraw))

## The trade (P+N+T flagged days, 10:00 entry)

| | $ a day | $ a month | Trades | 2016-20 | 2021-24 | Years up | Worst drop | Worst day | Days losing over $1,000 | Win rate | Beat random | Deflated Sharpe | Passed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TRADE | $5 | $94 | 1629 | $4,630 | $5,561 | 7/9 | -$3,099 | -$509 | 0 | 43% | 96% | 0.32 | no |
| CONTROL | $2 | $50 | 6350 | $2,249 | $3,116 | 6/9 | -$6,836 | -$509 | 0 | 38% | - | 0.04 | no |

Option 2 alone: $57 a day, worst drop -$8,892.

- TRADE + option 2: $62 a day, worst drop -$8,722, worst day -$3,467, days losing over $1,000: 40, 9/9 years up.
- CONTROL + option 2: $59 a day, worst drop -$8,903, worst day -$3,467, days losing over $1,000: 48, 9/9 years up.

Failed checks: TRADE: deflated_sharpe, pbo; CONTROL: control (not a pick)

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
 "n_new": 51,
 "n_old": 3559,
 "pbo": 0.476,
 "predictors": {
  "base_pick": 0.1518,
  "base_judge": 0.2352,
  "versions": {
   "P": {
    "inputs": [
     "ret1",
     "ret3",
     "ret5",
     "prng",
     "coil",
     "ploc",
     "nstrong5",
     "volreg",
     "trend"
    ],
    "auc_pick": 0.722,
    "auc_judge": 0.677,
    "flagged_judge": 930,
    "rate_judge": 0.3774,
    "lift_judge": 1.605,
    "beat_random": 1.0,
    "weights": {
     "ret1": 0.079,
     "ret3": -0.158,
     "ret5": -0.261,
     "prng": 0.023,
     "coil": 0.035,
     "ploc": -0.04,
     "nstrong5": 0.27,
     "volreg": 0.186,
     "trend": -0.203
    },
    "passed": true
   },
   "N": {
    "inputs": [
     "gap",
     "cpi",
     "jobs",
     "fomc",
     "earn",
     "news",
     "nonews"
    ],
    "auc_pick": 0.604,
    "auc_judge": 0.497,
    "flagged_judge": 640,
    "rate_judge": 0.2406,
    "lift_judge": 1.023,
    "beat_random": 0.794,
    "weights": {
     "gap": 0.25,
     "cpi": 0.0,
     "jobs": 0.0,
     "fomc": -0.014,
     "earn": -0.043,
     "news": -0.081,
     "nonews": -0.202
    },
    "passed": false
   },
   "T": {
    "inputs": [
     "mv10",
     "rng10",
     "eff10",
     "loc10"
    ],
    "auc_pick": 0.601,
    "auc_judge": 0.568,
    "flagged_judge": 650,
    "rate_judge": 0.2954,
    "lift_judge": 1.256,
    "beat_random": 0.999,
    "weights": {
     "mv10": -0.085,
     "rng10": 0.332,
     "eff10": 0.132,
     "loc10": -0.002
    },
    "passed": true
   },
   "P+N": {
    "inputs": [
     "ret1",
     "ret3",
     "ret5",
     "prng",
     "coil",
     "ploc",
     "nstrong5",
     "volreg",
     "trend",
     "gap",
     "cpi",
     "jobs",
     "fomc",
     "earn",
     "news",
     "nonews"
    ],
    "auc_pick": 0.735,
    "auc_judge": 0.672,
    "flagged_judge": 924,
    "rate_judge": 0.3777,
    "lift_judge": 1.606,
    "beat_random": 1.0,
    "weights": {
     "ret1": 0.078,
     "ret3": -0.145,
     "ret5": -0.246,
     "prng": 0.002,
     "coil": 0.029,
     "ploc": -0.037,
     "nstrong5": 0.265,
     "volreg": 0.176,
     "trend": -0.197,
     "gap": 0.191,
     "cpi": 0.0,
     "jobs": 0.0,
     "fomc": 0.024,
     "earn": -0.04,
     "news": -0.045,
     "nonews": -0.105
    },
    "passed": true
   },
   "P+N+T": {
    "inputs": [
     "ret1",
     "ret3",
     "ret5",
     "prng",
     "coil",
     "ploc",
     "nstrong5",
     "volreg",
     "trend",
     "gap",
     "cpi",
     "jobs",
     "fomc",
     "earn",
     "news",
     "nonews",
     "mv10",
     "rng10",
     "eff10",
     "loc10"
    ],
    "auc_pick": 0.752,
    "auc_judge": 0.683,
    "flagged_judge": 952,
    "rate_judge": 0.3761,
    "lift_judge": 1.599,
    "beat_random": 1.0,
    "weights": {
     "ret1": 0.101,
     "ret3": -0.134,
     "ret5": -0.238,
     "prng": -0.079,
     "coil": 0.004,
     "ploc": -0.032,
     "nstrong5": 0.289,
     "volreg": 0.205,
     "trend": -0.217,
     "gap": 0.143,
     "cpi": 0.0,
     "jobs": 0.0,
     "fomc": 0.043,
     "earn": -0.043,
     "news": -0.055,
     "nonews": -0.119,
     "mv10": 0.045,
     "rng10": 0.259,
     "eff10": 0.142,
     "loc10": -0.011
    },
    "passed": true
   }
  }
 },
 "event_notes": {
  "cpi": "not fetched yet",
  "jobs": "not fetched yet",
  "earnings": "792 8-K item 2.02 filings from SEC EDGAR",
  "insider": "2809 filing days from SEC insider transaction data sets",
  "news": "news surges or build-ups on 134 sessions (GDELT DOC 2.0 API, daily article counts (timelinevolraw))"
 },
 "news_sessions_flagged": 134,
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
