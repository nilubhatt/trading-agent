# Ask Al: Full trading room Q&A session
- URL: https://www.brookstradingcourse.com/ask-al/full-trading-room-qa-session/
- Date: September 29, 2019 (closing questions of Sep 3, 2019; 15:36 video with transcript)
- Citation id: "Brooks site, Ask Al: Full trading room Q&A session"
- Read as text (transcript) on the public site, Dec 16 2026. Some price levels in the transcript are
  garbled; paraphrase below.

## Questions and Al's answers
**Q1. Were you criticised for day trading as a career?** [other] Day traders and HFTs are liquidity
providers; without them volume would be about 70% lower and spreads wider (Emini spread usually 1 tick).

**Q2. What is a small account?** [risk, beginners, scalping]
- Under $3,000–5,000 is hard. Then: micro Emini, 4-point trades, e.g. buy one micro when the market is
  4–5 points below the open, stop 10 points below, hold for the return (to the open).
- Risk 1–2% per trade; accounts ≤ $10,000 may need 3% at times. If a trade needs more than 3% (his
  example: $500 on $10,000 = 5%), the account is too small for it; size down to micros.

**Q3. What are your rules to "trade stupid"?** [reversals, opening, targets, stops, psychology, orders]
- Turn the brain off: take the trade with an appropriate, even far, stop and wait. Example: after a move
  down, once the market breaks above a bull micro channel, buy at market with the stop below the low of
  the day and a limit to exit at the day's open. Reward about equal to risk, win probability about 60%.
- Do not hop timeframes or markets (one chart has 81 bars yet 50 possible scalps); judge each trade by
  risk, reward and probability. If you micromanage, use an OCO stop + target and step away 30–60 minutes.

**Q4. If short at the bar-21 close, how to manage it; how to trade a triangle?** [stops, trading-ranges, scaling, opening]
- After a decent bull bar against the short, use either a tight stop (1 tick above it; about a 4-point
  loss) or a wide stop (above the high of the day, betting on a range and selling more higher); "the
  worst choice" is a skunk stop in between. With the wide plan, exit the pair between the two sells or
  at breakeven on the first and a profit on the second.
- A triangle is a trading range: buy low, sell high, scalp with stops or limits; want good signal bars
  for stop entries, and after a strong leg prefer a second signal. 10:00–11:00 often traps traders and
  runs stops.

**Q5. In a triangle, do you avoid stop entries?** [orders, trading-ranges, trends]
- No, but on trading-range days he mostly uses limits (buy below, sell above) and fades closes; on trend
  days stop entries, market or close entries. On a day with reversals every 2–3 bars, overlapping bars
  and big tails, he would buy the close at the bottom and sell the close at the top instead.

## Ours (interpretation for 5-minute ETF code)
- Q3 gives a complete, codeable trade with a stated probability (≈ 60% at reward ≈ risk). It targets the
  day's open, which is not in rules.md as a long-side setup (B31 fades back to the open from above).
- Q4 is the skunk-stop teaching: test tight (signal bar) vs wide (day extreme) stops head to head, but
  never an in-between stop. rules.md conflict #1 already pits signal-bar vs swing-extreme stops.
- Q5 confirms F32 (order type by day type) and F85-style caution 10:00–11:00.
- Q2: 1R-equivalent micro scalps (4 points) are an Emini sizing fact; ETF cost check (#7) governs.

## Candidate rules
- **QA4 (untested). Below-the-open reversal to the open.** Bars 7–48 (O). Price ≥ 1.0 × R20 (O) below
  the day's open; a bull micro channel forms (≥ 3 consecutive bars each with a higher low, O) and a bar
  closes above the prior bar's high. Buy at that close. Stop 1 tick below the low of the day. Target the
  09:30 open. Take only if (open − entry) / (entry − stop) is 0.8–1.5 (O). Brooks's estimate ≈ 60%.
  Mirror for shorts above the open. Basis Q3 (and Q2's "buy below the open"). Overlaps B31 (mirror,
  TR-daily only), B13.
- Tight vs wide stop, never in between: same as conflict #1 / X10 vs default (see skunk-stops.md).
- Limits on TR days, stops on trend days: same as F32.
