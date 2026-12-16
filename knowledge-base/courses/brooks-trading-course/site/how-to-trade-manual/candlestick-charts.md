# Price action and candlestick charts

- URL: https://www.brookstradingcourse.com/how-to-trade-manual/candlestick-charts/
- Published: April 23, 2020 (page metadata: last modified May 18, 2022). Author: Al Brooks.
- Citation id: **Brooks site, How To Trade Manual: Price action and candlestick charts**
- Read as text on the public site (free chapter), Dec 16 2026. Chart images, if any, not seen.
- Status: read (complete article, not members-only)

## Brooks
- He defines price action as broadly as possible: any move, up or down, on any chart of any market.
- The smallest move is one tick (a pip in Forex).
- Why price ticks up: there are not enough sellers at the current price to fill the buy orders, so
  price has to rise to find sellers. A down tick is the mirror (not enough buyers).
- As a day trader he only asks one thing: will price go far enough up for a profitable long, or far
  enough down for a profitable short? He works from assumptions that fit what the chart shows and
  drops them when price contradicts them.
- He has watched the 5-minute chart for 99% of every day for over 30 years; he also trades 60-minute,
  daily, weekly and monthly charts (higher timeframes mostly with options), with the same methods.
- Named candle patterns: TV professionals largely ignore them, and often buy at the bottom of a strong
  bear candle and sell at the top of a strong bull one. If the patterns worked as advertised,
  institutions would stop taking the other side and they would stop working. Institutions control
  the market, so he judges most candle-pattern writing to be nonsense.
- **A setup has two parts, a signal and context; without both, no trade.** Context = the bars to the
  left support the trade (e.g. a confluence of support or resistance). A perfect candle pattern in
  the middle of a tight trading range will consistently lose.

## Ours (interpretation, not Brooks)
- For code, "signal" = a good signal bar (rules.md section 1) and "context" = a measurable reason
  from the bars to the left. Most B setups already carry context (wedge, double bottom, opening
  range). This chapter argues that a bare signal bar with no level nearby should not be traded.
- His "middle of a tight trading range" maps to the TTR definition in rules.md (F81 already blocks
  stop entries while a TTR is on).
- "Confluence of support or resistance" is not quantified here; the level list in HM1 is our choice,
  built from the levels Brooks names elsewhere (EMA, 60-minute EMA, prior-day high/low, opening range;
  OBR, POO in rules.md).
- Nothing here is specific to Emini vs ETF; the tick-level reasoning applies to our 1-cent tick.

## Candidate rules (all untested)
- **TTR block: same as F81.** No stop or close entries while a tight trading range is on.
- **HM1. Level-confluence filter (untested).** Applies to reversal setups (B1, B4, B13, B21, B53, HM6)
  as an on/off filter variant.
  - Keep a signal only if the signal bar's far extreme (low for a buy, high for a sell) is within
    0.5 x R20 (O) of at least one level: the 5-minute 20-bar EMA; the 60-minute 20-bar EMA projected
    onto 5-minute bars; the prior regular-session high, low or close; today's 09:30 open;
    Range(1..18) high or low (from bar 19 on); a confirmed k = 2 swing high/low within the last 60
    bars (O).
  - Variant HM1b: require two different levels within 0.5 x R20 of each other and of the signal
    extreme ("confluence").
  - Entry, stop and target unchanged from the host setup.
  - Overlaps: F1 (60-minute EMA only), measurement #19 (every day tests something), B9 (pattern
    confluence, not level confluence).
