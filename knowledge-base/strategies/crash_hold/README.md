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

## Result (Dec 23 2026, run 51380972131); report knowledge-base/research/patterns/crash-hold-2026-12-23.md

Fresh count now 14 (old count on record 3,552). 89 bad-night cases while the hold was in (2016-2024); only a handful
are crash-size, and the trend check kept the hold out of March 2020.
- Selling at the open: -$6,838 on the 89 bad nights. CR1 (hold to 15:55): -$6,972, worse; failed. CR2 (half back or
  stop): -$6,703, so it passed the written checks, but by $135 over nine years (about $15 a year, $1.50 a case):
  too small to matter. Exits: 41 half back, 26 stopped, 22 at 15:55.
- Every bad morning, 2016-2024: half the fall came back by 15:55 on 51-61%; all of it on 23-28%; it kept falling to
  15:55 on 46-52%, the same as ordinary mornings.
- ~~One split known at the time stood out: price at 10:00 above the open -> open to 15:55 +0.5 to +0.7%; below -> -0.4
  to -0.9%.~~ CORRECTED Dec 23 (recheck, knowledge-base/research/patterns/crash-hold-recheck-2026-12-23.md): those were
  measured from the open, so the head start to 10:00 was built in. Measured from the 10:00 price, mornings above the open
  at 10:00 went nowhere after it (-0.01 to -0.07%, rose about half the time); mornings below kept sliding (-0.17 to
  -0.46%, fell 56-67%). On the 89 held bad nights: 54 above (-0.10% after 10:00), 35 below (-0.40%, fell 66%). Keeping
  the hold when above at 10:00 gains nothing, so the 10:00 check is not worth a test; selling at the open stays.
  Up-trend and fall size gave no consistent answer.
- Long history (daily, before 2016): in 2000-02 bad mornings rose to the close (+1.2 to +2.4%); in 2008 mixed (SPY
  -0.3%, kept falling 57%). S&P 500 days down 5% or more since 1970: the next day was up 15 of 21 times, but Oct 16
  1987 was followed by -20.5%, and Nov 5 2008 by -5.0% and -10.5% over five days.
