# Candidate rules and measurements from the daily reports

**Status: every rule here is untested. Nothing has been run on price data.** Written Dec 16 2026 from
the 30 reports in [reports-index.md](reports-index.md) (Nov 2 to Dec 15, 2026). Citations are report
dates ("Brooks site, daily report <date>"); the reports are by Brad Wolff in Al Brooks's method.

**Conventions.** Shared definitions (bars 1–78, 20-bar EMA, R20, good signal bar, strong run, stop
entries 1 tick beyond the signal bar, 2R target, flat 15:55, $100 risk) are those of
[../../rules.md](../../rules.md) section 1. "(S)" = the report says it; "(O)" = our number or choice,
fixed before any test, each variant a counted trial. Bull side shown; mirror unless stated. Where a rule
is a setup already in rules.md it says "same as Bxx" and is **not** a new trial; only the differences
(if any) would be.

## Rules

**D1. Range-day switch after a climactic prior day (filter).** Untested. Basis: after a climactic day,
"probably a 75% chance" of a range of at least 2 hours starting before the end of hour 2 (S, Nov 3);
climactic sell-offs lead to ranges and bounces (S, Nov 17, Nov 19, Nov 20, Nov 25).
Rule: yesterday was climactic = close in the outer 15% of its range (O) and range ≥ 1.5 × its 20-day
median (O), or ≥ 1 climax breakout bar (rules.md CBB) in its last 24 bars (O). Then today, bars 1–24:
block with-trend stop-entry breakouts (B12, B20, B41) and cap all targets at 1R or the range midpoint
(O); allow range fades (B13, B40). Off at the first strong run (rules.md) that closes beyond the range so
far by ≥ 1.0 × R20 (O). Gated by DM1. Overlaps: F51 (same action, intraday trigger), F32, F20. Trials 2
(on / off, with and without the strong-run release).

**D2. Failed rally into the EMA on a gap-down open (short).** Untested. Basis: gap-down days whose first
rally reached the moving average and failed (S, Nov 10 bars 6–7 trapped bulls; Nov 24 rally to bar 7 at
the average, then down to bar 20; Dec 10). Counter-example: Nov 12 (stalled at the average, then a second
leg up).
Rule: gap down (G3: open below the prior close and below the EMA). In bars 2–12 (O) price rallies to
within 0.25 × R20 (O) of the EMA without a close above it; then a good bear signal bar → sell stop 1
tick below it. Stop: 1 tick above the rally high (X10). Target: the day's low so far; variant 2R (O).
One a day per ETF (O). Overlaps: B4b (double-top bear flag below the EMA), F14 (the long-side skip),
B21 (opening climax reversal at the EMA). Close to B4b but needs no double top. Trials 2.

**D3. Gap-up sell-off to the EMA, opening reversal up (long).** Untested. Basis: a big gap up whose bars
1–2 sold to the moving average was a test of support, followed by an opening reversal up at bar 3 (S,
Nov 23); counter-example Nov 13 (gap up, sold from bar 1 into a bear trend from the open).
Rule: gap up with open ≥ 0.5 × daily ATR(20) above the prior close (O). Bars 1–6 sell off to within
0.25 × R20 (O) of the EMA, or of the prior close, whichever is higher (O); a good bull signal bar there →
buy stop. Stop: below the sell-off low (X10). Target: the day's open; variant 2R (O). Skip if ≥ 3 of bars
1–3 are good bear bars closing in their bottom third (O; the Nov 13 shape). Overlaps: B30 (flag at the
EMA on gap days, but B30 needs a rally first), B21. Trials 2.

**D4. Strong breakout → buy the first pullback for a second leg.** Same as **B8**, with target X60
(leg 1 = leg 2). Basis: the most repeated expectation in the set (S, Nov 9, 11, 12, 19, 25, Dec 7, 8,
10, 14; failures Nov 10, 18, 20). No new trial.

