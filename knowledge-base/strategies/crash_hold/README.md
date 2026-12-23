# When to keep holding after a bad overnight fall (written Dec 23 2026, before any run)

Nil, Dec 23 2026, on the overnight sizing report: "The crash always recover we should know when to keep holding it..
if you run it you will see it bounces back .. even if it is a dead cat bounce.. you can minimize the loss to a great
extent". History only: no live change, no change to the flat-by-close guardrail, no deploy. 2025-2026 stay locked
(his message is not read as the yes for that run).

## Base

The overnight hold at $5,000 a fund (knowledge-base/strategies/overnight_sizing), SPY, QQQ, IWM, rule unchanged: in at
the 15:55 open on up-trend sessions, normally out at the next session's first open. Design years 2016-2024.

**A bad night** (known at the open): the fund opens below its prior close by at least its gap95, the 95th percentile
of its absolute opening gaps over the previous 250 sessions (today's gap not included).

## Two versions (counted in the fresh trial count; nothing else is tried)

- **CR1, hold to the close after a bad night:** on a bad night, sell at the 15:55 open that day instead of the first
  open. Every other night unchanged.
- **CR2, wait for half the fall back, with a stop:** on a bad night, sell when price gets back half of the night's
  fall (target = open + half of prior close minus open), or if it falls a further gap95 below the open (stop), or at
  the 15:55 open, whichever comes first. If a 5-minute bar touches both, the stop counts first. Stop fills at the stop
  price, or the bar's open if it opened through it.

Each is run alone and beside the QQQ pair as it trades live: 4 counted trials (CR1, CR2, PAIR+CR1, PAIR+CR2).

## Pass conditions (fixed now)

A version helps only if all hold, against selling at the open (the base):
1. On the bad nights themselves, it loses less after costs, summed over all cases.
2. With the QQQ pair: the worst drop is no worse, days over 1% of the account are no more, the 10% stop is never hit.
3. The extra hold on bad mornings beats the same extra hold (open to 15:55, or the CR2 exits) on ordinary mornings
   by at least the gap between them, so it isn't just the market's usual daytime drift. Reported, and the case count
   stated; with under 30 bad-night cases a version is called "too few cases to trust" whatever the result.

## Also reported, not counted

- On every morning (held or not), for each fund: bad mornings against ordinary ones (|gap| under gap95): open to
  10:30, open to 15:55, how often half and all of the fall came back by 15:55 and how soon, and how often it kept
  falling (15:55 below the open; the next day's close below the open).
- Things known at the time that might separate "keep holding" from "get out", one split each: still in an up-trend
  at the prior close; fall between one and two gap95 vs over two; price at 10:00 above or below the open (known only
  at 10:00). Information only, not a rule.
- The ten worst bad-night cases with their dates, by each exit.
- **Long-history check (separate, not design):** free daily history before 2016 (SPY from 1993, QQQ from 1999, IWM from
  2000, and the S&P 500 index for 1987), fetched at run time and not stored. Daily bars only show the open and the
  close, so only CR1 can be checked there: open to close on bad mornings vs ordinary ones, with 2000-02, 2008 and
  1987 shown apart. If the data can't be fetched, the report says so.
