# Lesson 27 — Widow Maker Natural Gas, Chapter 6 Pre-Record (42:58)

Source: ArcisFX Swing Trading Blueprint, from his natural gas course ("Widow Maker" — natural gas's nickname). He reads Module 6 of the course PDF (page 52), then shows the sites he uses and natural gas charts (spring 2025). Notes from on-screen frames only.

## Module 6: a step-by-step process to open and close a natural gas trade
1. **Check COT:** positioning, extreme positions, the forward "ribbon" (futures curve, including contango and backwardation), comparison to the 5-year average, and where price sits in the **$2.00–$5.00 range**. Source: barchart.com (COT table by group: commercials, producers, swap dealers, managed money, other reportables; plus a seasonal chart comparing the current contract to the average of the prior 5 years).
2. **Check weather and seasonality.** Source: natgasweather.com (temperature maps and weekly EIA storage draw estimates vs the 5-year average).
3. **Check news, politics and economics.** Source: myfxbook calendar.
4. **Check longer-term charts for trend and relative price** ($2–5 range). Source: TradingView.
5. **Check the day of the week.** ("Calendar!" — e.g. Thursday's EIA storage report, Monday gaps after weekend weather changes.)
6. **Look at technicals on the 4H, daily and weekly charts to start trading. Implement the trading system plus risk management and hedging.**

## Charts seen
- Natural gas daily (Jan–Apr 2025): a spike to ~4.9 in March, then a fall through the 20/50 MAs toward the 100/200; falling channel lines; supply zones (red boxes) from MSBs above; buy/sell arrow markers from an indicator.
- He searches TradingView for an "MSB-OB" indicator — a public indicator that marks market structure breaks and order blocks automatically. That fits the OB/MSB method from lesson 18.
- Natural gas daily with coloured horizontal bands (price ranges, likely his $ zones within the $2–5 range) and a falling trend line from the March high; price testing a support zone near 3.4 above the 200 MA.
- natgasweather posts on X: EIA storage expectations (e.g. a draw of about 50 Bcf) vs the 5-year average.

## Codable intraday (for UNG)
- **Event filter:** no new UNG trades in the window around the Thursday EIA storage release (10:30 ET); be aware of Monday gaps.
- **Context, not triggers:** COT, curve and weather inform a daily bias (long/short/neutral) that the agent can take as a manual or nightly input; entries still come from intraday technical rules.
- **Price-range awareness:** natural gas near the top of its multi-year range ($4–5) leans short/mean-revert; near the bottom ($2) leans long. A daily bias input, not an intraday rule.
- **MSB/OB detection** can be coded (swing high/low break → mark the last opposite candle as the zone → enter on the retest).
- UNG tracking/contango drift (lesson 11) is another reason not to hold UNG overnight; flat-by-close fits.

## Swing / multi-day content (flag for Nil)
- COT, 5-year average, seasonality and weather are multi-week views. 4H/daily/weekly technicals and hedging are part of his process; both conflict with our intraday, hard-stop plan.

## Not captured
- Speech; the rest of the module beyond step 6.
