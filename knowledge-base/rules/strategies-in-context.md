# Rule: test strategies in their context, not for all times (Nil, Dec 16 2026)

Nil's words: "there won't be any one strategy that works all the time.. it will always be a mix of
strategy that work on different instruments at different times.. If we try to keep on a holy grail
that will work all the time, we will never find it. We will have to match it with the context of the
time, the instrument, the news, all of that together. Keep in mind, when we are testing our
strategies, it cannot be in a vacuum and expect it to be successful all the time. That is not how
actual trading works."

## What this means for research
1. **Every rule gets a context card before it is tested.** Written in the rule's README and in the
   trial log before any result is seen:
   - instruments it is meant for;
   - market regime (from the regime selector's definitions: multi-day trend up/down, range; daily
     volatility high/normal/low from past sessions);
   - news and event conditions (calendar events such as FOMC, CPI, jobs, EIA days; news build-up
     counts; earnings season; big overnight gaps);
   - time of day it may trade.
2. **Context must be knowable before the trade.** Only information available before the entry
   (prior sessions, the morning bias, the event calendar, news counted up to that moment). Nothing
   computed from the same day's later bars or from results.
3. **Judge a rule only where it is meant to trade.** All the checks (walk-forward years, beat random
   entries, deflated Sharpe, overfitting PBO, no edge on a random walk, the one locked-years run) run
   on the trades its context switches on. What it does outside its context is reported, not required.
   Being switched off most days is fine (Nil's sit-out rule).
4. **No hunting for lucky pockets.** Context options come from a fixed menu, set before the test.
   Every context tried counts as a separate trial in the multiple-testing correction. A context
   spotted by looking at results is a new idea: it is written down and tested only on data not used
   to find it.
5. **Enough evidence.** A context must give at least about 100 trades over at least 5 of the 9
   design years, or it is too thin to judge.
6. **The mix is tested too.** The regime selector's combination of in-context strategies is tested as
   one portfolio on the same days, and that combination is what goes to the locked years and then
   to paper.

## Kept from before
- Design on 2016-2024; the locked years are run once per idea.
- Independent reviewers before the locked years (lesson of the climax-range review).
- Paper first, 50 trades compared with the expected ranges, real money only on Nil's word.
