# Lesson 22 — Risk Management (20:48)

Source: ArcisFX Swing Trading Blueprint. A talking-head session over two slides. Notes from on-screen frames only; the spoken detail was not captured.

## Content seen
Slide 1, "RISK": 1) Sizing, 2) DCA, 3) Diversity/correlation, 4) Hedging. He spent a long stretch on diversity/correlation (arrowed on screen).

Slide 2, his working notes:
- **Sizing:** 2–5:1 leverage (total exposure 2 to 5 times the account).
- **Risk/Reward:** "Ignore" — he does not use a fixed reward-to-risk ratio to pick trades.
- **DCA:** 20–25% (read as: enter in pieces, adding about 20–25% of the planned size at a time as price moves, rather than all at once).
- **Diversity/correlation:** spread across stocks, bonds, metals, commodities, crypto.
- **Hedging:** spot opposite (open the opposite position in the same instrument), a similar instrument, or options. This is how he manages a losing trade instead of a stop (see lesson 10).

## Codable intraday (for the agent)
- **Correlation cap:** don't hold several positions that are really the same bet (SPY, QQQ, IWM and XLK move together). A coded limit on total exposure per correlated group fits our risk gate.
- **Scaling in** could be tested as a strategy option, but only inside the fixed $100 total risk per trade (the stop covers the full planned size).

## Conflicts with our plan (for Nil to decide)
- **DCA / adding to a position** that moves against you conflicts with a hard $100 stop if it means averaging down.
- **Hedging instead of stops** conflicts with our hard-coded stop and flat-by-close rules (same as lesson 10).
- **2–5:1 leverage** is far more exposure than our $100-risk-per-trade sizing; our guardrails (1% daily loss, 10% drawdown) stay as they are.
- **Ignoring risk/reward** differs from our plan of ~$100 risk vs a ~$100+ target with a trailing stop.

## Not captured
- His spoken explanation of each point (no captions).