**D5. Buy the close of bars 2–3 of a strong open for the opening measured move.** Same as **B20**
(variant B20b, "buy closes") with target **X12** (bar-series move). Basis: buy the bar 2 and bar 3
closes, stop below bar 1, target the measured move from the bar 1 low to the bar 3 close, reached at
bar 33 (S, Nov 9). Caution from Dec 10: buyers of the bar 2 close on a gap-down open took big risk and
the day reversed down. Difference from B20: entry after 2 bars, not the "second consecutive trend bar"
of a ≥ 1.5 × R20 bar; treat as a B20b parameter, not a new family.

**D6. Climax far from the EMA → counter-trend to the EMA.** Same as **B52** (target the EMA). Basis: a
climactic run far from the average is followed by a test of it (S, Nov 11 bar 39, Nov 12 bars 23→27,
Nov 25 bar 52, Nov 23 bar 12). The reports add a block: no counter-trade while the run is a tight
channel; wait for a trend-line break and sideways bars first (S, Nov 9, Nov 11) = F55 (P2 with-trend
only). No new trial.

**D7. Fade back to the open on intraday range days.** Same as **B31**, but triggered by an intraday
range read instead of B31's trading-range daily context. Basis: the open as a magnet; range days
expected to close near or above the open (S, Nov 10, Nov 18, Nov 23, Dec 4, Dec 7, Dec 11). Variant
D7 (counted): replace B31's daily filter with "by bar 36 the day's range ≤ 2.0 × the mean range of bars
1–12 of the last 20 days and ≥ 50% of bars 13–36 overlap the prior bar by ≥ 50%" (O). Trials 1.

**D8. Sell above yesterday's high (first entry).** Same family as **B14** (C15). Basis: odds favoured
sellers above yesterday's high on up days testing resistance (S, Dec 1, Dec 2). Difference: B14 waits
for a second entry; D8 is the first good bear signal bar after the first close back below yesterday's
high, bars 1–24 (O). Mirror: buyers below yesterday's low after a strong bear day (S, Nov 3). Counted as
a C15 variant. Trials 1.

**D9. Breakout from a sideways open with follow-through.** Same as **B11** / **B12b**. Basis: sideways
first 11–35 bars or a triangle = breakout mode; trade the breakout only with follow-through (S, Nov 6,
Nov 11, Nov 24 "the 18-bar range", Nov 30, Dec 2, Dec 8). Nov 11 (range of 11 bars, breakout bar 12)
worked as a trend; Nov 6 and Nov 30 did not. No new trial; supports running B11's k ≥ 10 variant.

**D10. Wedge bottom at the EMA on a range day.** Same as **B1** with the F1/EMA-location idea applied to
the 5-minute EMA. Basis: wedge bottoms at the moving average turned up (S, Nov 24 bar 47, Nov 9 bar 26).
Variant D10 (counted): B1 only when the third push is within 0.25 × R20 (O) of the EMA. Trials 1.

**D11. Holiday-week and FOMC flags (filter).** Untested. Basis: Thanksgiving week brings lower volume
and more sideways trading (S, Nov 24); FOMC day noted (S, Dec 9). Rule: on the trading days of
Thanksgiving week (O), apply D1's range-day settings all day. FOMC is already F85. Trials 1.

**D12. Do not add on a strong bar at a poor location (filter).** Same as **F40 / F11** (no stop entry
beyond a late big bar). Basis: a strong bar at a poor location is no reason to add (S, Nov 25, staff
reply); buyers of bars 4–6 trapped (S, Dec 1). No new trial.

New trials from this page: D1 2, D2 2, D3 2, D7 1, D8 1, D10 1, D11 1 = **10** (all others duplicate).

## Measurements worth checking on our data (base rates, not rules, not trials)
Report each per ETF and pooled, on design years only, beside a random-walk control, as rules.md
section 2 does.

