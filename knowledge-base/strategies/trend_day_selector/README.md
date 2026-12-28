# Before-the-open trend-day selector, then trend-from-the-open on flagged days (written Dec 28 2026, before any run)

Nil, Dec 28 2026: "Yes, test trend days" (the ranked list's item 10, "Before-the-open strong-trend-day selector",
which waited on his word: knowledge-base/sme/ranked.md). SPY, QQQ and IWM only, no leveraged funds, flat by the close,
his 1% day stop. Design years 2016-2024 only; 2025-2026 stay locked. Counted under the fresh test count; the old
count is quoted beside every result. Nothing live changes.

## Why this is not a retry of what failed

The trend-day pullback, trend_repeat and trend_repeat free judged the day at 10:30 from its own shape, and the Dec 17
chop test showed that 10:30 one-way label does not predict the rest of the day. This selector uses only what is known
before 09:30 (the prior sessions and the opening gap), and it is judged first as a prediction, on years it was not
chosen on, before any trade result is looked at. The entry is the list's B20 trend-from-the-open entry, not the
pullback rule.

## What a strong trend day is (the thing to predict)

Open to close (09:30 open to the 16:00 close) moves at least 1%, and the close is in the outer fifth of the day's
range on the side of the move (top fifth for an up day, bottom fifth for a down day).

## Step 1: the selector (inputs known before 09:30)

D = average true range of the 14 sessions before today. Four candidate rules, fixed now:
- S1, big gap: |today's open / prior close - 1| is at least 0.5 x D / prior close.
- S2, coiled: the prior day was an NR7 (smallest range of the last 7) or an inside day.
- S3, wide prior day closing at an end: the prior day's range was at least 1.5 x D and its close was in the top or
  bottom tenth of that range.
- S4: S1 or S2.

Pick the one with the highest lift (strong-trend-day rate on flagged days over the base rate) on 2016-2020, pooled
over the three funds, among those flagging at least 60 fund-days. Judge only that one on 2021-2024:
- lift at least 1.2, and
- its flagged days are strong trend days more often than the same number of randomly chosen days of the same fund and
  year in at least 95% of 1,000 draws.

The selection uses prediction rates only, never trade results.

## Step 2: the trade, on flagged days only (the selected rule, 2016-2024)

5-minute bars. R20 = average range of the prior session's last 20 bars.
- Signal: the first of bars 1-3 (09:30-09:45) with range at least 1.5 x R20, closing in the direction of bar 1 and in
  its outer third that way (a good signal bar).
- Entry: a stop order 1 cent beyond the signal bar (above its high for a long); filled when a later bar trades through
  it, by bar 12 (10:30) at the latest, at the trigger or the bar's open if it opened past it, plus half the spread.
- Stop: 1 cent beyond the day's opposite extreme at entry. Trail: move it 1 cent beyond each new confirmed swing low
  (long; swing high for a short), a bar with 2 bars on each side not lower, once those bars are done; never loosen.
  Stop fills at the stop or the bar's open if it gapped past, with the fund's stop slippage.
- Exit: the stop or the 15:55 open.
- Size: $250 of risk per bet (0.25% of the account). Same-direction entries in the three funds on one day count as one
  bet, the $250 split across them. At most $33,333 a fund ($100,000 in all), trimmed to fit.
- Control (reported, counted, not a pick): the same entry on every day, with no selector.

## Pass rules

Step 1 as above. Step 2: net profit after costs; up in at least 7 of 9 years; beats the same entry on random days
(same fund, same number of days a year) in at least 95% of 200 draws; deflated Sharpe at least 0.95 under the fresh
count; PBO under 0.2 across the step 2 versions.

## Trials

S1-S4, the trade on the selected rule and the control: 6 under the fresh count.

## Reported

Base rate and each rule's lift on 2016-2020 and 2021-2024. For the trade: $ a day against Nil's $250, years up, green
days, worst drop, worst day, days losing over $1,000 (his 1% day stop), win rate, longs and shorts apart, and the same
beside option 2 as it runs now (QQQ pair $200, hold $33,333 a fund).

## Result of version 1 (Dec 28 2026, report knowledge-base/research/patterns/trend-selector-2026-12-28.md)

