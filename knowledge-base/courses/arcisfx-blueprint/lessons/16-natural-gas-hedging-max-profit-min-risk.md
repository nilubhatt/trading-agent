# Lesson 16 — Natural Gas Hedging Strategy: Max Profit / Min Risk (14:49)

Source: ArcisFX Swing Trading Blueprint. Chart-only walkthrough of NYMEX natural gas futures (NG1!) on the 4H chart, early 2023. No slides, no captions. Notes from on-screen frames only, so the commentary is missing.

## What the chart shows
- Long-term context: natural gas fell from ~7.50 to ~2.00 between late 2022 and spring 2023, under all four MAs (green, red, black, purple), with a red supply zone around 3.40–3.70.
- **Long at 2.10** (green arrow): a reversal from the bottom of a green demand zone (about 2.05–2.20) after a sharp sell-off, with the fast (green) MA turning up.
- **Short / hedge at 2.95** (red arrow): a spike into resistance (~3.00 band) above the MAs that reversed at once.
- Then a falling channel (two red trend lines) brought price back down to the 2.10–2.20 demand zone, where it was consolidating at the end of the video.
- Demand/S-R bands are drawn as wide green rectangles at roughly 2.05–2.20, 2.32–2.42, 2.55–2.70 and 2.95–3.05.

## The trade logic (inferred from the chart, since the speech isn't captured)
- Buy at demand zones after a capitulation-style drop; when price reaches the next major resistance zone, hedge or take profit with a short; manage with the falling channel; repeat at the zone below.
- This is the lesson 10 "hedge, then lift the hedge" idea applied to natural gas.

## Codable intraday (for the agent)
- Zone-to-zone trading in a range (buy the lower zone, sell the upper zone) is the same range/mean-reversion idea as lesson 11, and is codable for UNG on 15m/1H bars using previous swing-high/low clusters as zones.
- Falling channel break as a trend change trigger.

## Swing / multi-day content (flag for Nil)
- The moves shown (2.10 → 2.95) took about two weeks on a 4H chart, with a hedge held across them. Swing only; the hedge conflicts with our hard stop.

## Not captured
- All spoken commentary (no captions, chart-only video).