| # | Measurement | Claim in the reports | Date(s) | Gates / same as |
|---|---|---|---|---|
| DM1 | After a climactic prior day (D1's definition): share of days with a range lasting ≥ 24 bars (span ≤ 2.5 × R20, O) that begins before bar 24 | "probably a 75% chance" | Nov 3 | D1 |
| DM2 | Gap-down days: share whose bars 1–6 rally (close of bar 6 > open of bar 1); and share whose first rally reaches the EMA and then makes a new day low | first bars often rallied into the average, then failed | Nov 10, 12, 20, 24, Dec 3, 4, 9, 10 | D2 |
| DM3 | Big gap-up days (≥ 0.5 × daily ATR): share where bars 1–6 touch the EMA or the prior close and the day's low is then set before bar 12 | sell-off to the average was support | Nov 23 (Nov 13 against) | D3 |
| DM4 | "Trending trading range" days: share whose opening gap fills by the close | "gaps often close" | Dec 11, Dec 15 | new; related #19 |
| DM5 | Day-type mix with our end-of-day classifier (rules.md "Daily context") | 14 range, 11 trend, 4 other of 29 labelled days | all | #3, #21 |
| DM6 | Days with a ≥ 3 × R20 sell-off in bars 1–40: share closing in the bottom 20% of the day's range | "unlikely to close on its low" | Nov 19, Nov 20, Nov 23 | same as #5 |
| DM7 | After a strong breakout (rules.md SBO): share making a second leg beyond the breakout extreme before the breakout's start is lost | "odds favor a second leg" | Nov 9, 11, 12, 19, Dec 10, 14 | same as #11 |
| DM8 | Range breakout attempts that fail (close back inside within 5 bars) | "approximately 80%" (staff comment) | Nov 25 | same as #10 |
| DM9 | Range days: share whose close is within 0.25 × day range of the open | close near the open | Nov 18, Nov 23 | same as #6 / #28 |
| DM10 | Bar 1 against the gap (bull bar 1 on a gap down): share where bar 1's low is the day's low | "low-probability" low of the day | Dec 4 | same as #1 |
| DM11 | Opening measured move: after 2–3 strong bars from the open, share reaching bar-1-low-to-last-close projected | reached at bar 33 | Nov 9 (Dec 3 not reached) | same as #11 / X12 |
| DM12 | Whole-dollar and $5 price levels on each ETF: reversals ≥ 1 × R20 there vs control levels | round numbers as support and resistance (E-mini 7,000 etc.) | most reports | new; weak analogue |
| DM13 | Tight sideways open (bars 1–10 span ≤ 2.0 × R20): direction and follow-through of the first close outside | breakout mode | Nov 6, 11, 30, Dec 2, 8, 11 | same as #2 / #21 |

## Conflicts or tensions with rules.md
- **Source.** rules.md is built on Al Brooks's own videos; these reports are written by Brad Wolff.
  Where they differ, rules.md's Brooks quotes outrank this page.
- **Odds.** rules.md quotes many Brooks percentages (80% opening reversals, 90% 18-bar hold, 60% second
  entries). The reports give almost none; the one new number (75% range after a climactic day, Nov 3) is
  not in rules.md. The 80% failed range breakout (Nov 25 comment) agrees with measurement #10.
- **Trend-from-the-open share.** rules.md #3 quotes about 20% of days. By the reports' labels, 3 of 29
  days were trend from the open (about 10%), 4 if Nov 2 is counted; small sample, not a contradiction.
- **Buy the close vs wait (rules.md conflict 8).** The reports lean to waiting: "higher probability to
  wait for a pullback before buying" (Nov 11), the bar 2 close buy was a big risk (Dec 10). But Nov 9
  bought the bar 2 and 3 closes. Same open question as rules.md conflict 8; nothing to change.
- **First vs second entry at yesterday's high.** B14 uses the second entry (Brooks ~60%); the reports
  favour sellers above yesterday's high without waiting (Dec 1, Dec 2). D8 tests the first-entry form.
