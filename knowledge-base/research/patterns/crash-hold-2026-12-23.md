# When to keep holding after a bad overnight fall (2026-12-23)

Plan written first: knowledge-base/strategies/crash_hold/README.md. Overnight hold at $5,000 a fund (SPY, QQQ, IWM), design years 2016-2024; 2025-2026 locked. A bad night: the fund opens below its prior close by at least its gap95 (95th percentile of its opening gaps over the previous 250 sessions).

Fresh count after this run: 14 (old count on record: 3556).

## The exits on the nights the hold was in

| | Bad-night cases | Net on bad nights | Extra hold, bad mornings | Same exit, ordinary mornings | Alone: $ a year | Worst drop | With the pair: $ a year | Worst drop | Days over 1% | 10% stop | Helps |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Sell at the open (as now) | 89 | -$6,838 | +0.00% | - | $1,268 | -$1,424 | $2,732 | -$1,360 | 0 | never | - |
| CR1 hold to 15:55 after a bad night | 89 | -$6,972 | -0.03% | -0.01% | $1,253 | -$1,342 | $2,718 | -$1,278 | 0 | never | no |
| CR2 wait for half the fall back, with a stop | 89 | -$6,703 | +0.03% | -0.01% | $1,283 | -$1,415 | $2,747 | -$1,351 | 0 | never | yes |

CR1 hold to 15:55 after a bad night: failed checks: loses_less_on_bad_nights, beats_ordinary_mornings. Exits on bad nights: {'open': 0, '15:55': 89, 'stop': 0, 'half back': 0}.

Ten worst bad-night cases, CR1 hold to 15:55 after a bad night:
- 2020-09-08 QQQ: -$240 (15:55)
- 2020-02-27 QQQ: -$227 (15:55)
- 2021-11-26 IWM: -$222 (15:55)
- 2024-02-13 IWM: -$222 (15:55)
- 2018-02-05 SPY: -$190 (15:55)
- 2018-02-05 QQQ: -$188 (15:55)
- 2020-02-24 QQQ: -$185 (15:55)
- 2018-02-05 IWM: -$180 (15:55)
- 2024-07-24 QQQ: -$172 (15:55)
- 2024-08-02 IWM: -$169 (15:55)

CR2 wait for half the fall back, with a stop: failed checks: none. Exits on bad nights: {'open': 0, '15:55': 22, 'stop': 26, 'half back': 41}.

Ten worst bad-night cases, CR2 wait for half the fall back, with a stop:
- 2024-02-13 IWM: -$235 (stop)
- 2021-11-26 IWM: -$205 (stop)
- 2020-02-27 QQQ: -$190 (stop)
- 2020-02-24 QQQ: -$185 (15:55)
- 2024-08-02 IWM: -$169 (15:55)
- 2019-08-05 QQQ: -$169 (stop)
- 2019-05-13 QQQ: -$163 (15:55)
- 2020-02-24 SPY: -$158 (15:55)
- 2020-02-24 IWM: -$151 (15:55)
- 2021-09-20 QQQ: -$147 (stop)

Ten worst bad-night cases selling at the open:
- 2024-08-05 IWM: -$257
- 2020-09-08 QQQ: -$208
- 2020-02-24 QQQ: -$183
- 2024-08-05 SPY: -$179
- 2024-08-02 IWM: -$171
- 2024-02-13 IWM: -$168
- 2020-02-24 IWM: -$159
- 2020-02-24 SPY: -$152
- 2020-03-06 QQQ: -$151
- 2021-11-26 IWM: -$140

## Every morning, held or not (2016-2024)

| Fund | Kind | Mornings | Open to 10:30 | Open to 15:55 | Half the fall back by 15:55 | All of it back | Median minutes to half | Kept falling to 15:55 | Next close below the open |
|---|---|---|---|---|---|---|---|---|---|
| SPY | bad | 67 | +0.11% | +0.06% | 51% | 24% | 77.5 | 46% | 52% |
| SPY | ordinary | 2010 | +0.01% | +0.01% | 93% | 85% | 0.0 | 46% | 44% |
| QQQ | bad | 69 | +0.30% | +0.21% | 61% | 23% | 62.5 | 52% | 54% |
| QQQ | ordinary | 1995 | +0.01% | +0.01% | 92% | 86% | 0 | 46% | 42% |
| IWM | bad | 57 | +0.04% | -0.04% | 56% | 28% | 42.5 | 46% | 47% |
| IWM | ordinary | 2000 | -0.01% | -0.03% | 92% | 86% | 0 | 49% | 48% |

Splits on bad mornings (known at the time; information only):

- SPY: still in an up-trend: yes (n=37): open to 15:55 -0.14%, kept falling 49%; still in an up-trend: no (n=30): open to 15:55 +0.31%, kept falling 43%; fall over 2x gap95: yes (n=14): open to 15:55 +0.80%, kept falling 29%; fall over 2x gap95: no (n=53): open to 15:55 -0.13%, kept falling 51%; up at 10:00: yes (n=33): open to 15:55 +0.54%, kept falling 30%; up at 10:00: no (n=34): open to 15:55 -0.41%, kept falling 62%
  - Worst bad mornings: 2020-03-16 gap -11.0% then +0.1% to 15:55, 2020-03-09 gap -7.4% then +1.0% to 15:55, 2020-03-18 gap -7.1% then +1.1% to 15:55, 2020-03-12 gap -6.7% then -1.4% to 15:55, 2024-08-05 gap -4.0% then +0.8% to 15:55
