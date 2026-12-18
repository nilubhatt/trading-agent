# Noise-band breakout from the open, SPY and QQQ (pre-registered Dec 18 2026)

Written and committed BEFORE any test. Nothing below changes after a result; a fail is final.

## Why

Candidate 2 on the senior expert's first ranked list (knowledge-base/sme/ranked.md, Dec 18). A published
intraday breakout whose trigger is the normal size of the move for that time of day (research/2026-12-14-systematic-trading-landscape.md),
echoed by Williams' volatility breakout and Crabel's range ideas. It sits out quiet and range days on its
own: no trade unless price leaves the band.

Context (Nil, Dec 16: test strategies in their context): SPY and QQQ only (spread under 1 bp), trend-day
participation, decisions only at half-hour bar closes.

Closest earlier tests and why this is a new idea, not a re-tune: the opening-range placeholder lost every
year; the 30-minute opening-range breakout scalp (S6) lost under every stop and exit; the first-candle ORB
replication was about zero net; the SPY 60-minute ORB follow was a near miss that could be luck; the
trend-day pullback rule failed because strong-day gains were wiped out on look-alike days. All of those
fired on a fixed opening range or first-bar direction with fixed targets or tight stops. Here the
threshold grows through the day with the normal move, entries are only at half-hour checks, and the exit
is a band/VWAP trail with no target.

## The rule (5-minute regular-hours bars; short is the mirror of long)

- For each bar time t: move_t(d) = |close at t / open of day d - 1|; sigma_t = mean of move_t over the
  previous 14 sessions (no trade until 14 sessions exist).
- Upper_t = max(today's open, prior close) x (1 + sigma_t); Lower_t = min(today's open, prior close) x (1 - sigma_t).
- Checks at the closes of the bars ending 10:00, 10:30, ..., 15:00. If flat and the close is above
  Upper_t: buy at the next bar's open (market order, as the engine trades live). Below Lower_t: sell short.
- Initial stop: max(Upper_t, VWAP) for longs, min(Lower_t, VWAP) for shorts, at the entry check; skip the
  entry if that is not below (above) the entry close or if its distance is under 0.05% of price.
- Exit at a later half-hour check if the close is back inside the trail level: max(Upper_t, VWAP) for longs
  (min(Lower_t, VWAP) for shorts), and the level never loosens from the last check. The resting stop
  stays at the initial stop (the engine's strategies cannot move the stop). Flat by 15:55.
- Re-entry at a later half-hour check is allowed; one position per ETF at a time. SPY and QQQ the same
  way count as one bet (the engine's Dec 16 lesson).
- Size: risk 0.05% of the account to the initial stop (Nil, Dec 18), whole shares.
- News: all regular sessions; on scheduled FOMC days no entries from 13:30 to 14:30; the engine's
  release blackout also applies. Half-days are not filtered (about 3 a year).

## Versions (2, differing only in the trail level)

| Version | Trail level and initial stop |
|---|---|
| band_vwap | the band or VWAP, whichever is tighter (as above) |
| band | the band only (Upper_t for longs, Lower_t for shorts) |

## Everything else

The live engine with settings v5 (risk gate, 1% day stop, 10% halt, sit-out rule, the five Dec 16 lessons,
$50,000 notional cap, fill buffer, spread, fees, stop slippage). Trades per day: the code's hard cap of 30
in the test, as in the trend-repeat test. One fresh $100,000 account a year; design years 2016-2024 only.

## Pass rules (each version on its own; all must hold)

1. Net profit after all costs over 2016-2024.
2. Made money in at least 70% of the 9 years.
3. No single year makes more than half of the total net profit.
4. Beat random entries in at least 95% of 200 draws (same number of trades, a random SPY or QQQ design
   day, a random half-hour check 10:00-15:00, a random way, same hold, same notional, same costs).
5. PBO across the 2 versions (daily P&L) under 0.2.
6. Deflated Sharpe at least 0.95, counting every trial in research/patterns/trials.jsonl.
7. Random-walk gate: on a random walk with jumping daily volatility it must NOT beat random 95%.

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper only on Nil's
signature. A fail is final: no re-tuning; a new idea needs a new page.

## Result (Dec 18 2026, run 50226784513): FAILED, final

The strongest near miss so far, but it failed three pass rules. band_vwap made $11,886 on 1,597 trades
over 2016-2024 (35% wins, $92 average win vs $39 average loss), band $10,945. Both beat random entries in
100% of draws and stayed honest on the random walk (lost there, beat random 28-39%). They failed on years
up (6/9, needs 7), deflated Sharpe (0.53 and 0.42, needs 0.95) and PBO (0.29, needs under 0.2). QQQ made
almost all of it ($10.5-11.5k); SPY about $430. No single year was more than 31% of the profit.
Full report: knowledge-base/research/patterns/noise-band-v1-2026-12-18.md. The rule stays off; no
re-tuning. A QQQ-only version would be chosen after seeing this result, so it would need its own new page
and would carry every trial so far in its deflated Sharpe.
