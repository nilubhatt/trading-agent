# New ETFs stay on paper until their strategy works

Nil's rule, Dec 13 2026, in his words:

> "It's good that you have shortlisted it to eight. Maybe over time we can add a couple more but
> whenever we add a new one, we'll always paper trade till we get our strategy right before adding
> it to actual trade later."

## How it applies

- Today everything is paper (Alpaca paper account, $100k). The code refuses any non-paper Alpaca URL.
- When an ETF is added to `src/trading_agent/universe.py`, it starts on paper only, with its own
  strategy judged against buy-and-hold of that ETF, like the first eight.
- Even after real-money trading exists for other ETFs, a new one stays on paper until Nil decides
  its strategy is right. Neither the nightly review nor any agent may move an ETF to real money;
  that decision is Nil's alone.
- Each ETF gets its own strategy built on what drives it (Nil, Dec 13: "we have to build different
  strategies for different ETFs"). See `instruments/` and `premarket/` for the drivers we track.