Nothing passed. Strong trend days were 15.2% of fund-days in 2016-2020 and 23.5% in 2021-2024. S3 had the best lift on
2016-2020 (2.03, 120 days) and none on 2021-2024 (0.97; beat random 33%). S1, the big gap, went from 1.32 to 1.05.
The trade on S3 days lost $43 a month (2 of 9 years up); the control on every day lost $27 a month. Fresh count 44.

# Version 2, with Nil's inputs (written Dec 28 2026, after version 1's result and before any run of version 2)

Nil, Dec 28 2026: "Doesn't the news and the previous few sessions trends contribute to telling the trend early?"
Version 1 is not changed or re-scored. This is its own version, counted on its own. Same strong-trend-day label, same
funds, same design years, 2025-2026 locked.

## Prediction time and inputs (three groups, each timed by when it was public)

The prediction is made at 10:00 ET, so that the day's first half hour can be one of the groups. D = 14-session ATR.
- P, previous sessions (known at the prior close): prior day's open-to-close move, 3-day and 5-day moves (each over D),
  prior range over D, NR7 or inside day, prior close location in its range, number of strong trend days in the last 5
  sessions, D against its own 100-session median, and the 100-day up-trend or down-trend state at the prior close.
- N, news and the open (known by 09:30): |gap| over D; CPI, jobs report (both 08:30) or scheduled FOMC (14:00, known
  in advance) that day; mega-cap tech earnings filed before the open or after the prior close; GDELT news surges and
  build-ups from the days before (research/news.py, timed to the day before the session); and a flag for sessions with
  no news counts. Pre-market trading itself is not in our history, so the gap stands for it.
- T, today so far (known at 10:00): |09:30 open to 10:00| over D, range so far over D, efficiency of the first six
  5-minute closes, and how far the 10:00 price sits from the middle of the range so far. Caution: T is close to the
  10:30 one-way label that failed on Dec 17; it is here so its share can be measured, not as a retry on its own.

## Model and versions (5 predictors)

Logistic regression on standardised inputs (small L2 penalty, fixed now), fit once on 2016-2020 pooled over the three
funds: P alone, N alone, T alone, P+N (before the open), and P+N+T (all). A day is flagged when its predicted chance is
in the top 20% of the 2016-2020 fitted chances (threshold fixed on those years). Judged on 2021-2024 only: lift at
least 1.2 against 2021-2024's own base rate, and the flagged days beat the same number of random days of the same fund
and year in at least 95% of 1,000 draws. Each version's lift and AUC on 2021-2024 are reported, which shows what each
group adds on its own. The trade uses P+N+T.

## Trade (2 versions)

