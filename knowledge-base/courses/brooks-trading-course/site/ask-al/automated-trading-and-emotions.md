# Ask Al: Automated trading and emotions

- URL: https://www.brookstradingcourse.com/ask-al/automated-trading-and-emotions/
- Date: June 7, 2015 (trading-room Q&A, May 6, 2015)
- Citation id: "Brooks site, Ask Al: Automated trading and emotions"
- Read as text on the public site, Dec 16 2026 (transcript of a 3:55 audio).

## Questions and Al's answers

**Q1. What about automated trading for retail traders who struggle with emotions?** [indicators, psychology, beginners, other]
"I think traders using automated trading are going to lose." After 10,000+ hours testing ideas, including automation, he kept finding exceptions and overriding the system (a bear bar bigger than it should be, a signal bar small relative to the last three bear bars). He knows no one making money long term with it except math-heavy HFT firms and hedge funds. Markets change; HFT algorithms run a few days to a week before changing; a system may look good only in one period. One huge win can make a system look good, and removing it can make it a loser; or two huge wins in 15 trades carry the system; if the system misses the day with the big win, only losers remain. His answer is to work on emotions instead. Related section: nobody is targeting you; trade small with low expectations for months or years; increase size only once consistently profitable ("Eat what you kill").

## Ours (interpretation, not Brooks)
- Brooks is explicitly against what this project does. His concrete objections are testable: dependence on a few outsized winners, period-specific results, and missed days.

## Candidate rules
- QB26 (untested, robustness check not a trade rule): for every setup report expectancy with the 1 and 2 largest winners removed, and with each calendar month dropped in turn; reject setups whose sign flips.
