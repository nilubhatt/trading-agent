# Price action is genetically based

- URL: https://www.brookstradingcourse.com/how-to-trade-manual/price-action-genetically-based/
- Published: April 24, 2020 (metadata: last modified May 17, 2022). Author: Al Brooks.
- Citation id: **Brooks site, How To Trade Manual: Price action is genetically based**
- Read as text on the public site (free chapter), Dec 16 2026. The unlabeled example charts were not seen.
- Status: read

## Brooks
- Charts reflect human behaviour, which he argues is genetic; with labels removed he cannot tell a
  1910 chart from a 2010 chart, or a 5-minute Forex chart from a monthly Dow chart.
- Computers have some effect, but algorithms look for logical edges as traders always have; they move
  trading closer to perfection without changing its basis.
- Markets are fractal: a higher timeframe is a bigger collection of the same behaviour. Most course
  examples are 5-minute, many are daily/weekly/monthly. He trades 60-minute and daily charts with the
  same analysis as 5-minute, and uses options when holding for days to weeks.
- Very small timeframes: most traders using them will lose, mainly because there is too little time to
  think. **A 5-minute chart is a good start; avoid any chart with more than 20 bars per hour.**
- Seasonal statistics he quotes (and says are valid but **do not help structure trades**):
  - A year closes above its open 67% of the time (down 33%).
  - First 5 days of January up -> January up 76% (vs 65% for all months); first 5 days down ->
    January down 60% (vs 35% normally).
  - January up -> year up 82%, average Feb-Dec gain 8.5%; January down -> average Feb-Dec gain 1.7%,
    year down 58% (vs 33%).
  - Sell in May still holds: most gains come October to April.
  - June 26 to July 6: a rally 75% of the time; best window June 30 to July 5.
  - September is the weakest month for bonds and the S&P, only about 1% worse on average.
  - A rally tends to come around Labor Day, especially August 30 to September 5.
  - The November 5 close is above the October 26 close about 95% of the time (partly window dressing).
  - The adage that Thanksgiving belongs to the bears and Christmas to the bulls is not reliable. In election years most gains come in
    the final 12 weeks from mid-September; most of the year is usually a trading range.
  - Dogs of the Dow: a value trade, not reliable.

## Ours (interpretation, not Brooks)
- Supports running each rule on 5-, 15- and 60-minute bars as counted variants (already the plan);
  5-minute = 12 bars/hour, inside his limit. Do not add 1-minute variants.
- The seasonals are daily/weekly S&P statistics. For flat-by-close intraday code they can only act as
  a direction filter, and Brooks himself says they don't help structure trades, so HM2 is low priority.
- The statistics apply to the S&P / Dow, so only the equity ETFs (SPY, QQQ, IWM, XLK, XLF) are in
  scope; not XLE, UNG, GLD.

## Candidate rules (all untested)
- **HM2. Seasonal long-bias filter (untested; low priority).** On SPY, QQQ, IWM, XLK, XLF only, on
  trading days dated June 26-July 6, August 30-September 5, and October 26-November 5 (B windows):
  block short entries from every setup; longs unchanged. Variant HM2b: the narrow windows only
  (June 30-July 5, August 30-September 5). Measure first: mean bar-1-open to 15:55 return and the
  long vs short win rate of the bench setups inside vs outside the windows, design years only.
  Expect few days (about 25 a year), so treat any result as weak.