- TRADE: on P+N+T flagged days, in the direction of the 09:30-10:00 move, buy (or sell short) at the 10:00 bar's open
  plus half the spread; stop 1 cent beyond the day's opposite extreme of 09:30-10:00; trail 1 cent beyond each new
  confirmed swing (2 bars each side), never loosened; exit at the stop or the 15:55 open. $250 risk a bet, split across
  same-day same-direction funds, at most $33,333 a fund. Results shown for 2016-2020 (the model's own years) and
  2021-2024 (unseen by the model) apart, as well as in total.
- CONTROL: the same 10:00 entry on every day (reported, counted, not a pick).

## Pass rules

The P+N+T predictor passes on 2021-2024 as above, and the TRADE: net profit after costs; up in at least 7 of 9 years;
beats the same entry on random days (same fund, same number of days a year) in at least 95% of 200 draws; deflated
Sharpe at least 0.95 under the fresh count; PBO under 0.2 across TRADE and CONTROL.

## Trials

5 predictors and 2 trade versions: 7 under the fresh count. Reported beside option 2 as it runs now, against Nil's
$250 a day, with worst drop, worst day and days losing over $1,000.

## Result of version 2 (Dec 28 2026, report knowledge-base/research/patterns/trend-selector2-2026-12-28.md)

The prediction works on unseen years; the trade does not pass. Fresh count 51 (old count on record 3,559).
- 2021-2024 (not used to fit): previous sessions alone AUC 0.68, lift 1.60, beat random 100%; before the open (P+N)
  AUC 0.67, lift 1.61; all three AUC 0.68, lift 1.60; first half hour alone AUC 0.57, lift 1.26; news and the open
  alone AUC 0.50, lift 1.02 (no help). Largest weights: number of strong trend days in the last 5 sessions (+),
  volatility against its own median (+), the 5-day and 3-day moves (-, so after falls), the down-trend state (-), the
  first half hour's range (+). In short, trend days cluster after other trend days, in volatile and falling markets.
- News data was thin: GDELT counts exist for 2 of 10 themes (iran, russia_ukraine) from 2017; the CPI and jobs release
  days were not fetched, so those inputs were empty; big-tech earnings 792 filings. The news group was not judged fairly.
- TRADE (10:00 entry on flagged days, $250 a bet): +$10,191 over 9 years ($94 a month, $5 a day), 1,629 trades,
  7 of 9 years up, 2016-2020 +$4,630, 2021-2024 +$5,561, worst drop -$3,099, no day over -$1,000, beat random 96%.
  Failed deflated Sharpe (0.32) and PBO (0.48). CONTROL (every day) +$5,365. With option 2: $62 a day against $57.

# Version 3, the news group with the missing free data (written Dec 28 2026, before any run of version 3)

Why: version 2's news group ran with GDELT counts for only 2 of 10 themes and no CPI or jobs release days, so it was not
a fair test. Version 3 reloads the free sources (bls.gov release archives; GDELT DOC 2.0 for every theme it returns)
and runs the news group again. Nothing else changes: same label, funds, model, penalty, top-20% threshold, fit on
2016-2020 and judged on 2021-2024.

How much a second look at 2021-2024 can carry: those years were already used once to judge this predictor (version 2),
and the news group failed there. A pass now is weaker evidence than a first look, because the inputs were rebuilt after
seeing that result. So version 3 must pass two things on 2021-2024: the news group alone (lift at least 1.2 and beat
random in at least 95% of 1,000 draws, as before), and adding it to the previous-sessions group must raise the AUC by
at least 0.01 over previous sessions alone. Either way the real proof is paper trading; 2025-2026 stay locked.

Inputs of the news group, each timed by when it was public: |gap| over D; CPI and jobs report that day (08:30); a
scheduled FOMC day (14:00, known in advance); mega-cap tech earnings before the open or after the prior close; the
number of GDELT themes with a surge, and with a build-up, in the days before (research/news.py); a no-news-counts flag.

Trials: news alone, and previous sessions + news: 2 under the fresh count.

# Version 4, the predictor as a filter on an opening-range breakout (written Dec 28 2026, before any run of version 4)

Why: every earlier trend-day rule made money on real trend days and lost it on look-alike days. This takes the
before-the-open predictor of version 2 (previous sessions + news and the open, the P+N weights fit on 2016-2020,
frozen, top-20% threshold) and trades only the days it flags. Brooks: on a trend day a breakout of the opening range
usually keeps going; on a range day it usually fails. The opening-range breakout has not been tested on the index funds
on predicted days; the only opening-range rule run before (orb_placeholder, on sectors, every day) is not changed.

The entry (SPY, QQQ, IWM; 5-minute bars):
- Opening range: high and low of 09:30-10:00.
- Signal: the first 5-minute close above the range high (long) or below the range low (short), between the 10:00 and
  the 11:55 bars; enter at the next bar's open plus half the spread.
- Stop: 1 cent beyond the other side of the opening range; trail 1 cent beyond each new confirmed swing (2 bars each
  side), never loosened; stop fills at the stop or the bar's open if it gapped past, with the fund's stop slippage.
- Exit: the stop or the 15:55 open. One trade a fund a day.
- Size: $250 risk a bet, split across same-day same-direction funds, at most $33,333 a fund.
- Control (reported, counted, not a pick): the same entry on every day.

Weight of 2021-2024 here: the predictor was judged on those years in version 2, but this entry has not been run on any
year; its results on 2021-2024 are reported apart from 2016-2020.

Pass rules: net profit after costs; up in at least 7 of 9 years; beats the same entry on random days (same fund, same
number of days a year) in at least 95% of 200 draws; deflated Sharpe at least 0.95 under the fresh count; PBO under 0.2
across the trade and its control; and positive on 2021-2024 on its own.

Trials: the trade and its control: 2 under the fresh count. Reported against Nil's $250 a day, alone and with option 2.
