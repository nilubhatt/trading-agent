# Our own patterns: stage 1, chart only (written down before the scan)

Started Dec 14 2026 on Nil's ask: build our own strategies from our 12 years of data. Nil's order (Dec 14): **chart-only patterns first** (Al Brooks: price already reflects the news), on 5-minute bars as the main timeframe with 15-minute and hourly as comparisons; **stage 2** (news, events and filings layered on) only if chart-only fails.

This page was committed BEFORE the scan saw any prices, so the rules below can't have been picked to fit the results.

## Data and the locked vault
- Alpaca SIP 5-minute bars, regular hours, split-adjusted, 2016 onward, the 8 ETFs.
- **Vault:** every bar from 2025-01-01 on is locked (code: `research/vault.py`). The scan refuses vault days; the GitHub job only downloads 2016-2024. A candidate gets exactly ONE run on the vault, logged in `vault-runs.jsonl`; a second run is refused.
- Design years 2016-2024, split into two halves (2016-2020, 2021-2024).

## What each rule does
Each rule looks at one ETF-day and either says nothing or gives a direction, an entry bar and an exit bar (at the latest the 15:55 bar, flat by close). It only uses bars that have finished before the entry. A test checks this by scrambling every later bar and confirming the decision doesn't change.

Whether to follow or fade the signal is decided on the design years, and counted as a separate trial.

Every rule also runs a second time with Fed days, CPI days and jobs days removed ("-nomacro"), the simple event filter Nil allowed in stage 1.

## When a rule counts as a candidate (all must hold)
- at least 100 trades;
- false-discovery q at most 0.05 (Benjamini-Hochberg over EVERY trial ever logged in `trials.jsonl`, so later tests make earlier ones harder to pass);
- at least 2.0 basis points per trade after paying the spread both ways;
- same sign in both halves, each with |t| of at least 1.0;
- same sign in at least two thirds of years with 10+ trades.

A candidate then has to become a real strategy and pass the full ladder on the design years (walk-forward, beat 95% of random entries, deflated Sharpe, PBO, replays), then ONE vault run. Passing ideas go to the shadow lane (no orders); paper trading only after Nil says yes and signs.

