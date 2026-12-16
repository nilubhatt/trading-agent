# Ask Al: Brazil price action community video podcast
- URL: https://www.brookstradingcourse.com/ask-al/brazil-price-action-video-podcast/
- Date: April 27, 2020 (interview first published Jan 28, 2020; ~1:06 video with transcript)
- Citation id: "Brooks site, Ask Al: Brazil price action community video podcast"
- Read as text (transcript) on the public site, Dec 16 2026. Paraphrase below.

## Questions and Al's answers
**Q1. What made him a full-time trader; what kept him going without profit?** [psychology, other]
- Started October 1987; about 10 years to gain confidence. Trading is uncertainty ("a gray fog"); an
  institution is on the other side of every trade, so odds are close to even at every moment.

**Q2. Can an average, not fast-thinking person succeed?** [timeframes, beginners]
- Speed is not needed: pick a timeframe that gives you time to think. He trades the 5-minute chart; a
  1-minute Emini chart (~400 bars, 50–100 trades a day) is stressful.

**Q3. How do you stop a novice exiting too early?** [targets, stops, swing, orders, psychology]
- Place a stop and a target at twice the stop distance as an OCO bracket and walk away; on a 5-minute
  chart "come back in an hour or two." With a $5 stop and $10 target he expects about 40% to hit the
  target, 20–30% to hit the stop, and the rest to end near entry.

**Q4. What habits did he unlearn?** [psychology, orders]
- The logical-looking choice is often wrong (buying after a long rally). "Good fill, bad trade": an
  unusually easy fill often marks a poor trade.

**Q5. When did the "I don't care" sizing rule start?** [risk, psychology, beginners]
- Trade small enough not to care about a loss, then grow size slowly; do not start with 10–20 contracts.

**Q6–Q7. First book's impact; motivation.** [other] Wrote to help; beware anything too good to be true;
nobody has a big edge. Writes notes after each day.

**Q8. Is the method too hard?** [beginners, targets]
- Start with one or two patterns (strong bull breakout, bull flag, wedge top/bottom). Target 2 × stop:
  even right only 40% of the time it is profitable.

**Q9. Most day traders lose; is it hopeless?** [beginners, psychology] Most are hobbyists; serious
systematic traders do much better.

**Q10. Own style; demo or small real?** [beginners] Paper trade briefly, then small real size within
months; real money builds emotional control.

**Q11. Funny experiences.** [other] Day traders are liquidity providers.

## Ours (interpretation for 5-minute ETF code)
- Q3 is the clearest statement of the pure bracket (X65) and gives an outcome distribution we can check:
  for 2R brackets held 1–2 hours, measure share hitting target (~40%), stop (20–30%), neither (rest).
- Q8: 2R at 40% wins has positive expectancy before costs (0.4 × 2 − 0.6 × 1 = +0.2R).
- Q4 "good fill, bad trade" = F44.

## Candidate rules
- 2R OCO bracket, walk away 1–2 hours: same as X65 (add a time exit variant at 12–24 bars, see QA3).
- **QA3 (untested). Time-capped bracket.** Bench entries with stop + 2R target OCO; if neither is hit
  within 24 bars (2 hours; variant 12), exit at market. Report the three-way split
  (target / stop / time) against Brooks's 40 / 20–30 / rest. Basis Q3.
- Good fill, bad trade: same as F44.
