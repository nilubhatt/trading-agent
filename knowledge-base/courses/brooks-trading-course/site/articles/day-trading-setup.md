# My Day Trading Setup (How to Trade manual)

- URL: https://www.brookstradingcourse.com/how-to-trade-manual/day-trading-setup/
- Date: December 20, 2020. Author: Al Brooks. Section: How to Trade manual.
- Citation id: **Brooks site, article: My Day Trading Setup**
- Read: as text on the public site, Dec 16 2026, with the WebFetch tool (a digest of the page; numbers
  and indicator settings kept as given). Four chart images were not seen; their captions were read.
- Status: read.

## Brooks (our paraphrase)
- Equipment: one 13-inch laptop with charts and one or two brokers' platforms is enough. Main chart:
  **5-minute**, usually the Emini (he also trades Forex, bond futures, crude, natural gas, stocks,
  options); sometimes 60-minute, daily, weekly, monthly. A second laptop runs his trading room with
  15- and 60-minute thumbnails. Chart type (time, tick, volume) matters little.
- **Time can matter as much as price.** In a bear trend, a few bars of drift up are a bear flag expected
  to resume down. A bear flag can keep rising and break out into a bull trend, but the first **5–10** bars
  of that bull move are often weak and more likely still part of the bear flag; early on, bear
  resumption is more likely than reversal. The bull trend is confirmed only by a strong upside breakout.
- **EMAs**: a 20-bar EMA on intraday charts; on the 5-minute chart he also plots the **20-bar EMA of the
  60-minute chart**, because the market often treats both as support and resistance. A 15-minute EMA adds
  little and clutters. Avoid cluttered charts.
- Very small time frames lose most traders money (too little time to think). Start with the 5-minute
  chart and avoid any chart with more than **20 bars per hour**.
- **Day session vs 24-hour**: personal preference; he prefers the day session because it reflects stock
  market activity and trend lines drawn on it are more accurate (overnight hours are long tight ranges
  that take as much screen space as day hours). He sees about **50** trades a day on the day-session
  5-minute chart.
- Futures: trade the front month; roll about a week before expiration (day traders switch the day after
  rollover day). He charts continuous contracts (back-adjusted at each roll) and trades the front month.
- TradeStation code he supplies for higher-time-frame EMAs on a 5-minute chart (EMA factor 2 / (L + 1),
  L = 20): the **15-minute** EMA is seeded with a 60-bar average and updated only on 15-minute boundaries;
  the **60-minute** EMA is seeded with a 240-bar average and updated only on hourly boundaries (his
  clock is Pacific time: every x:30, plus 13:15, the Emini day-session close), with a provisional value
  in between.
  He also offers a bar-count indicator.
- Daily, weekly, monthly charts: 50-, 100-, 150-, 200-bar simple moving averages; they often act as
  support and resistance but he rarely uses them for decisions.
- Markets are fractal: without labels you cannot tell a 5-minute from a monthly chart, so trade all time
  frames the same way.
- There is usually a profitable long and a profitable short at nearly every moment (institutions trade
  all day). Many more logical entries exist than candlestick sites suggest; his chart shows "reasonable
  stop entries" from an always-in view (green buys, red sells). Not every bar is an entry; understand the
  market cycle, pick an approach that suits you, stay in your comfort zone.

## Ours
- Supports our design: 5-minute regular-session bars (12 an hour, within his 20-an-hour limit), a
  20-bar EMA, and the 60-minute EMA used in rules.md F1.
- **Implementation note for F1**: his 60-minute EMA on 5-minute bars changes value only at each hourly
  boundary, with a provisional value between. rules.md says "60-minute EMA projected onto 5-minute
  bars" without saying which; adopt his form (last completed 60-minute bar's EMA, plus a provisional
  in-progress value as a variant) so the test matches what he watched. His x:30 Pacific boundaries are
  10:30, 11:30, ... ET, i.e. hours counted from the 09:30 open, which suits our ETF session; use those
  (the clock-hour form would be a separate variant, O).
- His point about time (the first 5–10 bars out of a bear flag are still the flag) is the low 2 /
  bear-flag logic of A12.
- Not applicable: futures rolls; 24-hour charts (our data is regular session only).

## Candidate rules (untested)
None new. Related: **F1** (60-minute EMA level; see the implementation note), **A12** (low 2 bear flag:
weak early bull bars inside a bear flag are sold).
