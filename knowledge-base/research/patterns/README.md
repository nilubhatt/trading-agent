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
