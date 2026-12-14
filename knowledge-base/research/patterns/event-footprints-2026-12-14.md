# Big news events: footprints in public data before the news (2026-12-14)

Design years only (2016-2024); vault events left out. 30 event-ETF pairs, 9 events.

## What we found
- Unusually heavy volume (top 10% of ordinary 5-day windows) in the 5 sessions before the news: 5 of 30 pairs.
- The pre-news drift pointed the same way as the reaction: 14 of 30 pairs (half would be chance).
- Drift of 2 or more standard deviations before the news: 4 of 30 pairs.

A handful of events can't prove a tradeable rule. This only shows whether footprints are visible in our ETF bars at all, which decides whether paying for options-flow data is worth testing.

## Each event
| event | ETF | public (ET) | reaction day move % | 5-day pre volume z | pctile vs ordinary | pre drift (sd, vs SPY) | same way | hour-before volume z | hour-before move % |
|---|---|---|---|---|---|---|---|---|---|
| UK votes to leave the EU | SPY | 2016-06-23 23:00 | -3.61 | +0.4 | 72 | +1.2 | no | - | - |
| UK votes to leave the EU | GLD | 2016-06-23 23:00 | +4.88 | +0.4 | 73 | -1.6 | no | - | - |
| UK votes to leave the EU | XLF | 2016-06-23 23:00 | -5.44 | +0.6 | 79 | +0.9 | no | - | - |
| UK votes to leave the EU | IWM | 2016-06-23 23:00 | -3.83 | +0.2 | 62 | +0.2 | no | - | - |
| US strike kills Soleimani | SPY | 2020-01-02 20:30 | -0.74 | -0.7 | 30 | +0.8 | no | - | - |
| US strike kills Soleimani | XLE | 2020-01-02 20:30 | -0.30 | -0.4 | 37 | -0.2 | yes | - | - |
| US strike kills Soleimani | GLD | 2020-01-02 20:30 | +1.35 | -0.1 | 53 | +0.7 | yes | - | - |
| US strike kills Soleimani | UNG | 2020-01-02 20:30 | -0.43 | +0.9 | 83 | -0.8 | yes | - | - |
| Covid outbreak in Italy over the weekend | SPY | 2020-02-23 12:00 | -3.32 | +0.6 | 77 | -0.8 | yes | - | - |
| Covid outbreak in Italy over the weekend | QQQ | 2020-02-23 12:00 | -3.87 | +1.1 | 89 | -0.3 | yes | - | - |
| Covid outbreak in Italy over the weekend | IWM | 2020-02-23 12:00 | -3.05 | +0.2 | 63 | +0.1 | no | - | - |
| Covid outbreak in Italy over the weekend | GLD | 2020-02-23 12:00 | +0.95 | +1.1 | 90 | +4.3 | yes | - | - |
| Russia invades Ukraine | SPY | 2022-02-23 21:50 | +1.50 | +0.4 | 73 | -2.1 | no | - | - |
| Russia invades Ukraine | XLE | 2022-02-23 21:50 | -0.84 | +0.2 | 64 | +1.2 | no | - | - |
| Russia invades Ukraine | GLD | 2022-02-23 21:50 | -0.62 | +1.3 | 94 | +5.0 | no | - | - |
| Russia invades Ukraine | UNG | 2022-02-23 21:50 | +1.12 | -0.1 | 45 | +1.0 | yes | - | - |
| SVB capital raise and losses announced | XLF | 2023-03-08 16:30 | -4.07 | +0.4 | 72 | -1.3 | yes | - | - |
| SVB capital raise and losses announced | SPY | 2023-03-08 16:30 | -1.84 | +0.6 | 77 | +0.4 | no | - | - |
| SVB capital raise and losses announced | IWM | 2023-03-08 16:30 | -2.78 | +0.3 | 67 | -0.7 | yes | - | - |
| Hamas attack on Israel | XLE | 2023-10-07 06:00 | +3.44 | +1.5 | 94 | -2.3 | no | - | - |
| Hamas attack on Israel | GLD | 2023-10-07 06:00 | +1.86 | +2.0 | 98 | -1.2 | no | - | - |
| Hamas attack on Israel | SPY | 2023-10-07 06:00 | +0.64 | +1.1 | 91 | +0.3 | yes | - | - |
| SEC approves spot bitcoin ETFs | QQQ | 2024-01-10 16:15 | +0.20 | -0.6 | 28 | +0.4 | yes | - | - |
| SEC approves spot bitcoin ETFs | SPY | 2024-01-10 16:15 | -0.04 | -0.3 | 46 | +1.0 | no | - | - |
| Iran drone and missile attack on Israel | XLE | 2024-04-13 16:00 | -0.90 | +0.6 | 80 | -0.2 | yes | - | - |
| Iran drone and missile attack on Israel | GLD | 2024-04-13 16:00 | +1.86 | +2.1 | 98 | +1.4 | yes | - | - |
| Iran drone and missile attack on Israel | SPY | 2024-04-13 16:00 | -1.24 | +0.1 | 65 | -0.9 | yes | - | - |
| US warns Iran is about to launch missiles at Israel | XLE | 2024-10-01 11:00 | +2.23 | +0.6 | 79 | -0.9 | no | +3.1 | +0.72 |
| US warns Iran is about to launch missiles at Israel | GLD | 2024-10-01 11:00 | +1.04 | +0.8 | 84 | -0.3 | no | +0.8 | -0.35 |
| US warns Iran is about to launch missiles at Israel | SPY | 2024-10-01 11:00 | -0.93 | -0.3 | 44 | +0.3 | no | +1.8 | -0.26 |

## Event notes
- UK votes to leave the EU (2016-06-23 23:00 ET): Result clear overnight after the US close.
- US strike kills Soleimani (2020-01-02 20:30 ET): Reported in the evening after the US close.
- Covid outbreak in Italy over the weekend (2020-02-23 12:00 ET): Weekend news; first US session Feb 24.
- Russia invades Ukraine (2022-02-23 21:50 ET): Putin's announcement late evening US time.
- SVB capital raise and losses announced (2023-03-08 16:30 ET): After-close announcement; bank failed Mar 10.
- Hamas attack on Israel (2023-10-07 06:00 ET): Saturday; first US session Oct 9.
- SEC approves spot bitcoin ETFs (2024-01-10 16:15 ET): None of our ETFs holds bitcoin; kept because Nil asked about it.
- Iran drone and missile attack on Israel (2024-04-13 16:00 ET): Saturday; first US session Apr 15.
- US warns Iran is about to launch missiles at Israel (2024-10-01 11:00 ET): Reported during the US session, so the hour before is visible.