- QQQ: still in an up-trend: yes (n=35): open to 15:55 +0.00%, kept falling 49%; still in an up-trend: no (n=34): open to 15:55 +0.43%, kept falling 56%; fall over 2x gap95: yes (n=12): open to 15:55 +1.48%, kept falling 33%; fall over 2x gap95: no (n=57): open to 15:55 -0.05%, kept falling 56%; up at 10:00: yes (n=46): open to 15:55 +0.65%, kept falling 41%; up at 10:00: no (n=23): open to 15:55 -0.66%, kept falling 74%
  - Worst bad mornings: 2020-03-16 gap -10.2% then -0.2% to 15:55, 2020-03-09 gap -7.0% then +1.5% to 15:55, 2020-03-12 gap -6.8% then -1.1% to 15:55, 2020-03-18 gap -5.7% then +1.2% to 15:55, 2024-08-05 gap -5.3% then +2.2% to 15:55
- IWM: still in an up-trend: yes (n=17): open to 15:55 +0.13%, kept falling 35%; still in an up-trend: no (n=40): open to 15:55 -0.12%, kept falling 50%; fall over 2x gap95: yes (n=13): open to 15:55 -0.88%, kept falling 54%; fall over 2x gap95: no (n=44): open to 15:55 +0.21%, kept falling 43%; up at 10:00: yes (n=33): open to 15:55 +0.58%, kept falling 27%; up at 10:00: no (n=24): open to 15:55 -0.90%, kept falling 71%
  - Worst bad mornings: 2020-03-16 gap -11.9% then -2.5% to 15:55, 2020-03-12 gap -7.3% then -3.0% to 15:55, 2020-03-09 gap -7.1% then -1.8% to 15:55, 2020-03-18 gap -5.3% then -5.1% to 15:55, 2024-08-05 gap -5.3% then +1.9% to 15:55

## Long-history check (daily, before 2016; fetched at run time, not stored)

- SPY (from 1993-01-29): 2000-02: 21 bad mornings, open to close +1.19%, kept falling 29% (ordinary -0.12%); 2008: 28 bad mornings, open to close -0.32%, kept falling 57% (ordinary -0.14%); other years: 127 bad mornings, open to close +0.14%, kept falling 47% (ordinary +0.01%)
- QQQ (from 1999-03-10): 2000-02: 19 bad mornings, open to close +2.41%, kept falling 26% (ordinary -0.28%); 2008: 18 bad mornings, open to close +0.48%, kept falling 44% (ordinary -0.15%); other years: 66 bad mornings, open to close -0.10%, kept falling 50% (ordinary +0.03%)
- IWM (from 2000-05-26): 2000-02: 12 bad mornings, open to close +1.96%, kept falling 25% (ordinary -0.15%); 2008: 23 bad mornings, open to close +0.97%, kept falling 39% (ordinary -0.17%); other years: 72 bad mornings, open to close +0.01%, kept falling 49% (ordinary +0.02%)

S&P 500 days that fell 5% or more (close to close, from 1970-01-02): 21

- 1987-10-16: -5.2%, next day -20.5%, next 5 days -12.2%
- 1987-10-19: -20.5%, next day +5.3%, next 5 days +1.3%
- 1987-10-26: -8.3%, next day +2.4%, next 5 days +12.3%
- 1988-01-08: -6.8%, next day +1.7%, next 5 days +3.5%
- 1989-10-13: -6.1%, next day +2.8%, next 5 days +4.0%
- 1997-10-27: -6.9%, next day +5.1%, next 5 days +7.1%
- 1998-08-31: -6.8%, next day +3.9%, next 5 days +6.9%
- 2000-04-14: -5.8%, next day +3.3%, next 5 days +5.4%
- 2008-09-29: -8.8%, next day +5.4%, next 5 days -4.5%
- 2008-10-07: -5.7%, next day -1.1%, next 5 days +0.2%
- 2008-10-09: -7.6%, next day -1.2%, next 5 days +4.0%
- 2008-10-15: -9.0%, next day +4.2%, next 5 days -1.2%
- 2008-10-22: -6.1%, next day +1.3%, next 5 days +3.7%
- 2008-11-05: -5.3%, next day -5.0%, next 5 days -10.5%
- 2008-11-06: -5.0%, next day +2.9%, next 5 days +0.7%
- 2008-11-12: -5.2%, next day +6.9%, next 5 days -5.4%
- 2008-11-19: -6.1%, next day -6.7%, next 5 days +10.1%
- 2008-11-20: -6.7%, next day +6.3%, next 5 days +19.1%
- 2008-12-01: -8.9%, next day +4.0%, next 5 days +11.5%
- 2009-01-20: -5.3%, next day +4.3%, next 5 days +5.0%
- 2011-08-08: -6.7%, next day +4.7%, next 5 days +7.6%
