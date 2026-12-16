# Ask Al: Missing swing trades, measured moves, trading spikes
- URL: https://www.brookstradingcourse.com/ask-al/missing-swing-trades-measured-moves-spikes/
- Date: December 11, 2016 (trading room Q&A of April 5, 2016; videos with full transcript)
- Citation id: "Brooks site, Ask Al: Missing swing trades, measured moves, trading spikes"
- Read as text (transcript) on the public site, Dec 16 2026. Paraphrase below.

## Questions and Al's answers
**Q1. I did not sell bars 48–58 because of support at the left-side range bottom; advice?** [channels, trading-ranges, scalping, swing, risk]
- Fine to skip: a strong reversal ("Down big, up big"), a bear channel with lower highs but a higher low
  already in. A bear-channel swing short had a weak trader's equation (big risk, small reward). Bars
  54–55 were a possible exhaustive sell climax / measuring gap. If trading it, small trades with a stop
  above a pullback bar when the pullback is only 1–3 bars. "a scalper's market"; generally swings pay more.

**Q2. I only see measured moves after the gap is in; best entry, or too late?** [measured-moves, trading-ranges, trends, breakouts, scalping, orders]
- Never too late for a swing, but the first reversal will not go far. On a trading-range day assume
  every gap will close (his examples all closed); trades: buy/sell the closes of the breakout bars the
  other way (buy the 53 and 60 closes, sell the 34 and 15 closes, buy the 7 close), wide stops, quick
  decisions.
- On TR days he mostly uses limits and scalps 1 point, sometimes 2. If a breakout looks reasonably strong
  he takes 2 points and waits; only if it becomes a strong trend does he swing part. Until then he
  assumes every big breakout will fail.
- On strong trend days it is never too late; a strong breakout likely gives another measured move based
  on the breakout's height.

**Q3. How do you trade big spikes?** [breakouts, orders, scalping, scaling, timeframes]
- Usually enters with the spike immediately; often exits at breakeven. Follow-through after each spike:
  "probably more", "But not a lot more."
- If 2–3 minutes into the move he uses a 1-minute chart limit: in a bull breakout a buy limit below the
  prior bar's low; in a bear breakout a sell limit at the prior bar's high. Prefers a wide stop of 4–5
  points, scaling in, quick decisions; exits near his average price if a reversal looks too strong and
  re-enters a bar or two later. Takes years and thousands of trades.

## Ours (interpretation for 5-minute ETF code)
- Q2 splits behaviour by day type: on TR days fade breakout-bar closes and expect gaps to close; on trend
  days project the breakout height (X12). This is F51/F55 territory; the fade itself is new for non-late
  bars (B61 only fades late climax bars).
- Q3's limit-in-a-spike entry is B80 on 5-minute bars (we have no 1-minute data).

## Candidate rules
- Breakout-height measured move on trend days: same as X12.
- Limit buy below the prior bar's low in a spike: same as B80.
- **QA14 (untested). TR-day breakout-bar close fade.** Only when the day is classified TR so far (P4, or
  TR open M30, or TR daily F20). A good trend bar ≥ 1.5 × R20 (O) closing beyond the 20-bar extreme →
  enter against it at its close. Stop: its close + its body (B "wide stops"; placement O). Target: the
  breakout point (the gap closes, B), variant 1R. Max 2 a day (O). Basis Q2. Variant of B61 for TR days;
  conflicts in spirit with B12/B41 on those days (already gated by F20/F51).
