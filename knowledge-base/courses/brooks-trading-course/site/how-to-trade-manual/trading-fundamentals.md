# The folly of trading fundamentals

- URL: https://www.brookstradingcourse.com/how-to-trade-manual/trading-fundamentals/
- Published: May 17, 2020 (metadata: last modified May 17, 2022). Author: Al Brooks.
- Citation id: **Brooks site, How To Trade Manual: The folly of trading fundamentals**
- Read as text on the public site (free chapter), Dec 16 2026. Example charts were not seen.
- Status: read

## Brooks
- Fundamentals help investors holding for months. For trades of a few days or less they add no
  edge; almost every profitable short-term trader trades price action, knowingly or not. He is out of
  most trades within 15 minutes to an hour, so fundamentals are useless to him.
- Fundamentals drive direction over months to years, and affect relative price more than absolute
  price (his JPM / P/E example); psychology moves the market more than fundamentals (he cites Shiller).
- Horizons: a day trader exits within minutes to a few hours; a daily-chart trader within a day to
  about a week; an investor holds months to years.
- News can move a market for a few days, but nearly all moves shorter than a week are price action:
  the market races to support or resistance, then breaks out or reverses. The chart shows whether the
  news was taken as bullish or bearish.
- Markets are usually balanced; except for **roughly 10% of the time** when there is a strong
  breakout, bulls and bears are evenly matched, so even the best traders' edge is small.
- Institutions usually know the fundamentals first, so they are priced in; trading on a pundit's view
  means entering late.
- His 2012 TV example: the traders talked fundamentals but actually took with-trend trades, usually
  at support or resistance, mostly pullback entries, with reward about **twice the risk**. He says to
  take trades with at least twice the reward as risk.
- Indicator divergences are like fundamentals: strong trends make endless divergences, so they
  should not drive reversal trades on their own. Act only when price action supports the trade.

## Ours (interpretation, not Brooks)
- Confirms the project choice of no fundamental or news inputs. The research's `-nomacro` copies
  (excluding Fed/CPI/jobs days) stay a robustness check, not a signal.
- His point that moves under a week race to support or resistance supports level-based targets (HM3) and level
  filters (HM1).
- The TV-trader template (with trend, pullback, at a level, 2R) is already in rules.md as pullback
  setups with the 2R default.

## Candidate rules (all untested)
- No new rule. The with-trend pullback-at-a-level trade is **same as B50** (first EMA test, the EMA
  as the level) and **same as B99** (pullback to the breakout point); target **2R default**.
- Divergence point: no indicator inputs are planned, so nothing to code.
