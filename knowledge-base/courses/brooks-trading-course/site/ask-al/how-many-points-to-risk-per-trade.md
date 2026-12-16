# Ask Al #113: How many points to risk per trade?
- URL: https://www.brookstradingcourse.com/ask-al/how-many-points-to-risk-per-trade/
- Date: May 29, 2021 (trading room Q&A of May 19, 2021; 7:06 video with full transcript)
- Citation id: "Brooks site, Ask Al: How many points to risk per trade?"
- Read as text (transcript) on the public site, Dec 16 2026. Paraphrase below; Emini context.

## Questions and Al's answers
**Q1. Beyond 1% account risk, how many Emini points should I risk per trade?** [stops, risk, swing, scaling, beginners, psychology]
- Al: no fixed point number. Base stops on price action ("Base your stops upon lows"): buy above a
  bar, exit below that bar (his chart examples: buy above bar 1 exit below 1; above 3 below 3; above 9
  stop below 10). In his example the stop was never hit and the move ran about 30 points.
- He would not have bought above bar 1 (many bull bars, but far below the moving average). After buying
  above bar 5 he did not exit below 5; he would exit below last week's low or after a couple of big bear
  bars closing on their lows. Buying with no stop or a huge stop is hard to do.
- If you buy above 3 and get stopped, then buy above 10 and keep getting stopped, the market is probably
  in a bear trend and the trade is not worth taking.
- "Walmart trade": enter, place stop, walk away; returning hours later the market is often higher and
  recovers earlier losses. Do not rush the open; a bar can turn out to be 20 points tall after you
  entered full size; 1–3 Micros would have been better.
- Summary advice: trade a quarter of the size that feels small until consistently profitable; cut bad
  trades; swing rather than scalp 2 points; reward at least 2 × risk; hold an hour or two and expect at
  least two legs; raise size only after months of steady growth. He scaled in above bars 5, 9 and maybe
  15. "If you get stopped out, just take the next trade."

## Ours (interpretation for 5-minute ETF code)
- Supports the shared default: stop 1 tick beyond the signal bar, 2R target, ≥ 2 legs expected.
- His wider "real" stop (last week's low, or two big bear bars on their lows) maps to X1 as an exit
  rather than a fixed stop; we keep the $100 initial-risk sizing on the signal-bar stop.
- Repeated stop-outs on one side are evidence the trend is the other way: codeable as a side lockout.
- Scale-ins above later bull signal bars must stay pre-budgeted (rules.md section 1).

## Candidate rules
- **QA1 (untested). Side lockout after two failed attempts.** Per ETF per day: after 2 stopped-out
  trades in the same direction (stop hit, not target or time), block further entries that way for the
  rest of the day. Run on the bench (B4, B8, B12, B21). Basis Q1 ("probably in a bear trend").
- Exit after two big opposite bars closing on their extremes: same as X1.
- Hold-and-walk-away bracket: same as X65.
