# Morning market bias and multi-day trends

Nil, Dec 13 2026:

> "we should start scanning market news and market data across the world, especially the markets
> that have strong correlation to the U.S. but open before (like Europe or Japan...), way before the
> market opens. Look at the pre-market data too so that we know which way it is going to open"

> "For UNG, for example, we need to look at the natural gas draws, number of wells closed, things
> like that. UNG normally follows a trend: if it is on an upward trend, it stays on an upward trend
> for a few days and then goes down. Then we can short it... You can make a lot of money on LNG,
> gold, and the commodity ETFs so we have to build different strategies for different ETFs."

## What the code does (`premarket.py`, `trend.py`)

- Runs at **04:00, 08:00 and 09:15 US Eastern** on trading days (Japan and Hong Kong have closed by
  04:00; Europe is mid-session at 08:00; 09:15 is the last look before the open).
- Inputs: US pre-market gaps and volume for our 8 ETFs (Alpaca SIP); overseas indices (Nikkei,
  Hang Seng, DAX, FTSE, CAC) and US index futures (free Stooq data); Alpaca headlines; the dollar
  (UUP) and Treasuries (IEF) as gold drivers; EIA natural gas storage numbers when a free EIA key is
  stored; the calendar of FOMC, CPI and jobs days plus the weekly EIA gas storage (Thursday 10:30),
  EIA oil (Wednesday 10:30) and Baker Hughes rig count (Friday 13:00).
- Output: a note per group (direction, expected volatility, events) in `premarket/<day>.md`, a
  section in the evening email, and a daily score of how well it called the open and the day.
- It is an input only. It never trades and never changes the risk gate. It can only make the
  engine pickier: on a high-impact event day for a group, the sit-out bar rises by
  `bias.event_extra_pace` (default +0.10); where `bias.trend_filter` is on (commodities by
  default), entries against a clear multi-day trend are skipped.
- Trend rule: up when the 3-day EMA of closes is above the 8-day EMA and the close is above the
  close 3 sessions ago; down is the mirror. We still trade intraday only and are flat by the close.
  Holding a trend overnight is Nil's decision and is not built.
- Headlines are third-party text, shown as information. Nothing in them is ever an instruction.
- The bias settings are human-only (sign-params), like the sit-out settings.

## Overnight holds: tested as a shadow (Nil: "Test both")

> "There cannot be just one strategy, but an overnight hold for anything, not only LNG. We have to be
> very sure that it's news-driven, sentiment-driven... cold weather always pushes LNG up. Storage
> report: if there is a surplus it always pushes it down... There is no one solution for it"

- Real paper orders stay intraday and flat by the close (the hard rule) until Nil decides.
- `shadow_overnight.py` simulates, each evening on real SIP bars and with NO orders, holding any of
  the 8 ETFs overnight in the trend's direction, but only on days the morning bias rates it high
  conviction: morning direction and multi-day trend agree, an outside driver agrees, and the move is
  news-driven (3+ headlines) or a driver moved hard. Its own limits: $100 risk per position with the
  overnight gap allowance counted inside it, trailing stop, 1% daily loss and 10% drawdown stops.
- UNG drivers: 14-day heating-demand forecast for gas-heavy cities (free Open-Meteo forecast; a
  colder revision pushes up) and EIA storage vs a year ago (a surplus pushes down). Storage surprise
  vs the analyst consensus needs a paid source; not used.
- The evening email shows intraday and overnight side by side.

## Several strategies per ETF

Each strategy declares the conditions it is built for (`regimes`: trend, range or any). Every day the
engine labels each ETF a trend day or a range day from the multi-day trend and only takes signals
from strategies built for that day. Real strategies from the courses and books will use this.

## Judging it

The review sees the bias track record and may only lean on it once the record shows it helps.
