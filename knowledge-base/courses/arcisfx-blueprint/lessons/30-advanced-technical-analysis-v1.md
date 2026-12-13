# Lesson 30 — Advanced Technical Analysis V1 (26:03)

Source: ArcisFX Swing Trading Blueprint. Same video as lesson 2 (same length, GBPUSD); this pass sampled it more closely. A full top-down analysis of one market, GBPUSD (Sept 2024), going weekly → daily → 4H → 1H. Notes from on-screen frames only. This is the clearest worked example of his multi-timeframe process.

## The top-down walk (what he drew)
1. **Weekly:** Fibonacci retracement drawn from the 2021 high (~1.42) to the 2022 low (~1.04). Price has climbed back through 38.2% and 50% and is working through the 61.8% band (~1.27–1.30). The MAs have flattened and turned up (20/50 crossing above 100/200) — a long-term base.
2. **Daily:** Fibonacci from the Jul 2023 high to the Oct 2023 low; price retraced to the 78.6% area in April 2024 (green band), held a rising trend line from the Oct 2023 low, then broke out above the range high. Two rising trend lines (from Oct 2023 and Apr 2024 lows). MAs fanned in bullish order (20 > 50 > 100 > 200).
3. **4H:** a rising channel; price stretched to the top of the channel and pulled back. Coloured horizontal bands mark the Fib zones from the daily.
4. **1H:** the short-term picture: an MSB (structure break down) after the late-August high, leaving two **red supply zones (order blocks)** above at ~1.316–1.322; price is below them and below the 20/50 — a short-term pullback inside the bigger uptrend.
5. **4H again with oscillators:** an earlier MSB up (mid-August) left a **green demand zone** at ~1.285–1.288 (the old breakout level), plus older demand lower down. **RSI** and **Stochastic** panels: Stochastic at oversold (~17), RSI near 45 — the pullback is getting stretched.

Plan implied by the drawings: the higher timeframes are bullish; wait for the pullback to reach the 4H demand zone / prior breakout level (a BOPB) with oscillators oversold, then look for a long trigger; the 1H supply zones are the first hurdles/targets.

## Codable intraday (for the agent)
- **Top-down filter in code:** daily trend (MA order + price vs 20/50) sets direction; 60-min structure (latest MSB direction) confirms; 5-min order block / BOPB retest gives the entry; Stochastic/RSI oversold (for longs) adds confirmation.
- **Fibonacci retracement of the day's impulse** (e.g. the morning move) with entries at 50–61.8% when the higher timeframe agrees.
- **Supply/demand zones from MSBs** as targets and stop locations: stop just beyond the zone, target the opposite zone.

## Swing / multi-day content (flag for Nil)
- Weekly/daily Fibs and channels; holding until the 4H/daily plays out takes days.

## Not captured
- Speech, his exact entry/stop for this example.
