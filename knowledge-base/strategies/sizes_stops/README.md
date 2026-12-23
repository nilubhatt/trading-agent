# Bigger sizes and looser stops for the overnight hold and the QQQ pair (written Dec 23 2026, before any run)

Nil, Dec 23 2026: "when we have the full 100000 to play with why limit it and lose the gains?", "% wise it will still
be the same ratio for gain vs loss", "no.. then we need to adjust those % rules.. but one crash every 8 years or more,
will limit our gains for the rest of the time", "cool.. yes.. we need to play bigger to use our capital to make these
small gains..". This sizes two pieces already tested; it is not a new strategy and not a second try at anything that
failed. Design years 2016-2024 only. 2025-2026 are used for both pieces and are not used here. Nothing live changes:
the live pair stays at $50 risk, the 1% and 10% stops stand, and live stays flat by the close until Nil decides.

## Pieces (as already tested)

- ON: the overnight hold, SPY, QQQ and IWM, up-trend nights only, buy at 15:55, sell at the next open
  (knowledge-base/strategies/overnight_sizing). Sizes a fund: $5,000, $9,700, $15,000, $33,333 (all $100,000).
- PAIR: the QQQ pair as it trades live (knowledge-base/strategies/qqq_pair). Risk a trade: $50, $100, $200, $400.
  Larger risk = the same trades scaled up (whole shares ignored).
- Together: every ON size with every PAIR risk (16 mixes); also each alone.

## Stop sets (5)

- T, today: a day stop at 1% of the prior close's equity, counting the night's loss at the open; a total stop at 10%
  below the high-water mark.
- X: as T, but the overnight hold's night does not count toward the day stop. It still counts toward the 10% stop.
- L2: day stop 2%, total stop 15%.
- L3: day stop 3%, total stop 20%.
- N: no stops (yardstick only).

How the stops are applied on daily data: the night's result lands at the open. Where the day stop counts it and it is
already past the limit, nothing trades that day. The pair's trades then run in time order; once the day's loss reaches
the limit, the rest of that day's trades and that evening's overnight buy are skipped. A total stop ends all trading
for good; what the pieces would have made after that day is reported as the cost of the halt.

## Costs and buying power

- Costs as tested (spread and fees per share, so they grow with size). At these sizes an order is far below
  0.01% of a fund's daily volume, so price impact is left out; a stress row adds 1 basis point a side to every order.
- Buying power: the overnight hold never holds more than $100,000 (no borrowing). For the pair, the notional of each
  trade (shares x price) is reported at each risk: the share of trades above $100,000 (the locked per-trade notional
  cap, and the cash in the account) and above $400,000 (Alpaca's intraday buying power on a $100,000 margin account).
  The locked per-trade risk cap is $150, so a pair risk of $200 or $400 also needs a guardrail change.

## Room rule (fixed now)

A set of numbers is inside the room rule when, over 2016-2024: (1) the total stop is never hit; (2) the worst drop is
at most 60% of the total stop; (3) a 1987-size night (a 20% fall on everything held overnight) costs at most 60% of
the total stop. The recommendation is the inside-the-rule set with the most money a month, shown for each stop set,
with T first.

## Also reported

- For every size, stop set and mix: money a month, years up, share of green days, worst drop, worst night, worst day,
  how often each stop hit and what a halt cost afterwards; March 16 2020 and a 1987-size night in dollars.
- SPY bought and held with $100,000, same years, as the yardstick.
- Weekend and holiday holds against single nights (number, average, worst), at $5,000 a fund, 2016-2024.
- Long history (fetched at run time, not stored): how often the S&P 500 fell 3%, 5% and 10% in a day since 1950, and
  SPY, QQQ and IWM fell that much overnight since each started, and how often the up-trend rule was in on the night
  before (so the hold would have taken the fall).
- A check of the scaling Nil was told: from fresh list 1, $45,000 held made $3,924 a year with a worst drop of $4,332,
  which scales to about $725 a month and a $9,600 drop at $100,000.

## Counting

Size alone is a scale: it doesn't change a piece's Sharpe or its luck tests, so sizes are not counted as versions.
Each stop set with each structure is counted in the fresh count: 5 stop sets x 3 structures (ON alone, PAIR alone,
together) = 15 entries.
