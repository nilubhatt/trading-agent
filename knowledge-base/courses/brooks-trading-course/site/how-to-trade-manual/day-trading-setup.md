# My day trading setup

- URL: https://www.brookstradingcourse.com/how-to-trade-manual/day-trading-setup/
- Published: December 20, 2020 (metadata: last modified July 27, 2022). Author: Al Brooks.
- Citation id: **Brooks site, How To Trade Manual: My day trading setup**
- Read as text on the public site (free chapter), Dec 16 2026. Chart images (green/red entry rectangles)
  were not seen.
- Status: read

## Brooks
- One 13-inch laptop with charts and a broker platform is enough. Printing a day's 5-minute chart shows
  many trades; with experience, potential trades appear on nearly every bar.
- He watches one 5-minute E-mini S&P chart about 99% of the day (also trades Forex, bonds, crude,
  natural gas, stocks, options).
- **Two 20-bar EMAs on the 5-minute chart:** solid = 20-bar EMA of the 5-minute chart; dashed = 20-bar
  EMA of the **60-minute** chart drawn on the 5-minute chart. A 15-minute EMA is sometimes plotted but
  adds little and clutters.
- Chart type (time, tick, volume) matters little; all record the same trades.
- **Time as well as price:** in a bear trend, a brief up-drift is usually a bear flag that resumes down.
  A bear flag can grow into a bull breakout; **the first 5 to 10 bars of a bull trend are often weak
  and still look like part of the bear flag.** Bulls can "own" many bars (time) before price breaks out.
- The 20-bar EMA is used because the market often treats it as support/resistance.
- Avoid charts with more than **20 bars per hour**; 5-minute is a good start. He sees about **50 trades
  a day** on the day-session 5-minute Emini and wants no more.
- Prefers day-session charts over 24-hour ones because his trend lines are more accurate without
  overnight dead time (a 2 a.m. hour takes the same width as a day hour).
- Futures: trade the front month; roll about a week before expiry; continuous charts for charting.
- **His TradeStation code (described):** both projected EMAs use length 20 and the standard factor
  2/(Length+1).
  - 15-minute EMA on the 5-minute chart: seeded with a 60-bar average (at CurrentBar = 60); updated
    only on 5-minute bars ending on a 15-minute boundary; other bars show a projected value.
  - 60-minute EMA: seeded with a 240-bar average (at CurrentBar = 240); updated on hourly boundaries
    computed as (time - 30)/100 having no fraction, plus at time 1315. (His clock is Pacific: hourly
    bars end at :30, and 13:15 PT was the Emini day close.)
- Daily/weekly/monthly: 50-, 100-, 150-, 200-bar SMAs, rarely used for decisions.
- Same techniques on all markets and timeframes (fractal).
- There are reasonable stop entries on many bars, shown from an **"Always In"** view (a trader who wants
  to be in, or nearly in, the market at all times). Individuals should not trade every bar. Match entry
  and exit methods to the market-cycle phase and to your personality.

## Ours (interpretation, not Brooks)
- **Implementation note for the 60-minute EMA (F1 and section 1):** for ETFs the session is 09:30-16:00
  ET, so hourly boundaries are the 5-minute bars ending 10:30, 11:30, 12:30, 13:30, 14:30, 15:30 ET plus
  the 16:00 close (his 1315 PT special case maps to the session close; our last partial hour is 15:30-
  16:00). Between updates, project: EMA_proj = prev60EMA + alpha x (current close - prev60EMA), alpha =
  2/21 (our reading of "projected value"; O). Seed from history, not a 240-bar SMA, since we carry the
  EMA across days (rules.md section 1). Same for the 15-minute EMA (boundaries every 15 minutes).
- His point that the first 5-10 bars of a bull trend still look like the bear flag is a caution on early reversal
  entries; rules.md already covers it via measurement #9 (first reversal fails) and second-entry rules.
- His figure of about 50 trades a day is for the Emini with Emini costs; on ETFs, measurement #7 decides how many
  small trades can clear costs. Our max-trades-per-day caps stay.
- The Always-In view gives HM8.

## Candidate rules (all untested)
- 60-minute EMA level: **same as F1** (and used as a level in HM1, HM3).
- Early-reversal caution: **same as measurement #9 / B90** (second entry); no new rule.
- **HM8. Always-In with-trend stop entries (untested).** Always-In direction (O): long from the close of a
  bull P1 series (rules.md) until a bear P1 series closes, and the mirror. While Always-In long, in bars
  2-66: buy stop 1 tick above each good bull signal bar; stop 1 tick below it; target 2R (B default);
  opposite-signal exit and 15:55. One open position at a time, max 3 entries a day per ETF (O). Mirror
  for Always-In short. Variant HM8b: decent signal bars (F65 definition) allowed, 1R target, gated by #7.
  Overlaps: B20 re-entries (opening form), B8 (pullback form). Report against the 2R baseline of random
  entries in the same direction.
