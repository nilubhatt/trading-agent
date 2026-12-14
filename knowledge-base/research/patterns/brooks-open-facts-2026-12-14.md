# Al Brooks's opening claims measured on our data (2026-12-14)

Design years 2016-2024 only, 17994 ETF-days (GLD, IWM, QQQ, SPY, UNG, XLE, XLF, XLK). 5-minute regular-session bars (78 a day; Brooks counts 81 on the Emini). Definitions are in research/brooks_open.py and were fixed before measuring.

The random-walk column is a price series with no pattern at all and the same bars: where our figure is close to it, the claim holds by arithmetic and gives no edge.

| Claim | Brooks | All ETFs | Random walk | GLD | IWM | QQQ | SPY | UNG | XLE | XLF | XLK |
|---|---|---|---|---|---|---|---|---|---|---|---|
| High or low of the day already in by the end of bar 1 (09:35) | 20% | 35% | 14% | 27% | 36% | 31% | 27% | 26% | 46% | 45% | 38% |
| ... by bar 7 (10:05) | 50% | 69% | 37% | 70% | 71% | 67% | 58% | 56% | 78% | 78% | 72% |
| ... by bar 12 (10:30) | 70% | 80% | 51% | 83% | 82% | 79% | 71% | 69% | 87% | 86% | 82% |
| ... by bar 15 (10:45) | 80% | 85% | 58% | 87% | 87% | 84% | 77% | 80% | 91% | 90% | 87% |
| ... by bar 18 (11:00) | 90% | 88% | 64% | 91% | 91% | 87% | 81% | 84% | 93% | 92% | 89% |
| ... by bar 30 (12:00) | over 90% | 95% | 81% | 96% | 97% | 94% | 91% | 94% | 98% | 97% | 95% |
| Strong first 30 minutes later trades back to the open | about 50% reverse | 54% | 66% | 55% | 53% | 53% | 60% | 55% | 52% | 55% | 55% |
| Strong first 30 minutes, day closes on the other side of the open | - | 26% | 34% | 28% | 26% | 26% | 30% | 24% | 24% | 26% | 23% |
| Strong first 30 minutes, day closes beyond that 30-minute extreme | - | 46% | 47% | 42% | 50% | 48% | 47% | 45% | 45% | 43% | 47% |
| Days that trend from the open | about 1 in 5 | 14% | 13% | 13% | 14% | 15% | 14% | 14% | 13% | 13% | 15% |
| After a break of the 18-bar range, the other end holds for the day | 90% | 87% | 63% | 89% | 89% | 85% | 80% | 83% | 92% | 91% | 88% |
| After a break of the 18-bar range, a measured move (range height) is reached | his target | 18% | 40% | 19% | 15% | 17% | 23% | 24% | 12% | 16% | 17% |
| Failed 18-bar breakout then a break of the other side: no return beyond the day's extreme | 90% | 89% | 75% | 86% | 90% | 85% | 86% | 94% | 97% | 88% | 90% |
| Strong bull (bear) day with a tail: the tail was made in the first 90 minutes | 90% | 76% | 44% | 81% | 79% | 73% | 66% | 68% | 83% | 81% | 75% |

Counts: strong opening moves 7271, 18-bar breakouts 15173, failed-then-other 1495, tail days 7513.

