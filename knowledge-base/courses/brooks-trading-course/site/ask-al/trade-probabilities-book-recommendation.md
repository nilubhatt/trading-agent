# Ask Al: Book recommendation trade probabilities
- URL: https://www.brookstradingcourse.com/ask-al/trade-probabilities-book-recommendation/
- Date: September 4, 2016 (trading room of July 17, 2015; 7:55 audio with transcript)
- Citation id: "Brooks site, Ask Al: Book recommendation trade probabilities"
- Read as text (transcript) on the public site, Dec 16 2026. Paraphrase below. **High value: his simple
  probability framework.**

## Questions and Al's answers
**Q1. Which book teaches trade probabilities and management?** [risk, targets, breakouts, channels, trading-ranges, measured-moves, scaling, orders, beginners]
- He writes rather than reads; his three books aim to cover it. (Admin note: elsewhere he recommended
  *Reminiscences of a Stock Operator*.)
- Simplified market cycle: in a breakout phase, about a 60% chance of a measured move based on the
  breakout. In a fairly tight channel up, the math favours buys only; in a broad channel, both ways. In a
  channel or range, second entries make 60% setups easy to find (second-entry buy at the bottom or sell
  at the top). When unclear, assume 40% and aim for 2 × risk, or raise probability with wider stops and
  scaling in (which raises risk).
- Targets: when probability is high, reward = risk (initial or actual, actual as the minimum); when
  unclear or nervous, assume low probability; any trade should aim for at least 2 × actual risk.
- He thinks in 60% (strong breakout) or 40% (confused) terms, not 80–90%.
- 90% example: price touches your profit-taking limit 1 tick short of filling; holding for that tick while
  risking 7–8 ticks to the stop is "insanity" unless you are 90% sure; otherwise exit at market. Most
  limits get touched several times before filling.

## Ours (interpretation for 5-minute ETF code)
- Gives a target policy by context: breakout phase → measured move (60%); second entries in channels or
  ranges → 1 × risk (60%); unclear → 2R (40%). This is X80c plus X12 for P1.
- The touched-but-not-filled case matters for our fill model (a limit fills only if traded 1 tick
  through): code the exit Brooks describes rather than leave the trade open.

## Candidate rules
- Target by probability (1 × AR on second entries, 2 × AR otherwise): same as X80c.
- Breakout phase → measured move: same as X12 on P1 entries.
- **QA20 (untested; exit mechanics).** If a bar trades to within 1 cent of the target without
  filling under our fill rule (high = target or target − $0.01 for a long), exit at market at that bar's
  close (variant: next bar's open). Report vs holding. Basis Q1 ("insanity" to hold for a tick).
