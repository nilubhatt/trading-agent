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

## Result (Dec 23 2026, run 51445611725; report knowledge-base/research/patterns/sizes-stops-2026-12-23.md)

Fresh count now 35 (old count on record 3,567). Sized on the same years it is judged on, so it flatters.
- Inside the room rule with today's stops: hold $9,700 a fund + pair $200 risk, $696 a month, worst drop -$4,555,
  9/9 years. The pair at $200 needs the locked $150 per-trade risk cap raised, and 13% of its trades are above the
  $100,000 per-trade notional cap. Hold $9,700 + pair $100 (inside today's caps): $452 a month, worst drop -$2,646, 9/9.
- The room rule's 1987 line (20% on everything held) is what binds the hold. The trend check was off before both
  10% S&P days since 1950 (1987-10-19, 2020-03-16), before 24 of the 29 days that fell 5% or more, and before every
  5%-plus overnight fall in SPY (7, since 1993) and QQQ (10, since 1999); IWM 1 of 7.
- Near $1,100 a month: hold $33,333 a fund + pair $200: $1,182 (today's stops; 15 day-stop days) to $1,202 (night not
  counted), worst drop about -$8,700 to -$9,000 (close to the 10% stop), worst night -$3,294. Hold $15,000 + pair $400:
  $1,297 with a 3% / 20% stop, worst drop -$9,940.
- The pair at $400 with today's stops hit the 10% stop in Feb 2017; what followed would have made $108,112.
- Costs: one extra basis point a side cuts hold $33,333 alone from $694 to $408 a month, and hold $9,700 + pair $100
  from $452 to $277. The edge per trade is thin, so fills decide it.
- Weekend and holiday holds at $5,000 a fund, per fund and night: 2016-2024 single 3,437 avg $2.81 worst -$171;
  weekend 777 avg $2.95 worst -$257; holiday 166 avg -$2.27 worst -$208. 2025-2026 (same trades as the one run,
  vault-overnight-hold-weekends-2026-12-23.json): single 743 avg $2.33 worst -$131; weekend 172 avg $5.99 worst
  -$165; holiday 40 avg -$2.02 worst -$89.
- Scaling check: $45,000 held -> about $727 a month and a -$9,626 drop at $100,000; tested at $33,333 a fund:
  $714 a month, -$9,514. The figure Nil was told is right.
