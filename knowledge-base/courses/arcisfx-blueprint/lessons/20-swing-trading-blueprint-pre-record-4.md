# Lesson 20 — Swing Trading Blueprint Pre-Record 4, 2nd Session (19:31)

Source: ArcisFX Swing Trading Blueprint. Continues the "Full Script: Video 2" PDF (sections III.5 chart patterns and III.6 BOPB), with EURUSD daily 2019–20, natural gas 4H (Pepperstone, Sept 2024), USDZAR daily, and Investopedia pattern pages. Notes from on-screen frames only.

## III.5 Chart patterns (summary, see lesson 7 for detail)
- **Rising wedge** → likely downward reversal; **falling wedge** → upward reversal. Both are consolidations that predict a breakout.
- **Megaphone (expanding):** higher highs and lower lows; increasing volatility; breakouts from it are often strong and directional.
- **Ascending/descending triangles:** continuation patterns (bullish/bearish breakout).
- **Head and shoulders:** three peaks, higher middle; neckline break = trend reversal. Investopedia's inverse H&S image notes **volume rising as price breaks the neckline**.
- Examples:
  - EURUSD daily 2019: long falling wedge, broken upward in 2020 into a big rally.
  - **Natural gas 4H:** megaphone at the top of a rally; he draws the expected path — reject at the upper line (~2.75), fall to the lower line (~2.42), a weak bounce, then break down.
  - USDZAR daily: a rising channel broken downward, with a retest of the broken channel line from below, then continuation lower.

## III.6 The BOPB rule (Breakout of Pattern + PullBack)
- **Breakout:** price breaks a key level (support, resistance or a trend line), signalling a new move.
- **Pullback:** after the breakout, price often returns to the breakout level before continuing.
- **Key takeaway: wait for the pullback to the breakout level** — a safer entry with better risk management.
- Homework: find and trade three BOPB setups; study ones where the pullback didn't lead to continuation.

## Codable intraday (for the agent)
- **BOPB is the single most codable entry in the course:**
  1. Define a level (prior day high/low, opening range high/low, trend line, pattern boundary).
  2. Breakout = a 5m close beyond the level (optionally with a volume spike).
  3. Wait for price to return within X ticks/ATR of the level within N bars and hold (no close back through).
  4. Enter in the breakout direction; stop just beyond the level on the other side (size so risk ≈ $100); trail once ahead.
  - Fails/invalidates if price closes back through the level (that becomes a false-breakout fade signal, lesson 7).
- Megaphone top as a warning of reversal for UNG.

## Swing / multi-day content (flag for Nil)
- Daily/4H examples; the rule itself is timeframe-neutral. No conflict.

## Not captured
- Spoken commentary.
