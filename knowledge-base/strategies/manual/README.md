# manual: Nil's own orders from the trading desk

- **Source:** Nil, on the trading desk web app (docs/DESK.md). Asked for on Dec 14 2026: buy or sell
  at a price, exit at a price or condition, hold or close the agent's trades, all on paper.
- **Entry:** a desk order for one of our 8 ETFs: now (dropped if the runner sees it more than
  3 minutes later), or when the price trades at or above / at or below Nil's level. Checked by the
  minute runner and by a quick pass the desk asks for when an order is placed.
- **Initial stop:** the order's stop, or `stop_atr_mult` ATRs from the price (default 1.5).
- **Size:** the engine's, as for every strategy (the ETF's risk budget). Nil's "max shares" can only
  make a trade smaller, never bigger.
- **Exits:** the engine's breakeven and trailing stop, the end-of-day flatten, plus Nil's own
  take-profit or "exit when" level, or his "close now". A **hold** keeps an agent trade open when its
  strategy says the setup is gone or its profit target is hit; stops, guardrails and the end-of-day
  close still apply.
- **Filters skipped:** the sit-out (movement) and trend filters, because those are the agent's
  judgement and these are Nil's. Every hard limit still applies: the risk gate, $ risk per trade, the
  1% daily stop, the 10% drawdown halt, position and trade caps, no new entries late in the day, and
  the pause switch.
- **Turned on:** only by Nil, per group (`sign-params --enable groups.<group>.strategies.manual`).
  The nightly review cannot turn it on or tune it into trading. Closes, exit levels and holds work
  without it, because exits are always allowed.
- **Review:** every manual trade and close is logged as a manual override (data/overrides/) for the
  Discipline check and the evening report. Judge desk trades on their own live results; do not
  learn agent rules from them without Nil agreeing.
