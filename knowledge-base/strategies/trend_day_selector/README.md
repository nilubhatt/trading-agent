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
