# Trading psychology and the importance of happiness

- URL: https://www.brookstradingcourse.com/how-to-trade-manual/trading-psychology/
- Published: May 10, 2020 (metadata: last modified May 23, 2022). Author: Al Brooks.
- Citation id: **Brooks site, How To Trade Manual: Trading psychology and the importance of happiness**
- Read as text on the public site (free chapter), Dec 16 2026.
- Status: read

## Brooks
- Psychology here means behaviour you can change. To trade for decades you must enjoy it; pushing to
  your limits may pay short term but won't last. Find a style that suits you rather than copying a TV
  trader; it often takes years to accept your comfort zone.
- High-probability trades win often but pay little relative to risk; large-reward trades lose most of
  the time but, managed well with reward ≥ **2x** risk, make money even while losing **60%** of trades.
- Trade an "I don't care" size, then **50-75% smaller** (same advice as the position-size chapter).
- **Most traders, especially beginners, should only swing trade**: a target at least **twice** the
  potential loss. About **90%** of trades have a probability between **40% and 60%**, so ≥ 2x reward is
  mathematically sound. **Major Trend Reversals** are a good place to start.
- **Emini example:** 2-point stop, 4-point target: about **40%** of trades make 4+ points, about
  **40%** lose 2 points, the other **20%** are small wins and losses that roughly offset → positive
  Trader's Equation.
- **Don't manage a swing as a scalp.** EURUSD example: short what looks like a strong top planning a **100-pip**
  target with a **20-pip** stop, but always take **10 pips**: over time this loses.
- A typical swing setup succeeds about **40%** of the time; risking 10 to make 10 on it loses. A scalp
  (reward about equal to risk) needs about **60% or more**. At any moment a long or short swing rarely has
  less than a 40% chance. **Only scalp when the probability is 60% or higher.**
- Most traders cannot sustain 60%+, so they should swing everything. Some experienced scalpers win
  more than **90%**, usually by scaling in and out. Beginners who scale in usually scale into the wrong
  trades (adding to a "pullback" that is really a reversal), and losses grow far beyond plan.
- Higher probability always costs something: more risk or less reward.
- Good is good enough: consistent singles, not home runs.

## Ours (interpretation, not Brooks)
- Matches the default 2R target and the plan to treat 1R variants as gated by cost and win-rate
  checks (#7, #15). His break-even arithmetic: at 2R a win rate just over 33% breaks even before costs;
  he expects about 40% plus scratches.
- His rule against turning a swing into a scalp argues against discretionary early profit-taking. In code this is
  the pure bracket exit X65 compared with exits that cut winners early (X75, X85).
- His 40/40/20 split gives a concrete check on every 2R rule (also noted under stop-orders).
- His warning on scaling in supports conflict 7's pre-budgeted-only rule.

## Candidate rules (all untested)
- **Swing default 2R: same as rules.md section 1 order mechanics.**
- **Scalp only at ≥ 60%: same as the #7 / #15 gates** on 1R variants (B40, B42, B85, B90, HM8b). Make
  the gate explicit: a 1R variant is run only if its host setup's measured P(+1R before -1R) is ≥ 60%
  after costs on design years.
- **Never take profit early on a swing: same as X65** (pure bracket).
- Major Trend Reversal as a starting setup: **same as B5.**