## The 34 stage-1 rules (68 with the event-filter versions)
| id | rule | source |
|---|---|---|
| C01a | Overnight plus first half hour direction, traded 15:30 to the close | Gao, Han, Li, Zhou 2018 (market intraday momentum) |
| C01b | First half hour direction (from the open), traded 15:30 to the close | Gao et al. 2018 variant |
| C02_5 | Opening range = first 5-min bar; first 5-min close beyond it, before 14:00 | Crabel 1990, opening range breakout |
| C03_5 | Gap of 0.25 ATR or more and the first 5-min bar closes the gap's way: go with the gap | gap and go |
| C04s_5 | Small gap (0.1-0.5 ATR): gap's way, entered after the first 5-min bar | gap fill vs continuation |
| C04l_5 | Large gap (0.5 ATR or more): gap's way, entered after the first 5-min bar | gap fill vs continuation |
| C06_5 | First 5-min close beyond the prior day's high or low, before 14:00 | prior-day levels (course: support and resistance) |
| C02_15 | Opening range = first 15-min bar; first 15-min close beyond it, before 14:00 | Crabel 1990, opening range breakout |
| C03_15 | Gap of 0.25 ATR or more and the first 15-min bar closes the gap's way: go with the gap | gap and go |
| C04s_15 | Small gap (0.1-0.5 ATR): gap's way, entered after the first 15-min bar | gap fill vs continuation |
| C04l_15 | Large gap (0.5 ATR or more): gap's way, entered after the first 15-min bar | gap fill vs continuation |
| C06_15 | First 15-min close beyond the prior day's high or low, before 14:00 | prior-day levels (course: support and resistance) |
| C02_60 | Opening range = first 60-min bar; first 60-min close beyond it, before 14:00 | Crabel 1990, opening range breakout |
| C03_60 | Gap of 0.25 ATR or more and the first 60-min bar closes the gap's way: go with the gap | gap and go |
| C04s_60 | Small gap (0.1-0.5 ATR): gap's way, entered after the first 60-min bar | gap fill vs continuation |
| C04l_60 | Large gap (0.5 ATR or more): gap's way, entered after the first 60-min bar | gap fill vs continuation |
| C06_60 | First 60-min close beyond the prior day's high or low, before 14:00 | prior-day levels (course: support and resistance) |
| C07_5 | Three 5-min bars in a row the same colour before noon | short-term momentum |
| C08p_5 | VWAP trend at 10:30, then a 5-min pullback to VWAP that holds, before 14:30 | VWAP pullback |
| C15_5 | Breakout of the prior day's extreme on 5-min bars that closes back inside within two bars | Al Brooks, failed breakouts |
| C07_15 | Three 15-min bars in a row the same colour before noon | short-term momentum |
| C08p_15 | VWAP trend at 10:30, then a 15-min pullback to VWAP that holds, before 14:30 | VWAP pullback |
| C15_15 | Breakout of the prior day's extreme on 15-min bars that closes back inside within two bars | Al Brooks, failed breakouts |
| C05_60 | Trend day: first hour range 0.5 ATR or more and closing in its top or bottom quarter | Crabel / trend-day studies |
| C05_30 | Trend day early: first 30 min range 0.35 ATR or more and closing in its top or bottom quarter | Crabel / trend-day studies |
| C08 | Price and VWAP both trending at 10:30 | VWAP trend |
| C09 | Narrow-range day (smallest of 7) then a 30-min opening range breakout | Crabel 1990, NR7 |
| C10a | Move from the open of 0.5-1 ATR by 14:00: its way to the close | late-day trend |
| C10b | Move from the open of 1 ATR or more by 14:00: its way to the close | late-day trend |
| C11 | Prior day closed in its top or bottom tenth on a wide range: that way, open to close | next-day continuation |
| C12 | Morning direction (open to noon), traded 12:00 to 14:00 | lunch reversal |
| C13 | Direction from the open at 15:00, traded to the close | last-hour drift |
| C14 | Inside day, then the first 15-min close beyond the prior day's high or low | inside-day breakout |
| C16 | Opening drive: first 30 min moves 0.3 ATR or more and closes near its extreme | opening drive |

## Event tags (used as a filter now, studied in stage 2)
Scheduled and knowable ahead: FOMC (14:00 ET), unscheduled Fed moves, CPI and jobs (08:30), EIA gas storage (Thu 10:30), Baker Hughes (Fri 13:00), monthly options expiry, quad witching, month start and end, the day after the Fed. Fetched in GitHub from the Fed, BLS and SEC: big-company earnings (8-K item 2.02) timed to the session the news first reaches, and company-insider buying from Form 4 (counted only from the day after filing). Files land in `events/`.

## Files
- `trials.jsonl`: every test, never deleted.
- `scan-<date>.md`: results of each scan.
- `vault-runs.jsonl`: the one vault run per candidate.

## Al Brooks rules (added Dec 14, before their scan)
The 9 rules in `knowledge-base/courses/brooks-trading-course/rules.md`, coded in `research/brooks.py` as 18 versions (B1, B1b, B2, B3, B4, B4hl, B4ll, B4b, B5, B6e, B6u, B6d, B6x, B7, B7b, B8, B9a, B9b), each on 5, 15 and 60-minute bars and in two forms: scan form (`s`, enter on the next bar, hold to 15:55) and full form (`f`, Brooks's stop entry 1 cent beyond the signal bar, stop beyond its other end, 2x target, early exit on an opposite signal, flat at 15:55). 108 tests per ETF, no event-filter copies. Full-form days with several trades count as one result; only the "follow" way counts for full form. Swing strength k = 2 only (k = 3 left for later, so it isn't counted). Big bar 2.0 x average range only (1.5 not run). Every Brooks test joins the same trial log, so the luck check now covers the earlier 544 tests too.

