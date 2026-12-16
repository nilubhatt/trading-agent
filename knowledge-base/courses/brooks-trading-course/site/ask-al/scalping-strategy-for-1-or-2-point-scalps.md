# Ask Al: Scalping strategy for 1 or 2 points

- URL: https://www.brookstradingcourse.com/ask-al/scalping-strategy-for-1-or-2-point-scalps/
- Date: May 31, 2015 (audio of May 13, 2015 and May 25, 2011)
- Citation id: "Brooks site, Ask Al: Scalping strategy for 1 or 2 points"
- Read as text on the public site, Dec 16 2026. Bar numbers refer to a chart not shown.

## Questions and Al's answers

**Q1. Why do 1-point scalps with 1-point stops lose over time?** [scalping, stops, risk, beginners]
A day may offer about 20 winning 1-point stop-entry scalps but many losers. Risking 1 point to make 1 you need about 60% winners, which is hard because after a stop entry price often pulls back 4-6 ticks without reaching the signal bar's low, so a 1-point stop is hit on trades that would have worked. Most setups are 40-60% probability; picking only the 60% ones leaves little margin.

**Q2. What makes a 2-point scalp vs 1-point, and what stop?** [scalping, targets, stops, scaling, reversals, trends]
With average-sized bars he uses a 2-point stop and focuses on trades he expects to reach 2 points; some he expects to reach 4. Scale-out: half at 2 and half at 4, or a quarter at 1, half at 2, last quarter at 4. Four-point trades are usually reversals (need an extreme). Buying the close of a strong spike had about a 60% chance of making as much as the risk (~5 points). Average day: at least five decent 2-point trades, usually a couple of 4-point trades, at least ~10 stop-entry and ~15 limit-entry scalps. "My risk is two points, my reward is two points, my probability is 60 percent." In a strong trend he shorts only below a very strong bear bar. Reversals pay most but have lower probability (he gave one about 30%). Most swing trades are 40-50% probability, so you must take nearly all of them rather than cherry-pick. 1-point scalps need a 70-80% estimate that is very hard to judge.

**Comment Q. Trail a stop beyond every trend bar?** [stops, channels, scalping]
A stop beyond the whole leg or beyond a large breakout bar is usually more profitable than beyond the latest bar. Exception: shorting a sell-the-close bear microchannel in the final 30 minutes; there exit on the first bar trading above the prior bar's high, especially if the prior bar is a bull bar closing near its high.

**Comment Q. Why are swings more profitable than 1:1 high-probability scalps for most traders?** [swing, scalping, psychology]
High-probability trades appear too suddenly to act on, or the breakout is so big the stop is far away and traders fear it. Most successful traders look for swings. (Other comments had no reply from Al.)

## Ours (interpretation, not Brooks)
- In SPY terms 2 points is about $0.20 and 4 points about $0.40 at ES ~2,000 (about 0.10% and 0.20% of price).
- The comment answer conflicts in part with X86 (per-bar trail): Brooks says a leg stop usually beats a per-bar trail, except late-day microchannels.

## Candidate rules
- 2R-equivalent with scale-out half/quarter: same as X55 (and X32c). untested.
- Stop beyond the leg rather than the latest bar: same as X10 / X70; run against X86 head to head. untested.
- Short only below a very strong bear bar in a strong bull trend: same as F41 / F55. untested.
- QB27 (untested): late microchannel exit: for a trade entered in the trade's direction during a microchannel (>= 4 bars each with a lower high, for shorts) after bar 72, exit on the first bar that trades 1 tick beyond the prior bar's high (low for longs), sooner if the prior bar is an opposite trend bar closing near its extreme.
