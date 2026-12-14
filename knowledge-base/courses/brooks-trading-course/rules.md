# Brooks rules, combined and written to be tested

**Status: written down before any test, Dec 14 2026. Nothing on this page has been run on price data.**
The research thread ([../../research/patterns/README.md](../../research/patterns/README.md)) pre-registers
each rule in `trials.jsonl` before it scans; a parameter changed after a scan makes a new, separately
counted rule. B1–B9 (18 versions) and the open rules O1–O5 are already coded there but not yet run.

**Labels.** (B) = Brooks states it in the source. (O) = our choice, because he leaves it to judgement; every
(O) number is a parameter fixed before the test, and its listed variants are counted as trials. "1 tick",
"stop entry", "signal-bar stop" and "2R" follow the shared order mechanics (B) unless marked otherwise; in
the exit and filter tables numbers are (O) unless marked (B). The bull side is shown; every rule is mirrored
for the other side unless it says otherwise. Quotes are short and from the transcripts.

## Sources
The videos would not play in our browser, so **the charts were never seen**; everything comes from the
transcripts. Tags used below:
- 5S: [5 Steps to Finding Today's Trades](videos/5-steps-to-finding-todays-trades.md)
- OBR: [Trading Opening Breakouts & Reversals](videos/opening-breakouts-and-reversals.md)
- EXPO: [Trading the Open, TradersEXPO](videos/trading-the-open-tradersexpo.md)
- POO: [Patterns on the Open](videos/patterns-on-the-open.md)
- SCO: [Scalping during the Open](videos/scalping-during-the-open.md)
- CR: [Climactic Reversals 42A](videos/climactic-reversals-42a.md)
- LATE: [Entering Late in Trends](videos/entering-late-in-trends.md)
- SVS: [Scalps vs Swings for Beginners](videos/scalps-vs-swings-for-beginners.md)
- MC: [Market Cycle 12A](videos/market-cycle-12a.md)
- HTT: [How to Trade 37AB](videos/how-to-trade-37ab.md)
- MMV: [Measured Moves 20AB](videos/measured-moves-20ab.md)
- PTS: [Probabilities, Timing, Scaling](videos/probabilities-timing-scaling.md)
- CH: [Trading Channels](videos/trading-channels.md)
- OUT: [2019 Market Outlook](videos/2019-market-outlook.md)
- TPAT: [Trading Price Action Trends, ch. 1–12](videos/trading-price-action-trends-audiobook-ch1-12.md):
  a **third-party audiobook reading of Part 1 of Brooks's book "Trading Price Action Trends"**, not the
  Brooks Trading Course channel.

Brooks trades the Emini; his ticks and points do not transfer. We keep 1 cent as the entry tick and
express every other size in R20 multiples (O).

## 1. Common setup and shared definitions

### Data, clock, guardrails
- Bars: 5-minute regular-session bars, 09:30–16:00 ET, 78 a day (O; Brooks's Emini day has 81). Same
  rules on 15- and 60-minute bars as separate counted variants (brief). ETFs: SPY, QQQ, IWM, XLK, XLF,
  XLE, UNG, GLD. Intraday only, flat at 15:55 (agreed design). No new signal bar after 15:00 (O).
- **Bar numbering**: bar 1 = 09:30–09:35 ET, bar 7 = 10:00–10:05 (the 10:00 report bar), bar 12 closes
  10:30, **bar 18 = 10:55–11:00**, bar 24 closes 11:30, bars 27–52 = "middle third" (11:40–13:50), bars
  43–54 = 13:00–14:00, bars 55–66 = 14:00–15:00 (B's clock; mapping O). Range(1..n) = high and low of
  bars 1 to n.
- EMA: 20-bar EMA of closes on the bar timeframe, carried over from the prior day (B). 60-minute EMA
  projected onto 5-minute bars (B) for F1.
- `R20` = mean high−low of the last 20 bars, across days (O). Scales "big", "small" and every tolerance.
- Sizing: ~$100 fixed risk per trade on the **initial** stop, shares = floor(100 / (entry − stop)). Hard
  daily 1% stop and 10% drawdown halt, never loosened (agreed design). Any scale-in on this page must be
  **pre-budgeted**: all units share one stop and total risk from the first entry's stop is ≤ $100 (O).
- Swings: swing high = high of `k` bars each side, `k = 2` (variant `k = 3`), confirmed `k` bars later and
  used only from then (O). `k = 1` only for micro patterns (O).

### Bar types
| Name | Definition | Source |
|---|---|---|
| Bull / bear bar | close > open / close < open | B |
| Good bull signal bar (also "good trend bar") | bull bar, close in top third of range, body ≥ 40% of range | B idea ("closing near its high"); numbers O |
| Decent signal bar | close in top half, body ≥ 20% of range (F65) | O |
| Doji | body < 25% of range | O |
| Inside (i) / outside (o) bar | high ≤ prior high and low ≥ prior low / high > prior high and low < prior low | B |
| ii, oo, ioi | two inside; two outside; inside-outside-inside | B |
| Big bar | range ≥ 2.0 × R20 (variant 1.5) | B idea; number O |
| Surprise bar | big bar, body ≥ 60% of range, close in top/bottom fifth | B idea; numbers O |
| Strong run | 3 trend bars in a row, same side, each closing in its outer third, each overlapping the prior by < 50% of its range | B ("little overlap, closing on their highs"); numbers O |
| Strong breakout (SBO) | 1–4 consecutive good signal bars, the first opening inside the prior 20 bars' range, the last closing beyond its extreme, combined body ≥ 2.0 × R20. Height H = \|close last − open first\|; "bottom of the breakout" = low of the first bar | MMV 5:24; numbers O |
| Climax breakout bar (CBB) | big good trend bar closing beyond the prior 20-bar extreme. Breakout point = prior bar's high (bull). Gap = CBB close − breakout point (> 0 = gap). **Late** = 5th+ consecutive same-side trend bar, or trend context ≥ 10 bars old | CR 7:13–9:19 ("every bar with a big body is a climax"); numbers O |
| Climax (for counting) | a CBB after ≥ 10 bars of trend context. Consecutive climaxes = same side, no 10-bar correction between | TPAT; B ≥ 10 bars; definition O |

### Context
- **Trend context** (bull): ≥ 14 of the last 20 closes above the EMA and the EMA rising over 10 bars (O).
- **Late trend**: ≥ 20 bars since the leg start (B "20 bars into a trend") and ≥ 75% (O) of those closes
  above the EMA. Leg start = lowest low before the leg's first P1 series (O).
- **Market phases P1–P4** (MC; Brooks's rules, thresholds marked), updated at each bar close:
  - **P1 breakout** starts at a breakout bar series: ≥ 2 consecutive bars (O; B "can be one bar", variant
    1 bar if a surprise bar), each a bull trend bar closing in its top third (O; variant top half), with
    higher high, higher low and higher close, overlapping the prior bar by < 50% (O). It **ends** at the
    first bar whose low < prior bar's low (B), unless that bar is in another breakout series.
  - **P2 tight channel**: after P1, while every pullback (bars from a swing high to a new high) lasts
    ≤ 3 bars (B) and retraces ≤ 50% of the leg before it (O).
  - **P3 broad channel**: a pullback lasts 4–19 bars (B "five, ten, sometimes 20") or retraces > 50%, and
    k = 2 swing lows are still rising.
  - **P4 trading range**: ≥ 20 bars (B) since the last trend extreme without a new one, or a swing low
    below the prior swing low in a bull phase. A new P1 series either way restarts the cycle.
  - HTT's rougher S1–S4 states are superseded; they survive only as the original F55 variant.
- **Trend line / trend channel line** (CH 8:01–8:52, definition O): in P2 or P3, TL = line through the two
  most recent k = 2 swing lows L1 < L2; TCL = parallel through the highest high since L1. Valid only if
  the TL slope > 0 and ≥ 10 bars (O) since L1. Projected to the current bar; redrawn at each new swing low.
- **Extreme close (XC)** of a bear leg (LATE 20:33): at the first bar whose high > prior high, the lowest
  close of the leg so far, which must belong to a good bear trend bar. **Disappointment** after it: of the
  next 3 bars (O), ≥ 2 have bull bodies, or 1 has a lower tail ≥ 50% of its range (O).
- **Tight trading range (TTR)** (PTS 43:29): over the last 12 bars, span ≤ 3.0 × R20, ≥ 8 bars overlap
  the prior bar by ≥ 50%, ≥ 6 bars have body < 40% (all O). Off when a bar closes ≥ 0.5 × R20 (O) outside.

### Daily context
- Bull day = daily close > open and close above the day's midpoint (B); bear day mirror.
- **Trading-range daily context** (EXPO 9:32): in the last 10 daily bars, ≥ 5 have body ≤ 40% of range, or
  the daily direction alternates ≥ 6 times (O).
- **Trend daily context / inertia** (EXPO 12:54–15:52): ≥ 3 of the last 4 daily bars are bull days, or
  ≥ 4 of the last 6 are bear days (B's examples, used as stated).
- End-of-day type (O): trend day = close in the top/bottom 20% of the day's range; TR day = close in the
  middle 50% and range ≤ 1.5 × its 20-day median.
- **Gap types (M12)**: G1 = bar 1 open < prior close; G2 = open < the EMA at the prior close; G3 = both (B
  "below yesterday's close or below the moving average"). Calendar flags: Fed/CPI/jobs days (research
  `-nomacro`), quarterly expiration days (TPAT), scheduled 10:00 ET reports (F85).

### Risk and targets
- **Initial risk** = entry − stop at entry. **Actual risk (AR)**, recomputed each bar close = entry −
  lowest low since entry (entry bar included) + 1 tick (B "ticks needed to not have been stopped out",
  PTS 7:12). AR ≤ initial risk. Sizing always uses initial risk; AR only moves exits.
- **Measured-move target types** (MMV, POO, TPAT):
  - **X12 bar-series move**: series = consecutive same-side trend bars from the setup's first bar to the
    first pause (opposite bar or doji). Target = close of last bar + \|open of first − close of last\|
    (B). On an SBO this is SBO close + H. Projection variants: X12b from the top of the first pullback
    (B), X12d from the last bar's high (B), X12e from the breakout's highest close (B).
  - **X12c range height**: height of the broken range added to the breakout (B); B11/B12 use it.
  - **X60 leg 1 = leg 2**: target = pullback low P + (leg-1 high − leg-1 start, the last k = 2 swing low
    before the leg) (B); used only if the pullback retraced ≥ 40% (O) of leg 1, else 2R.
  - **X61 middle of a range** (B calls it minor): TR = ≥ 8 bars with total range ≤ 2.5 × R20 (O); target =
    mid + (mid − lowest low of the 30 bars (O) before TR).

### Order mechanics (shared by all setups)
- **Entry: stop order 1 tick ($0.01) beyond the signal bar**, live for the next bar only. (B)
- **Stop: 1 tick beyond the other end of the signal bar.** (B, "just below the signal bar")
- **Target: 2 × the initial risk.** (B, "at least twice your risk")
- **Early exit: an opposite good signal bar that triggers** closes the trade. (B)
- Otherwise flat at 15:55 (agreed design).
- **Scan form** (stage-1 scan: direction, entry slot, exit slot): the setup's direction, entered at the open
  of the bar after the signal bar, held to 15:55 (O). The full form above is a separate counted variant.
- **Fills** (O): stop entries and stops fill 1 cent worse; a limit fills only if the next bar trades ≥ 1
  tick through it; close entries fill at the close + half the spread; stop and target in the same bar
  count as the stop.
- **Mechanics variants** (counted): entry offset 1 cent vs 0.1 × R20 (B stock advice, TPAT 1:58:54);
  **B57** outside-bar entry: if the bar after a good signal bar first trades 1 tick beyond the signal bar's
  far end, keep the stop entry live for that bar; stop 1 tick beyond the outside bar (B, TPAT 4:10:49);
  run on B1, B4, B5, B21, B53.

## 2. Run these measurements first
These are **base rates, not trades**, and are **not counted as trials**. They check whether Brooks's
numbers hold on our eight ETFs before any setup leans on them; each is reported per ETF and pooled, beside
the same figure on a random walk with the same bars (research convention), on design years 2016–2024
only. A setup listed under "Gates" is scanned only if its measurement shows the effect (or, for #7, only
where costs allow). Numbers in the middle column are (O) unless marked. Ordered by importance.

| # | Measurement (merged ids) | What is counted | Brooks's claim (B) | Source | Gates |
|---|---|---|---|---|---|
| 1 | **High/low-of-day timing** (B10, M21 timing, M10 part) | share of days whose final high or low equals Range(1..n)'s, n = 1, 7, 12, 15, 16, 18, 23, 24, 30, 80; n = 7 split by 10:00 report days | bar 1: 20% a side (up to 30%); 7: 50%; 12: 70%; 15–16: ~80%; 18: 90%; 23/30: > 90%; "first two hours" (24): 90%; 80: 99.9% | OBR 3:23; EXPO 2:37; SCO 4:05 | all opening setups |
| 2 | **18-bar range hold** (B10 part) | after the first close beyond Range(1..18): the other end holds as the day's extreme; range height reached; a failed break then the other side holds | 90% hold; "only a 10% chance" | OBR 5:18 | B12, B15 |
| 3 | **Trend from the open vs opening reversal** (M10) | trend-from-open = day's low in bars 1–2 and close in top 20%; opening reversal = high/low in bars 1–18 then ≥ 2 × R20 the other way | ~20% ("once a week"); 80% opening reversals | POO 1:19, 7:12 | B20, B21 |
| 4 | **Strong open aftermath** (B16, M23, M45) | strong open = bars 1–3 net ≥ 1.5 × R20 with ≥ 2 trend bars: closes past bar 1's open; bars 7–42 stay in Range(1..6) ± 0.5 × R20; on ≥ 3 × R20 first hours with a quiet midday, close beyond the morning extreme | ~50% reverse; "about half" sideways for hours; resumption "likely" | OBR 2:41; EXPO 38:38; TPAT 0:59:40 | B16 fade, B55 |
| 5 | **Daily tail timing** (M21) | bull days (close top 30%): low set in bars 1–18; bear days mirror; bear days with low in bars 61–78 | 90%; 90% small late reversal | EXPO 6:21, 8:33 | F15, B20 |
| 6 | **Trading-range daily → test of the open** (M20) | after 13:50, price back within 0.1 × the day's range of the open, given ≥ 0.5 × daily ATR(20) away earlier | 60–70% | EXPO 10:54 | B31, F20 |
| 7 | **Scalp viability** (M31), first cost check | per ETF and hour: median R20 in bp, spread in bp, 1R break-even p* = (R + c + 2.0) / (2R), c = spread + 1 tick slip | ours; Brooks never scalps for < 10 cents in ETFs (PTS 17:09) | SCO; PTS | every 1R variant, only where p* ≤ 70% |
| 8 | **Initial vs actual risk** (M55) | AR / initial risk per trade; win rate at which 2R breaks even after costs | "initial risk is always greater than actual risk" | HTT 11:18 | X80 |
| 9 | **First reversal in a trend fails** (M41) | good bear signal bar at a 20-bar high in bull context: price trades above it before 1 × its range below | 80% fail and become bull flags | TPAT 1:09:34; CH 32:50 | B8, F10 |
| 10 | **Range breakout attempts fail** (M73) | in P4, a close beyond the range closing back inside within 5 bars; direction of the first close ≥ 1.0 × R20 out | 80% fail; final break 50/50 | MC 13:23, 43:00 | B13, B40, B60 |
| 11 | **Breakout follow-through and SBO measured move** (M40, M60) | 20-bar breakouts classed by bars +1/+2, failure within 10 bars; SBO: close + H vs bottom − H first | bad follow-through raises failure "considerably"; SBO 60% up / 40% down | TPAT 0:08:44; MMV 10:23 | B70, B71, B12b |
| 12 | **Measuring vs exhaustion gap; late big bar** (M50, M51) | CBB gap closed first vs X12 reached first, 12 bars; late CBB: < 0.5 × R20 further, or closes back past its open | "most climaxes are minor"; late big bar ends the move ≥ 60%; biggest bar of a ≥ 30-bar leg: 75% exhaustion, 25–30% measuring | CR 6:53, 10:37; LATE 38:15 | B61 (≥ 55%, O), X42b |
| 13 | **Big down, big up** (M53) | bear CBB then within 3 bars a bull bar closing above the bar before it: next 24 bars stay in the pair's range ± 0.5 × R20 | "usually results in a trading range" | CR 8:29 | B60 vs B71 |
| 14 | **Climax correction** (M42, M68) | after the 1st/2nd/3rd consecutive climax: bars to a new extreme, close past the EMA, ≥ 2 legs; record runs (longest in 390 bars) then sideways | ≥ 10 bars and 2 legs; after a 2nd, past the EMA and ≥ 12 bars; record: sideways "10 or 20 bars at a minimum" | TPAT; OUT 11:19 | B52, F40 |
| 15 | **Probability baseline and second entries** (M43, M56, M82) | P(+X before −X), X = 0.5/1/2 × R20, unconditioned / after a strong run / by phase; S2 vs S1 entries reaching 1 × AR | most setups 40–60%; strong-breakout bars 5% (PTS) or 5–10% (HTT); second entry ≈ 60%, first 40–50% | HTT; PTS 4:20, 10:38 | F55, X80c, B90 |
| 16 | **Pullback length and depth** (M71, M72) | P(new high before the pullback low breaks) by length 1–3 / 4–9 / 10–19 / ≥ 20 bars and depth ≤ 33 / 33–50 / 50–67 / > 67% | < 20 bars → trend continues; ≥ 20 → ~50/50; ≤ 50% → ~60%; ~2/3 → 50% | MC 8:49, 11:35 | F55b, B8 |
| 17 | **Channel break direction** (M62) | ≥ 15-bar channels: first 0.5 × R20 close beyond the lower vs the upper line | 75% break against the trend or go sideways | MMV 4:52; MC 31:55 | B95 |
| 18 | **Swing availability** (M65, M32) | any good signal bar in bars 1–24 reaching +0.20% of price before its stop; swings ≥ 0.20% per day | 90% of days; "two or three" a day | SVS 8:25; SCO 9:49 | B75 |
| 19 | **Every day tests something** (M11) | bars 1–18 within 0.25 × R20 of prior day/week/month high/low or the EMA, back within 3 bars | "every day likes to test something" | POO 23:15 | B14, B21 |
| 20 | **Opening pullback depth** (M22) | gap days: first pullback to the EMA in bars 3–36, depth vs the move from the prior-day low | "usually… around 50%" | EXPO 36:38 | B30 |
| 21 | **Day-type classifiers** (M30, M30b, M81, M12) | limit-order open score (bars 2–6) and tail score; alternation score; six first-15-bar cues; gap types | trading-range opens are limit-order markets | SCO 34:52; CR 3:15; PTS 1:09:28 | B40, F32 |
| 22 | **Counter-trend success** (M52, M70) | CLS: breaks of the prior low bought back ≥ 0.5 × R20 within 3 bars; SCS: bear stop entries reaching 1R | limit-order profits turn first, then stop-order profits | CR 1:23; MC 34:12 | F50 / F70 |
| 23 | **Bar strength score** (M44) | body / median body of 10 bars, closes exceeded (of 10), overlap; 2R win rate by tercile | strong bars ≥ median body, beat "several" closes (8+ in his example) | TPAT 1:14:44 | F41 |
| 24 | **Levels as targets** (M61, M63, M80) | leg 2 = leg 1 hit rate; reversals ≥ 1 × R20 at MM targets vs control levels; reversal bars at 1× and 2× AR vs 1.5× / 2.5× | leg 2 tends to equal leg 1; profit taking at MM targets and at 1× and 2× AR | MMV 3:43; PTS 13:31 | X60, X62, X80 |
| 25 | **Late-trend shape** (M75, M76) | after the first top tail in a late run, a lower low within 3 bars; XC retests: through it / missed by ≤ 0.25 × R20 / never | "assume… a pullback within three bars"; a near miss traps bears and reverses | LATE 12:13, 28:23 | B86, B87, F75 |
| 26 | **Channel line facts** (M85, M86, M87, M90) | TCL breakout then TL touched; pullback back to the breakout point; TL flattening then P4; channel start retested | "most of the time" (gold two in three); "at least to that low"; "pretty good chance" | CH 35:54, 1:10:14, 16:46 | B95, B97, B99 |
| 27 | **Stop placement trade-off** (M88) | win rate and expectancy with stops at the signal bar, last higher low, last strong bull bar | "wider stop, higher probability" | CH 55:18 | conflict 1 |
| 28 | **Final-hour open magnet** (M89) | at 15:00 within 1.0 × R20 of the open: open traded through by 15:55 | the open pulls price late in the day | CH 1:44:29 | targets after 15:00 |
| 29 | **Timeframe nesting** (M74) | share of 5-minute P2 stretches (≥ 6 bars) that are P1 on 60-minute bars | a tight channel is a breakout on a higher timeframe | MC 1:27 | F1 |
| 30 | **First-hour profit share** (M33, reporting) | every rule's P&L split bars 1–12 vs 13–72 | a friend made 85% in the first hour | SCO 6:45 | none |

## 3. Setups catalogue
Each entry: Brooks basis, rule, entry/stop/target, variants, overlaps, and its trial count (full-form
variants, before timeframes). B1–B9 keep their original text; additions follow it.

### 3a. Opening (bars 1–36)
**B11. Breakout-mode open.** Basis: a range that has failed both ways is breakout mode; buy above, sell
below (OBR 6:53; EXPO 16:05). Rule: by bar k the day traded above bar 1's high and closed back below it,
and traded below bar 1's low and closed back above it, in either order; k ≥ 10 (B "ten bars or more";
variant k ≥ 8, O). OCO stops 1 tick beyond Range(1..k), live until bar 24 (O). Stop: the other side (B).
Target: range height (X12c, B); variant 2R (O). Variants: B11b skip if ≥ 50% (O) of bars 1..k are dojis;
B11c pattern complete by bar 24 and breakout by bar 36 (B "an hour or two, not three hours"; bars O).
Overlaps: B7 mechanics, C02, F32. Trials 8.

**B12. 18-bar range breakout.** Basis: a break of Range(1..18) → 90% the other end holds (OBR 5:18; EXPO).
Rule: the first bar in bars 19–60 (O) trading 1 tick beyond Range(1..18); enter on that stop (B). Stop: 1
tick beyond the other side (B). Target: range height beyond the breakout (B); variant 2R (O). One trade a
day per ETF (O). Variants: B12b enter at the close of a good breakout bar when the next bar has a body the
same way (B "follow-through"); doji filter as B11b. Overlaps: research O1 (scan form), C02, B55 (afternoon
form); F20 blocks it on trading-range daily days. Trials 6.

**B13. Reversal at the 18-bar range edge.** Basis: front-run the range edge on bars 15–25 (B), "risk is
small" (OBR 20:09–30:09). Rule: price within 0.5 × R20 (O) of the day's low so far, a good bull signal bar.
Stop: 1 tick below the day's low (B). Target: the 18-bar high plus a measured move (O); variant 2R (O).
Variants: with and without requiring a B4 double bottom. Overlaps: B4, B40 (limit form). Trials 4.

**B14 (= C15 second-entry variant; B21 at yesterday's level merges here). Failed breakout of yesterday's
high/low, second entry.** Basis: second entries at yesterday's extreme, ~60% (B, OBR 30:17; EXPO 40:20).
Rule: today trades ≥ 1 tick above yesterday's regular-session high; a bear bar closes back below it; price
again trades above yesterday's high or that bar's high; then a good bear signal bar closing below
yesterday's high → sell stop below it. Stop above it; target 2R (B "twice as big as the risk"). Window
bars 1–40 (O). Variants: B14c the same at prior-week/month highs and lows (B levels, POO 23:15); a double
bottom with the low of two days ago adds a B9 point (B). Overlaps: **C15**, B21, B90. Trials 3.

**B15 (also B15b; same family as B2). Failed reversal → trend resumption.** Basis: "you'll probably end
up getting a trend" (OBR 40:24); "get out of shorts and buy" (POO 19:21). Rule: a B13/B14 trade (B15) or
B21 trade (B15b) is stopped out and within 6 bars (O) price makes a new day extreme beyond Range(1..18)
(B15b: beyond the climax extreme); enter that way on the stop. Stop: beyond the failed reversal's signal
bar (O; B15b its swing extreme, B). Target 2R (O). Also the 18-bar form: a failed break of one side then a
break of the other (B, EXPO 20:19) = research O2. Overlaps: B2, B70. Trials 4.

**B20. Trend-from-open entry.** Basis: trend from the open on ~20% of days (B, POO 2:51); stop beyond the
day's extreme (B, POO 11:02). Rule: in bars 1–3, a good signal bar with range ≥ 1.5 × R20 (O) in bar 1's
direction → stop entry. Stop: 1 tick beyond the day's opposite extreme (B); variant signal-bar stop.
Target: X12 (B); variant 2R (O). Re-entries beyond each later good with-trend signal bar while on the trend
side of the EMA, max 3 a day (O). Variants: B20b enter at the close of the second consecutive trend bar (B
"sell closes"); X41 trail as its exit. Overlaps: B8, O4, C16, F11. Trials 6.

**B21 (also B21b). Opening climax reversal.** Basis: 80% of days reverse in the first 60–90 minutes at
support or resistance (B, POO patterns 1 and 3). Rule: gap day (M12). Climax leg = ≥ 3 trend bars in a
row, ≥ 2 of them good signal bars, total move ≥ 2 × R20, ending in bars 3–24 (all O; B "first 60–90
minutes"). Its extreme within 0.5 × R20 (O) of the EMA or the prior day/week/month high or low (B levels).
Then a good opposite signal bar → stop entry. Stop: 1 tick beyond the climax extreme (B, X10). Target 2R
(B "twice actual risk"); variant capped at the day's opposite extreme (B). Variants: B21b only after an
earlier opposite signal after the same climax triggered and failed (B second entry); quarterly-expiration
flag on/off. At yesterday's level it is counted under C15/B14. Overlaps: B1, B4, B52. Trials 8.

**B30 (also B30b). Opening flag at the EMA on gap days.** Basis: on a gap day the first pullback stalls
at the EMA, "about a 50% pullback", and resumes (B, EXPO 35:28–40:11). Rule: gap-up day (G1; variant G3).
A rally to high H, then a pullback of ≥ 3 bars (O) whose low L is within 0.25 × R20 of the EMA or ≤ 0.5 ×
R20 through it (O), depth (H − L)/(H − prior-day low) in 0.35–0.65 (O). At L a double bottom (lows within
0.25 × R20, O) or a three-push wedge flag (B). Trigger: a good bull signal bar in bars 6–30 (O). Stop: 1
tick below L (B). Target: H − L added to the breakout (B); variant 2R (O). B30b: if ≥ 3 of the 4 bars (O)
before the first signal are good bear bars, take only the second signal (B). Overlaps: B4/B1 at the EMA,
B8, F60. Trials 6.

**B31. Middle-third fade back to the open (trading-range daily only).** Basis: on a trading-range daily
chart a middle-of-day rally tests the open, "60 or 70%" (B, EXPO 9:32–11:26). Rule: TR daily context; in
bars 27–52, the day's high ≥ 0.5 × daily ATR(20) (O) above the open; a good bear signal bar within 0.5 ×
R20 (O) of the high. Stop: 1 tick above the day's high (X10). Target: the 09:30 open (B "test the open");
variant 2R (O). One a day per ETF (O). Overlaps: F20, F80, M89 (#28). Trials 2.

**B40. Trading-range open limit fade with pre-budgeted scale-in.** Basis: on limit-order opens "sell above
bars", scale in "one point higher", ~60% (B, SCO 16:02, 36:21). Rule: only on M30 TR-open days, decided
at bar 6 (O); bars 7–36 (O); price in the top half of the range so far (B); sell limit at the prior bar's
high, one bar (B). Unit 2: sell limit 0.5 × R20 (O; variant 1.0) above unit 1. Common stop 1.5 × R20 (O,
for B "maybe a three-point stop") above unit 1; units sized so both together risk ≤ $100 from that stop
(O). Exit: one unit → 1R (B scalp ≈ risk), variant range midpoint; two units → X31; plus X30. Max 2
sequences a day (O). Overlaps: B13, F80; gated by #7. Trials 4.

**B75. One bracket swing a day in the first two hours.** Basis: a beginner's daily plan; a swing exists
"90%" of days (B, SVS 5:58–8:25). Rule: bars 1–24 (B "first hour or two"; variant 1–12). Side = more good
signal bars so far (F21c); tie → first trigger (O). The first good signal bar on that side → stop entry;
stop at its other end (B). Target: entry + 0.20% of price (B "four points" at ~2,000; conversion O);
variant 2R (O). Skip if risk > target (O). Exit only by X65. One a day per ETF (B). Overlaps: B12, B20,
#18. Trials 4.

### 3b. Reversals at wedges, double tops and climaxes
**B1. Wedge reversal (three pushes)** (5S; CH; TPAT)
- **Brooks:** a Wedge is a channel with three or more pushes; sell a reversal down from the top of a
  rising Wedge, "especially below a bear bar closing on its low" (buy the mirror at a falling Wedge).
- **Ours:** three consecutive swing highs H1 < H2 < H3 (each higher), with the swing lows between
  them also rising, all within the last 30 bars. The trigger is a good bear signal bar within 3
  bars after H3 is confirmed (or that forms H3). Sell on the stop below it. Mirror for a falling
  Wedge (three lower swing lows), buy.
- Variant B1b: also require the third push to overshoot the line drawn through H1 and H2
  (Brooks: "choose the line where there's an overshoot").
- Added: B1c restart the count if push 2 is ≥ 2 × R20 (O) larger than push 1 (B, CH 1:17:12). Brooks: a
  channel ends on the third push, then tests the channel's start (TPAT 3:52:07; #26). Trials 3.

**B2. Failed Wedge (breakout continuation)** (5S)
- **Brooks:** if a Parabolic Wedge top keeps going in a tight channel and there is no reversal below
  the bear bar, "buy above the high of this bar, betting that the Wedge Top has failed".
- **Ours:** a B1 short triggers condition (signal bar printed) but the sell stop is not filled on
  the next bar, and the market then trades 1 tick above the high of the signal bar within 2 bars:
  buy there. Mirror for a failed Wedge bottom.
- Family: B15. Trials 1.

**B3. Micro Double Bottom / Top after a Wedge (his worked example)** (5S)
- **Brooks:** Wedge, breakout below the channel, reversal up, Micro Double Bottom (2–4 bars), then a
  bull bar closing on its high, the second bull bar in a row; buy 1 tick above its high, stop below
  the signal bar, target 2× risk.
- **Ours:** a falling Wedge (B1 mirror) whose third push breaks below the line through its first
  two lows; then two lows within 2–4 bars of each other whose prices differ by ≤ 0.25 × R20; then a
  good bull signal bar that is the second bull bar in a row. Buy on the stop above it. Mirror for
  tops.
- Overlap: B54 is its with-trend form. Trials 1.

**B4. Double Bottom / Double Top** (5S; POO)
- **Brooks:** rarely perfect; the second test can be a Higher Low or a Lower Low; "look to the left";
  a Double Top bear flag is a failed rally to near a prior high.
- **Ours:** two swing lows 5–40 bars apart, with a swing high between them at least 1.0 × R20
  above both; second low within ±0.5 × R20 of the first (Higher Low DB if above, Lower Low DB if
  below; tested together and split). Trigger: a good bull signal bar within 3 bars of the second
  low. Buy on the stop above it. Mirror for tops.
- Variant B4b (Double Top bear flag): only when the day is below the 20 EMA and the second high is
  a rally back up to within 0.5 × R20 of a prior swing high.
- Versions B4, B4hl, B4ll, B4b. Related: B30 (at the EMA), B51 (after an MA gap bar), X10. Trials 4.

**B5. Major Trend Reversal (higher-low form)** (5S; HTT; EXPO)
- **Brooks:** a big Higher Low Double Bottom above the low of a bear trend can be a Major Trend
  Reversal.
- **Ours:** a bear trend = at least 20 bars mostly below the 20 EMA (≥ 75% of closes) making a low L;
  then a break above the 20 EMA; then a pullback that makes a Higher Low above L (B4 rules, Higher
  Low only); buy on the stop above the good bull signal bar. Mirror for tops.
- Added: B5c only the second reversal up after a tight bear channel ending in a three-push parabolic wedge
  (B: 40% become a trend day, EXPO 30:42). B5d earliest entry: after a bull breakout and a 40–60% (O)
  pullback, buy stop above the prior bar once the higher low is in, stop below the higher low (B, HTT
  6:59); B5e waits for the break above the swing high between low and higher low (B). Brooks: B5d has the
  lower win rate and bigger wins; "most major trend reversals lead to… small winners or losers" (PTS).
  Trials 4.

**B9. Confluence score (Brooks's "higher probability")** (5S)
- **Brooks:** several patterns in the same place (Wedge + Double Top + Micro Double Top, nested
  Wedges, expanding triangle) make him "more inclined" to take the trade.
- **Ours:** count how many of B1, B3, B4, B6 fire at the same bar in the same direction. Test
  "score ≥ 2" against "score = 1" to see whether confluence actually improves results. This is the
  cleanest test of his central claim.
- Added components, counted inside B9: F13 shrinking bodies (POO), B14's two-day double bottom. Versions
  B9a, B9b. Trials 2.

**B52. Consecutive-climax reversal (all day).** Basis: after a second (or third) consecutive climax expect
a test of the EMA, ≥ 10 bars and 2 legs (B, TPAT 3:51:34). Rule: after the 2nd consecutive climax (variant
3rd), the first good opposite signal bar within 6 bars (O; B accepts a close above the midpoint) → stop
entry. Stop: 1 tick beyond the climax extreme (X10). Target: the EMA (B); variant 2R; time exit after 12
bars (O, for B "about 10 bars or about an hour"). Gated by #14. Family: B21 (opening, level-based).
Trials 4.

**B53. Two-bar reversal at a swing extreme.** Basis: TPAT 2:34:24–2:38:46. Rule: bar A = good bear trend
bar at the lowest low of the last 12 bars (O); bar B = good bull trend bar of similar size (B; range 0.75–
1.33 × A, O) closing above A's midpoint (B). Buy stop above max(high A, high B) if B overlaps ≥ 75% (O) of
A, else above B (B). Stop below the pair. 2R. Skip under F43. Variant B53b: the three-bar form aligned to a
15-minute boundary (B). Trials 2.

**B90. Second-entry reversal at a new 20-bar low.** Basis: a second signal raises probability to 60% and
lowers the target to 1 × actual risk (B, PTS 8:38–13:47). Rule: a new 20-bar low (O); first good bull signal
S1 (2R target, stop below S1 or the new low − 0.5 × R20, O, for B's "wider stop"). If S1 fails, within 10
bars (O) a second good bull signal S2 with low ≥ the new low − 0.25 × R20 (O) → buy stop above S2. Stop:
below the lowest low since the new low. Target: 1 × AR, at least $0.10 (B); variants an S2-height measured
move (B) and 2R (O). Gated by #15 and #7. Overlaps: B14, B21b. Trials 3.

### 3c. Trend continuation and pullbacks
**B8 (also B98 as B8b). Strong run continuation** (5S; CH; TPAT)
- **Brooks:** three bull bars in a row with little overlap closing on their highs mean "sustained,
  strong buying"; a "bull surprise rally… tends to have higher prices".
- **Ours:** after a strong run (or a surprise bar), buy the first pullback: the first bar whose low
  is below the prior bar's low, then a buy stop above that bar. Stop below its low. Mirror for bear
  runs.
- B8b (= B98, trapped bears; CH 47:45, TPAT 3:45:54): in P1 or P2, after a bear reversal bar (bear body ≥
  40%, close in bottom third, O), buy stop 1 tick above its high, live 1 bar; stop below its low; 2R.
  B8 is Brooks's "value" entry, B41 his "momentum" one: report win rate and mean risk of both (MC 31:10).
  Trials 2.

**B41 (also B41c; repeated-close form of B12b/B20b). Buy the close after a breakout with follow-through.**
Basis: buy the close of strong breakout bars, "reward equal to that" (B, SCO 17:46–18:45; MMV 11:53).
Rule: a surprise bar, or 3 consecutive good trend bars with the third closing beyond the first's extreme,
in bars 1–36 (O). Enter at that close, then at each later bull close, max 4 (O), while no opposite good
signal bar has closed; units share one stop, ≤ $100 in total (O). Stop: below the first bar of the series
(B, X10). Target per entry: 1 × the trigger bar's range (B); variants 2R, X12. B41c: after 4 good trend
bars each ≤ 1.5 × R20 (O), half size at the close (B late entry). 1R versions gated by #7. Trials 7.

**B42. Fade the first weak counter signal after consecutive trend bars.** Basis: "sell above that high…
betting that it's a bad bottom" (B, SCO 22:43–26:37). Rule: after ≥ 2 consecutive good bear bars (variant
≥ 3, B "third consecutive bear bar") in bars 1–48 (O), the next bar is a weak buy signal (bull close but
body < 40% or close not in the top third, or a doji) → sell limit at its high, one bar. Stop: 1 tick above
the first bear bar of the run (B, X10). Target 1R (B) and 2R (B "second leg down"). Mirror form (B "the
first attempt to reverse is a buy"): after ≥ 2 good bull bars, buy limit 1 tick below the first bear bar's
low; variant buy its close. Overlaps X1/F10 (same condition as an exit or a skip). Trials 8.

**B50 (also B50c). First EMA test after 20 gap bars.** Basis: the first touch of the EMA after a long time
away is a with-trend buy and a "test of the high" (B, TPAT 2:44:14; PTS 1:07:15). Rule: bull trend context
and ≥ 20 consecutive bars (B; variant 30) with lows above the EMA. At the first bar trading to the EMA:
(a) buy the close of the first bar closing ≤ 0.1 × R20 below the EMA if it is a small bear bar (≤ 1.0 ×
R20), or (b) buy stop above that bar, live 3 bars (all O). Stop below the pullback low. Target: the trend
high (B); variant 2R. B50c: limit at the EMA only if the pullback has no bear bar ≥ 1.5 × R20 (O, for B
"calm"), else wait 3 bars for a signal bar (B, PTS 1:07:47; CH 43:02). Overlaps: F31, C08p. Trials 5.

**B54. Micro double bottom/top in a spike (one-bar flag).** Basis: TPAT 3:47:38, 2:52:10. Rule: after a
strong run or 3 good bear trend bars within the last 5 bars (O), two bars within 2 bars of each other with
lows within 0.1 × R20 (O; B "do not have to be exactly at the same price") → sell stop below the lower low.
Stop above the higher high. 2R. Mirror in bull spikes. Overlaps B3 (reversal form). Trials 2.

**B80 (also B80b). Momentum limit buy at the prior bar's low.** Basis: in a breakout or tight channel
"buy below bars, expecting reversals will fail" (B, MC 6:13; CH 41:21). Rule: in P1 or P2, limit buy at
the prior bar's low, live 1 bar. Stop: below the first bar of the current P1 series (B, X10). Target: the
P1 series' height (O); variant 2R. One open trade; re-arm while the phase holds (B). B80b: only after ≥ 6
(O) bars with no low below the prior low. Overlaps B41, F75. Trials 3.

### 3d. Channels and trend lines
**B65 (also B65b). Reversal by close after a tight channel ("price is truth").** Basis: HTT 3:52–4:49.
Rule: P2 bull within the last 3 bars (O); then 3 consecutive bear trend bars closing in their bottom third,
each body ≥ the prior (B "bodies getting bigger"). Sell the third close (B). Stop: above the channel high
(X10, O). Target 2R; variant 1R. B65b: after a bear channel, buy the close of the 4th or 5th consecutive
bull trend bar (B). Overlaps: B41, X1, F10. Trials 4.

**B91. Limit buy under a bad sell signal in a weak bear channel.** Basis: "every time it fell below a
prior low it found buyers"; a bull inside bar is a "terrible signal bar for a short" (B, PTS 46:33–49:18).
Rule: below the EMA; of the last 3 breaks of the prior k = 2 swing low, ≥ 2 closed back above it or left a
lower tail ≥ 40% (O). After a new 20-bar low, a bull inside bar → buy limit at its low, live 3 bars (O).
Stop: that low − the largest recent overshoot − 1 tick (B "a little bit more than that"); variant below
the signal bar. Target: the EMA or 2R, whichever first (B). Skip in P1/P2 (F55). Trials 2.

**B95. Failed trend-channel-line breakout fade.** Basis: "first target is the bottom of the channel" (B,
CH 35:54). Rule: valid bull lines; a bar closes above the TCL; within 5 bars (O) a good bear signal bar
closes back below it → sell stop. Stop: above the highest high since the breakout. Target: the TL value at
entry (B); skip if < 1R away (O). Variant B95b: 2R. Gated by #26 and #17. Trials 2.

**B96. Trend-line poke buy.** Basis: buy a poke below the trend line, target the channel line (B, CH
12:28). Rule: valid bull lines; a bar's low goes ≤ 0.5 × R20 (O) below the TL and it is a good bull signal
bar closing above the TL → buy stop. Stop below its low. Target: the TCL at entry (B); skip if < 1R (O).
Variant B96b: 2R. Not in P4. Trials 2.

**B97. Shrinking-stairs fade.** Basis: falling stairs whose steps shrink lose momentum (B, CH 1:10:14).
Rule: bear P3, three falling swing lows S1 > S2 > S3, each pullback after S2 and S3 back to ≥ the prior low
− 0.1 × R20 (O; B "pulls back at least to that low"), and d3 = S2 − S3 < d2 = S1 − S2 (B). On the break
below S3: limit buy at S3 − 0.45 × d3 (B, 4 of 9 ticks). Stop S3 − d3 (B "height of the box"). Target S3 +
0.25 × R20 (O); variant S3. Gated by #26. Trials 2.

**B99. Breakout-point pullback buy.** Basis: pullbacks to the breakout point are "very common in
channels" (B, CH 1:13:23). Rule: P3 bull; a pullback low within 0.25 × R20 (O) of the swing high the leg
broke, above the last swing low; buy stop above the next good bull signal bar within 3 bars (O). Stop
below the pullback low. 2R. Gated by #26. Trials 1.

### 3e. Trading ranges and breakout mode
**B6. Triangles** (5S)
- **Brooks:** contracting triangles; expanding triangles with five points and false breakouts; "sell
  below that bar" at the fifth point.
- **Ours, contracting:** at least two lower swing highs and two higher swing lows in the last 30
  bars; trade the breakout as a stop order 1 tick beyond the triangle's last swing in the
  direction of the 20 EMA slope (scan both directions as separate counted variants).
- **Ours, expanding:** five alternating swing points each beyond the previous one on its side
  (higher highs and lower lows); at the fifth point, fade it: a good signal bar back toward the
  middle, stop entry beyond it.
- Versions B6e, B6u, B6d, B6x. Late triangles "often become final flags" (B, PTS 59:02; X20). Trials 4.

**B7 (also B56 as B7c, and B56b). Breakout mode bars (oo, ii, ioi)** (5S; TPAT; HTT)
- **Brooks:** oo is a BreakOut Mode pattern: buy above, sell below. "OO pattern below the Moving
  Average… especially good sell… or sell the first pullback."
- **Ours:** after an oo, ii or ioi, place both stop orders 1 tick beyond the pattern's high and low;
  whichever fills first is the trade, the other is cancelled; stop at the other side of the
  pattern; target 2R. Variant B7b: only take the side matching where the pattern sits relative to
  the 20 EMA (below → sell only, above → buy only).
- B7c (= B56, TPAT 2:46:45): a big good trend bar closing beyond the 20-bar extreme, then an inside bar.
  With-trend inside body → stop entry beyond the breakout bar; opposite body → stop entry beyond the
  inside bar's far side; OCO; stops beyond the two-bar pattern; 2R. Brooks doubles size when the fade
  fails and the with-trend order fills: **ours keeps both legs within $100 in total from the first
  entry's stop** (O). An ioi counts only at a new 20-bar extreme, with the inside bar < 0.6 × the outside
  bar (O). B56b: the breakout bar may be a big outside bar (B, HTT 5:09). Overlaps C14, C09, F43, F81.
  Trials 4.

**B55 (also B55b; afternoon member of the B12 family). Afternoon trend resumption.** Basis: after a strong
morning and a quiet midday, the trend resumes 14:00–15:00 ET "into the close" (B, TPAT 0:59:40). Rule: a
#4 resumption day (bars 1–12 net ≥ 3 × R20, bars 13–54 within ≤ 50% of that move, O); in bars 43–66, stop
entry beyond the bars 13–54 range in the morning direction. Stop: the range's other side. Hold to 15:55
(B); variant 2R. B55b: first a failed break the other way (back inside within 3 bars, O), a "great swing
setup" (B). Overlaps: B12, B15, C10, C13, X41, X61. Trials 4.

**B60. Fade inside a big-down-big-up range.** Basis: a climactic reversal "usually results in a trading
range" (B, CR 8:03). Rule: an M53 pair (#13); CR = its combined range. In bars +2 to +24 (O), within 0.25 ×
R20 (O) of either CR extreme, a good signal bar back toward the middle → stop entry. Stop beyond that
extreme (X10). Target: the CR midpoint (O); variant 2R. Max 2 per pattern (O). **Conflicts with B71.**
Trials 2.

**B70. Failed strong breakout → measured move the other way.** Basis: the 40% side of the SBO's 60/40 (B,
MMV 10:32). Rule: within 24 bars (O) of a bull SBO, ≥ 2 consecutive bear trend bars closing in their
bottom third (B "two, three or four") → sell stop below the bottom of the breakout. Stop: above the
highest high since the SBO (X10). Target: bottom − H (B); variant 2R. Gated by #11. Overlaps B15, B2.
Trials 2.

**B71 (also B71b). Breakout above a failed sell climax.** Basis: "measured move up based upon the height
of that bear body" (B, MMV 14:09). Rule: a 1–2-bar bear SBO (B), then within 2 bars bad follow-through (a
bull bar or a close above the SBO midpoint, O). Within 24 bars (O), buy stop above the SBO's highest high
(B). Stop: below the lowest low since (X10). Target: that high + H (projection O; variant from the SBO
open). B71b: only on the second break above that high (B breakout mode). **Conflicts with B60.** Trials 4.

**B92. Small-bar scalp at the edge of a tight trading range.** Basis: "small bull bar near the bottom…
buy for a scalp" (B, PTS 43:52). Rule: only while a TTR is on (F81); a bull bar ≤ 0.75 × R20 (O) closing
in its top half with its low in the bottom 25% (O) of the TTR → buy stop. Stop below the TTR low. Target
1R, at least $0.10 (B). Gated by #7. Trials 1.

### 3f. Late trend
**B51 (also B51b; a gated B4 variant). MA gap bar, then sell the test of the trend high.** Basis: the
first bar fully on the other side of the EMA leads to a final leg and then "at least two legs lasting at
least 10 bars" (B, TPAT 1:25:21, 4:28:56; PTS 19:23). Rule: bull trend context; gap bar = high below the
EMA after ≥ 10 bars (O) with lows above it. Within 24 bars (O), price returns to within 0.5 × R20 (O) of
the trend high or exceeds it; a good bear signal bar → sell stop. Stop above the test's high (X10).
Target 2R; variant hold 10 bars (B) or until the gap-bar low. B51b: buy above the gap bar itself, target
the trend high (B "a good trade"). Trials 4.

**B61 (also B61b). Fade the late climax bar at its close.** Basis: a late big breakout bar is the end
"at least 60%" (B, CR 10:37); strong bears sell its close "as a gift" (CR 10:54). Rule: a late CBB in
trend context. Enter against it at its close. Stop: CBB close + its body, beyond the measuring-gap target
(placement O). Target: the CBB's open (O); variants 1R, time exit after 12 bars (O). B61b (LATE 37:45–
41:25): the biggest bar of a ≥ 30-bar leg (B); stop 2 ticks beyond close + body (B); target the CBB's far
extreme (B), so reward ≈ risk, Brooks's estimate 60%; variant a later stop entry (B). Gated by #12 ≥ 55%
(O); a B9-style score could gate B61b. Trials 5.

**B78 (also B78b). Second leg after a record counter-trend bar.** Basis: a record counter-trend bar is
followed by a second leg, not a V (B, OUT 0:49–6:39). Rule: bull trend context; a bear trend bar with the
largest body of the last 390 bars (O) = R. At the first k = 2 swing high after R, a good bear signal bar
within 3 bars (O) with a high below R's high → sell stop. Stop above the bounce high. Target: R's low −
0.5 × R's range (O); variant 2R. B78b: R also breaks below a ≥ 20-bar range (B). Overlaps B42, B70.
Trials 4.

**B85 (also B85b). Late-trend buy the close, single unit.** Basis: late in a still-strong trend "simply
buy a close" for a quick profit (B, LATE 9:32–10:55). Rule: late trend; the last 3 bars good bull trend
bars with overlap < 50% (O). Enter at the third close. Stop: below the first bar of the current P1 series
(B "the stop is still the same"); variant the last k = 2 swing low (B "tighter stop"). Target 1R (B) and
2R. Exit also by X75. One per leg (O). B85b: pre-budgeted scale-in, $50 at the close + $50 by a limit 0.5 ×
R20 (O) lower, same stop, exits X31/X31b; total ≤ $100 (O). 1R gated by #7. Trials 6.

**B86. Limit buy at the bears' breakeven close.** Basis: buy "at that close or one tick above" after
disappointment (B, LATE 25:42). Rule: a bear leg with an XC and disappointment; within 12 bars (O), buy
limit at XC + 1 tick (B). Stop: XC − 0.4 × R20 (O for B "three or four or five ticks"; variants 0.3, 0.5).
Target 1R (B "at least for a scalp"); variant 2R. Gated by #25 and #7. Trials 3.

**B87. Missed-by-a-tick reversal.** Basis: when the retest misses the close by a tick or two, "bears are
trapped" (B, LATE 27:43–36:34). Rule: an XC with disappointment; a later k = 1 swing low L within 20 bars
(O) with XC < L ≤ XC + 0.25 × R20 (O); the first good bull signal bar after L → buy stop. Stop below L.
Target 2R; variant the leg's measured move from XC (B). Related to B4/B5 but anchored at the close. Gated
by #25. Trials 2.

## 4. Exits catalogue (X)
Each exit is its own counted exit set on the named entries; "bench" = B4, B8, B12, B21 (one reversal, one
pullback, one breakout, one opening reversal; O). The default stays 2R + opposite-signal exit + 15:55.

| Id (merged) | Rule | Brooks basis | Run on | Trials |
|---|---|---|---|---|
| X1 (also X11) | exit after 3 consecutive opposite trend bars closing in their outer third, each ≥ 0.75 × R20; X11: entry bar closes as an opposite trend bar and the next is an opposite good signal bar → stop beyond it | three bars closing on their lows end the premise (OBR 55:29; POO 27:29) | bench | 8 |
| X10 | stop 1 tick beyond the extreme of the leg being reversed, not the signal bar; 2R on that risk | "the best stop" (POO 10:44; HTT 7:16) | B1, B4, B13, B14, B21 | 5 |
| X12 b–e | measured-move projection variants (section 1) | POO 5:39; MMV 10:14; TPAT 3:44:53 | B12, B41 | 8 |
| X20 | final flag: with-trend day (≥ 70% of closes on the trend side), after bar 48, ≥ 6 overlapping bars in ≤ 1.5 × R20; exit at the first close beyond it with the trend | "final bull flag… take profits" (EXPO 27:10) | B8, B12, B20 | 3 |
| X30 (also X30b) | in a fade, exit at the close of the first surprise bar against it; X30b also reverses into B41 | "I'm trapped" (SCO 16:26) | B13, B21, B40, B42 | 8 |
| X31 b, c | two-unit exits: X31 = both at unit 1's price (default in B40/B85b); X31b at the average price; X31c average price after a ≥ 2 × R20 bar against | SCO 40:22; LATE 12:47; PTS 45:32 | B40, B85b | 4 |
| X32 a, c, d | same entries with (a) 1R, (c) half at 1R + rest at 2R or 15:55, (d) stop only + 5 × R20 target | most traders do better swinging (SCO 9:18, 47:00) | B12, B20, B41 | 9 |
| X40 | once the entry bar closes, stop to 1 tick beyond it, unless it is a doji | TPAT 0:53:38 | bench | 4 |
| X41 (+ half at 2R) | stop beyond the day's extreme, then trail below each new higher k = 2 swing low; no target | trend-from-open trail (TPAT 3:13:08) | B20, B55 | 4 |
| X42 (also X42b) | take profit at the close of a climax bar in the trade's favour; X42b only a late CBB | "bulls take profits" (TPAT 4:47:31; CR 10:31) | B8, B12 | 4 |
| X50 | for the first 6 bars, stop 1 tick back through the CBB's breakout point | a failed breakout is an exhaustion gap (CR 0:24) | B8, B12, B20, B41 | 4 |
| X55 (also X55b) | 1/2 at 2R, 1/4 at 3R, last 1/4 trailed by k = 2 swings; from 15:00 exit on an opposite signal; X55b at 1 × / 2 × / 5 × R20 | his own scale-out, half/quarter/rest (B, HTT 11:59; PTS 1:05:07) | bench | 8 |
| X56 | if P1 starts the trade's way within 3 bars, drop the 2R limit and trail as X55 | "minimum profit is usually not the optimum" (HTT 9:18) | bench | 4 |
| X60 (k = 3, X60b) | leg 1 = leg 2 target; X60b half there, rest trailed by X55 | MMV 1:07–3:43 | B1, B4, B8, B30 | 12 |
| X61 | middle-of-range projection | MMV 7:55 (minor) | B12, B55 | 2 |
| X62 | at any MM target: exit all if ≥ 2 of the last 4 bars are dojis or opposite, else half and trail | MMV 12:25 | B12, B20, B41 | 3 |
| X65 | pure bracket: stop, target or 15:55 only; no early exit | SVS 8:10 | bench | 4 |
| X70 (+ half at 2R) | each new P1 series the trade's way moves the stop below its first bar; no target | "new strong breakout, raise the stop" (MC 31:35) | B8, B12, B20, B41 | 8 |
| X75 (also X75b) | if the entry bar or the next 2 disappoint, limit at entry; market exit at bar 6 (B "three, four, five, six bars"); X75b exit at the first close ≥ entry | LATE 14:23–15:29 | B20, B41, B80, B85 | 8 |
| X80 a, b, c | actual-risk targets: (a) 2 × AR (B); (b) half at 2 × AR (B), rest by X55; (c) 1 × AR for second entries (B), 2 × AR otherwise; floor max($0.10 (B), 0.5 × R20) | "I always base profit targets on my actual risk" (PTS 6:32) | bench | 12 |
| X81 (also X81b) | exit a short on the 2nd up attempt (high 2); X81b also reverses into a 1R long | "a high 2 triggers, I exit my short" (PTS 34:51) | bench | 8 |
| X85 | at each close, stop to below that bar's low; target 1R | no-pullback scalp (CH 51:20) | B8b, B96, B99 | 3 |
| X86 (+ half at 2R) | stop to below each good bull bar ≥ 1.0 × R20; no target | strong-bar trail (CH 54:09) | B8, B12, B41 | 6 |
| X87 (also X87b) | in P3, exit at 1 tick above the last swing high; X87b at the TCL | weak channels: take profits at new highs (CH 43:18) | B96, B99 | 4 |

## 5. Filters catalogue (F)
Each filter is an on/off variant on the named setups.

| Id (merged) | Rule | Brooks basis | On | Trials |
|---|---|---|---|---|
| F1 | signal within 0.5 × R20 of the 60-minute EMA | the 60-minute EMA as a level (OBR) | B13, B14 | 2 |
| F10 (also F10b) | skip the first reversal if ≥ 3 of the last 4 bars are big (≥ 1.0 × R20) trend bars against it; F10b also after 2 big bars in 3, or 6 bars without a close the trade's way | "four big bear bars closing near their lows" (POO 32:38; TPAT 4:43:35) | B13, B14, B21 | 6 |
| F12 (also F21 = F12b, F21c) | F12: no bear bar in bars 1–9 (B) → no short target > 1R before bar 18, skip B16 fades; F21: ≥ 3 (B "three four or five") big bull bars (≥ 1.0 × R20, body ≥ 50%) in bars 1–6; F21c: only the side with more good signal bars in bars 1–24 | POO 14:21; EXPO 22:38; SVS 7:22 | B13, B20, B21; F21c also B75 | 7 |
| F13 | the last 3 opposite bars before the signal have shrinking bodies | POO 25:26 | B13, B21 | 2 |
| F14 (+ strict) | skip a buy whose signal high is < 0.5 × R20 below the EMA; strict: also after ≥ 3 EMA failures in 24 bars | "failing at the moving average" (POO 43:46) | B13, B21 | 4 |
| F15 | dominant reversal day: low in bars 1–18 after a ≥ 3 × R20 sell-off, then above bar 1's open → no shorts; longs capped at the pre-sell-off high + 0.5 × R20 | "unlikely to come back down" (POO 35:24) | B13, B21 | 2 |
| F20 | daily inertia: bull inertia → longs only in bars 1–24; bear inertia → shorts only; TR daily → counter-move targets capped at the open ± 0.25 × R20 and B12 blocked | EXPO 10:15–15:52 | B12, B13, B20, B21 | 4 |
| F30 | prior day's last 12 bars span ≤ 2.5 × R20 → an opening breakout needs a second good bar; enter at its close | SCO 19:35–21:26 | B20, B41, B12b | 3 |
| F31 | ≥ 20 bars (B; variant 30, B) with highs below the EMA → skip buys within 0.5 × R20 of it; allow B42 shorts | SCO 50:43 | B4, B8 | 4 |
| F32 | order type by open type: TR open (#21) → block stop-entry breakouts until a surprise bar or strong run; other opens → block B40 | SCO 24:28, 41:40 | B11, B12, B20, B40 | 4 |
| F40 (also F11, F40c) | after a climax, or ≥ 5 trend bars ending in a big bar, block same-side entries for 10 bars (B; 12 after a 2nd climax); F11, narrower: no stop entry beyond a big bar that is the 5th or later of the leg (B); F40c also after a record run (#14), for 20 bars (B) | TPAT 4:47:31; POO 16:52; OUT 11:37 | B8, B12, B41; F11 on B8, B20 | 6 |
| F41 | a counter-trend signal needs bar strength S1 ≥ 1.0 (B), S2 ≥ 3, S3 ≤ 0.5; skip big dojis and tiny reversal bars | TPAT 1:14:44, 3:55:10 | B1, B4, B21, B53 | 4 |
| F42 | skip doji signal bars near the EMA in bars 43–54 (B, "10 to 11" Pacific), or with a flat EMA mid-range, or counter-trend in trend context | TPAT 2:55:33, 3:07:12 | B1, B4, B13 | 3 |
| F43 (+ fade variant) | barbwire: ≥ 3 of 4 bars ≥ 1.0 × R20 overlapping ≥ 50% with the EMA through ≥ 2 → no stop entries until a close 0.5 × R20 outside; variant: fade the first breakout | "most breakouts from barbwire fail" (TPAT) | B7, B12 | 3 |
| F44 | skip a second entry whose price beats the first entry's by > 0.1 × R20 ("good fill, bad trade") | TPAT 4:42:39 | B14, B21b, B30b | 3 |
| F51 (also F51b) | ≥ 3 (B "three in a row") new-extreme trend bars with bad follow-through in 12 bars → TR day: block breakouts that way, cap targets at 1R; F51b channel form | CR 4:58; MMV 4:29 | B8, B12; F51b on B8 | 3 |
| F55 (also F55b) | direction by phase: P1/P2 with-trend only; P3 counter-trend 1R only; P4 top/bottom third only, target ≤ 1R or the middle; F55 uses S1–S4, F55b P1–P4 | HTT 0:54; MC 42:36 | bench | 8 |
| F56 | doji signal, or a ≥ 1.5 × R20 opposite bar just before it → only ≥ 2R targets | HTT 8:18 | B40, B41, B42 (1R) | 3 |
| F60 | with-trend pullback entries only if leg 1 was an SBO or strong run with no good opposite signal bar | "lots of bull bars, no bear bars" (MMV 1:32) | B4b, B8, B30 | 3 |
| F65 | ≥ 2R targets only for good signal bars on the trade's side of the EMA; decent bars → 1R only | SVS 7:56 | B12, B75 | 2 |
| F70 (also F50, F70b) | F50: CLS ≥ 0.5 → block with-trend stop entries, cap at 1R, allow fades; F70 adds SCS ≥ 0.5 (two stages); F70b also fires on 3 good opposite bars | CR 1:07; MC 34:21 | B8, B41 | 6 |
| F75 | momentum loss after a late strong run: ≥ 2 of 3 bars tailed or small-bodied and shrinking → limit entries only, 1R | LATE 10:31–11:46 | B85 | 1 |
| F80 | in P4, TR opens or TR daily days: no buys above the lower third, no sells below the upper third of the prior leg | PTS 39:34 | B13, B40, B60 | 3 |
| F81 (also F81b) | TTR on → block stop and close entries (except B92); F81b fires after 4 barbwire bars | PTS 43:29; CH 24:46 | B7, B12 | 4 |
| F85 (also F85b) | no signal on the 10:00 report bar (or 14:00 on FOMC days); first allowed 2 bars later (B "a bar or two"); F85b blocks 10:00 every day | CH 32:08 | B13, B20 | 4 |

## 6. Conflicts between sources: test head to head
Each pair runs on the same entries and days; the data decides.
1. **Stop placement.** Beyond the signal bar (default; OBR 34:56) vs beyond the swing extreme (X10; POO,
   HTT) vs a wider first-entry stop for "another push down" (B90). Measurement #27 maps the trade-off first.
2. **Target size.** 2R on initial risk (default, HTT) vs 1R scalps when confident (SCO; PTS's 60% rule) vs
   2 × or 1 × actual risk (X80) vs measured moves (X12, X60) vs his scale-out (X55). #7 decides whether any
   1R version can clear ETF costs at all.
3. **Bar 18 vs bar 24 for the 90% figure (and 15 vs 16 for 80%).** OBR/EXPO say bar 18; SCO says "first
   two hours" (bar 24). #1 reports every n; B12 uses 18 (a bar-24 variant would be a new counted trial).
4. **B60 fade vs B71 breakout** after a big down–big up (CR vs MMV), on the same #13 events.
5. **F56 vs F65.** Weak signal → swing only (HTT) vs only good signals may swing (SVS), same entries.
6. **Second-entry odds: 60% vs 50%.** OBR and PTS (second entry ≈ 60%) vs POO ("everything that looks
   good only has a 50% chance"; patterns work 40–60%). #15 measures; treat 60% as an upper bound.
7. **Scaling in vs our guardrails.** Brooks adds size after a trade goes against him (B40, B85b, X31, the
   B7c double-up). Ours only in pre-budgeted form: all units share one stop and total ≤ $100 from the
   first entry's stop; anything else is out, and the daily 1% stop and 10% halt never loosen.
8. **Buy the close vs wait for the close and use a stop.** Close entries in spikes (B41, B20b; SCO, MMV) vs
   stop entries beyond closed bars (TPAT ch. 8). Momentum (B41) vs value (B8): Brooks predicts momentum
   has the higher win rate and larger risk (MC 31:10).
9. **Opening pressure.** F12 (no bear bar in bars 1–9, POO) vs F21 (3–5 big bull bars, EXPO); and F20
   (buy early sell-offs after bull days) vs fading strong opens (B16, B21).
10. **Strong-breakout share.** 5% / 95% (PTS) vs 5–10% / 90% (HTT). #15 reports it by phase.
11. **Order type on the open.** Our default stop entries vs "stop entries are the wrong tool" on
    trading-range opens (SCO; F32, B40). Entry offset 1 cent vs 0.1 × R20 (TPAT) as one shared variant.

## 7. Suggested test order (a suggestion; the research thread decides)
Favours clear definitions, enough trades, swing-size targets (scalps likely fail ETF costs) and Brooks's
strongest stated probabilities. Run the section 2 measurements first; drop a rule whose base rate fails.
1. **B12** 18-bar breakout, range-height target: the clearest rule, up to one a day per ETF, his 90%.
2. **B14** second entry at yesterday's high/low (as C15 variants): his ~60%, 2R, close to C15's code.
3. **B31** fade back to the open on trading-range daily days: 60–70% claim; the target is a fixed level.
4. **B75** one bracket swing a day: fully mechanical, about one trade a day, swing target, his 90%.
5. **B20** trend from the open with the X41 trail: rare (~20% of days) but swing-size by construction.
6. **B21 / B21b** opening climax reversal with the X10 stop: rests on his 80% opening-reversal figure.
7. **B30** opening EMA flag on gap days: tight definition, measured-move target, gap split per ETF.
8. **B71 vs B60** on the same climax pairs: settles a direct contradiction, backed by the SBO 60/40.
9. **B50** first EMA test after 20 gap bars: with-trend, objective trigger, target the trend high.
10. **B4 / B5 with X10 and X80**: already coded; his stop and actual-risk targets are cheap to add.

## 8. Trial count
After merging, before timeframes and before ETF groups (sums of the "Trials" figures above):

| Part | Trials |
|---|---|
| Setups, full form with listed variants (45 setups) | 164 |
| Scan form, one per setup | 45 |
| Mechanics variants (entry offset 1; B57 on 5 bases; expiration-day flag on B21, B30) | 8 |
| Exit sets (24 exits) | 143 |
| Filter switches (25 filters) | 94 |
| **Total per timeframe** | **454** |
| **× 3 timeframes (5, 15, 60 min)** | **1,362** |

If the 11 opening setups (bars 1–36) stay 5-minute only, as the research's O1–O5 do, the total is about
1,230. Of the 454, 36 (B1–B9, 18 versions × 2 forms) are already coded. ETF-group splits, follow-vs-fade
choices and `-nomacro` copies multiply further and are counted when run. **The Benjamini-Hochberg
correction (q ≤ 0.05) must use the full count of every trial in `trials.jsonl`**, including the earlier
stage-1 tests, so each later test makes the earlier ones harder to pass. Measurements are not trials.

## 9. Overlap with the existing research rules
- **C15** (failed breakout of the prior day's extreme) is the family of **B14** and of **B21** at
  yesterday's level; both are counted as C15 variants, not a new family.
- C02 (opening range breakout) ↔ B11, B12; C16 (opening drive) and C05 (trend day) ↔ B20 and #3; C07
  (three bars) ↔ B8, B41; C14 / C09 (inside day, NR7) ↔ B7; C08p (VWAP pullback) ↔ B50 (EMA instead of
  VWAP); C10 / C13 (late-day drift) ↔ B55 and #28; C12 (lunch reversal) ↔ B31.
- Research O1 = B12 scan form; O2 = B15's 18-bar form; O3 = the B16 fade (#4); O4 = B20 with F21's bar
  count; O5 = F20 daily inertia. Its "open facts" report already covers measurements #1–#5.
- B1–B9 are coded as 18 versions; the added variants B1c, B5c–e, B7c, B56b and B8b are not coded yet.