Our rules close to his: C14 and C09 (inside-day and narrow-range breakouts) vs B7; C07 and C16 (three bars, opening drive) vs B8; C15 is already his failed breakout of the prior day's extreme.

## Al Brooks on the open (added Dec 14, written before measuring or scanning)

Source: his "trading the open" videos, notes in knowledge-base/courses/brooks-trading-course/videos/.
Code: src/trading_agent/research/brooks_open.py. Design years 2016-2024 only; the vault is not read.

First we measure his figures as facts (GitHub Actions "pattern research", action `open`; report
`brooks-open-facts-<date>.md`), each beside the same figure on a random walk with the same bars,
because some of these hold by arithmetic alone:
- the day's high or low is already in by bar 1 / 7 / 12 / 15 / 18 / 30 (his 20/50/70/80/90/90+%);
- a strong first 30 minutes later trades back to the open (his "about half reverse");
- about 1 day in 5 trends from the open;
- after 11:00 a break of the first 18 bars' range: the other end holds (his 90%), and a move the size
  of that range is reached (his target);
- a failed 18-bar breakout followed by a break of the other side does not come back (his 90%);
- on a strong bull or bear day the tail was made in the first 90 minutes.

Definitions (ours): strong first 30 minutes = range at least 0.3 x 14-day ATR and the 6th bar closing
in the outer quarter; trend from the open = open in the outer 10% of the day's range and close in the
opposite 25%; a breakout is the first bar from 11:00 to 15:00 trading 1 cent beyond the 18-bar range.

Then the rules drawn from them, each a counted trial in trials.jsonl (5-minute bars only; scan form =
enter at the next bar's open and hold to 15:55; full form = his stop entry, stop and target, flat by
15:55, stops fill 1 cent worse):
- O1: break of the 18-bar range, its way (full: stop at the other end, target a measured move).
- O2: 18-bar breakout fails and the other side breaks, that way (full: stop beyond the day's extreme
  so far, measured-move target).
- O3: fade a strong first 30 minutes from 10:00 (full: stop beyond the 30-minute extreme, target the
  day's open). Overlaps our C16.
- O4: three strong trend bars in a row in the first 30 minutes, their way (full: stop beyond the day's
  extreme so far, 2x target). His bar counting: 3-5 big bull bars means not a bear trend day.
- O5: after four bull (bear) days in a row, buy (sell) at 10:00 when the first 30 minutes closed below
  (above) the day's open. Scan form only.
Same bar as the other stage-1 rules: at least 100 trades, Benjamini-Hochberg q <= 0.05 over every
trial, at least 2 bps net of the spread, both halves and 2 in 3 years the same sign.


## Dec 16 2026: how the loop works now
- Every rule must show no edge on a pure random walk (ladder check `no_edge_on_random_walk`), and
  fills at or past their own stop are no trade (the climax-range review found the old engine scored
  them as wins).
- Rules are tested in context (knowledge-base/rules/strategies-in-context.md, Nil's direction): a
  context card written before the test, context knowable before the trade, all checks on the
  in-context trades, every context tried counted as a trial, and the selector's mix tested as one.
- Independent reviewers run before the locked years, not after.

## Dec 17 2026: choppy-day sit-out filter
- Nil's rule: sit out wild, choppy days unless the day is going one way. Plan and pass rules written
  before any result: chop-filter-plan.md; results chop-filter-<date>.md (action `chop`).
- Result Dec 17: failed (whole account +$2,326 over 9 years, beat random 91% < 95%, PBO 0.88).
  The 10:30 one-way label did not predict the rest of the day. Filter stays off; details in
  rules/sit-out-choppy-days.md.
