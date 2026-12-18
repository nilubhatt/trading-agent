# Combined desk v1: several strategies at once, a selector picks by kind of day (pre-registered Dec 18 2026)

Written and committed BEFORE any combined test. Nothing below changes after a result; a fail is final.
A new mix, a new selector or a new pass bar needs a new page (desk v2) and counts every trial so far.

## Why

Nil, Dec 16: "there won't be any one strategy that works all the time.. it will always be a mix of
strategy that work on different instruments at different times". Dec 18: asked whether we ever built a
mix of everything learned, then "Then build it" for the combined desk. Every rule so far was tested on its
own (rules/strategies-in-context.md); this page tests the first mix, judged as ONE portfolio.

## Honesty notes (read before the result)

- The mix below was chosen AFTER seeing each part's own 2016-2024 result (the Dec 17-18 pages). That is
  selection on the same years. So the deflated Sharpe counts every trial in research/patterns/trials.jsonl
  plus this page's family, and the mix has to beat its own best part, not just make money.
- Putting failed rules together rarely makes a winner. The test is built to say so plainly if it doesn't.
- The selector uses only what is known at 09:30 ET: completed prior sessions and today's first open.
  The dated news-shock list in research/ordinary.py is hindsight and is NOT used.

## The mix (index ETFs only; each part exactly as registered on its own page, code unchanged)

| Part | Strategy (version) | ETFs | Its own page |
|---|---|---|---|
| Noise-band breakout | noise_band_breakout (band_vwap) | SPY, QQQ | strategies/noise_band_breakout |
| Trend-day repeat | trend_repeat (pct) | SPY, QQQ, IWM | strategies/trend_repeat |
| H2/L2 with the daily trend | h2_trend_pullback (daily) | SPY, QQQ, IWM | strategies/h2_trend_pullback |
| Early-extreme reversal | early_extreme_reversal (mid) | SPY, QQQ, IWM | strategies/early_extreme_reversal |

Left out: late-day range breakout (lost in 7 of 9 years), gap-day EMA (21 trades in 9 years), climax-range
fade (failed review), sector and commodity ETFs (senior expert set them aside for 5-minute rules).
New parts join by adding a line to the desk file (config/desk/desk-v1.json is this page's file; a later mix
gets its own file and page), with no code change.

## Kind of day, per ETF, decided at 09:30 ET (research tool trading_agent/day_kind.py)

Inputs per ETF from completed sessions only: daily true range; ATR = mean true range of the 14 sessions
ending yesterday; today's first 5-minute open.

- gap_atr = |today's open - yesterday's close| / ATR
- NR7 = yesterday's range was the smallest of the last 7 sessions' ranges
- inside = yesterday's high <= the day before's high and yesterday's low >= the day before's low
- trend day = yesterday |close - open| >= 0.75 x ATR and it closed in the outer 20% of its range in that direction
- wide day = yesterday's true range >= 1.25 x the ATR of the 14 sessions before it
- SPY shock (applies to all three ETFs): SPY's prior range >= 2.5x its mean range over the 20 sessions before,
  or SPY opened 1.5% or more from its prior close (the same rule as research/ordinary.py's price shock)

The first that holds names the day:

1. **shock**: the SPY shock rule.
2. **trend_likely**: gap_atr >= 0.5, or yesterday was NR7, or yesterday was an inside day.
   (Brooks: large gap openings often lead to trend days; Crabel: NR7 and inside days come before range expansion.)
3. **range_likely**: gap_atr < 0.25 and yesterday was a trend day or a wide day.
   (Brooks 42C: after a trend day, most next days go sideways in two legs; after a range day a strong break fails often.)
4. **neutral**: everything else.
5. No kind (fewer than 21 completed sessions): no new entries.

## The selector (rule table rows for the index group, first match decides)

| Kind | May trade |
|---|---|
| shock | noise_band_breakout only (it trades only once price leaves its band, i.e. a one-way day; Nil Dec 17: sit out very volatile days unless it is just going one way) |
| trend_likely | noise_band_breakout, trend_repeat, h2_trend_pullback |
| range_likely | early_extreme_reversal |
| neutral | noise_band_breakout, h2_trend_pullback, early_extreme_reversal |
| no kind | nothing |

The rows use the engine's own rule-table code (rulebook.py) with the feature "regime" set to the kind,
so the same table could later be signed and used live without new code.

## Risk, sizing, costs (the same rules as live trading)

The live engine with settings v5: risk gate, 1% day stop, 10% drawdown halt, sit-out rule, the Dec 16
lessons (one index bet per direction, fill drift close, cost share skip, no entries 30 min before to 10 min
after releases), fill buffer, spread, fees, stop slippage. Releases fed in history: scheduled FOMC days at
14:00 ET (research/calendar.py) and the weekly releases the engine already knows from the date.
One position per ETF at a time (whichever allowed part signals first takes it).
Size: risk 0.05% of the account per trade (Nil, Dec 18), whole shares, hard cap 30 trades a day.
One fresh $100,000 account a year; design years 2016-2024 only; the 2025-2026 vault is not read.

Exits are one set for the whole index group (the engine sets exits per group, not per part), so two
desk versions are registered:

| Version | Exits |
|---|---|
| desk_open | stop never moves, no profit target, no lock (exactly how 3 of the 4 parts were tested; parts close themselves or at the close) |
| desk_pct | the same plus a fixed target at 2R = 0.1% of the account (Nil's Dec 18 numbers; how trend_repeat was tested) |

## What is run (all on the same history, costs and risk rules)

- The two desk versions (selector on).
- The same mix with no selector (every part allowed every day), under each exit set: does the selector add anything?
- Each part alone, with the same events and exits: the parts to beat.
- Leave-one-out desks (desk minus one part) under each exit set: what each part adds or repeats.
- Contribution of each part inside the desk (its own trades' net).
- SPY buy-and-hold on the same fresh $100,000 each year (reported, not a pass rule: a desk risking 0.05%
  per trade and flat every night is not expected to match a fully invested year).
- desk at $10,000 (risk $5 a trade, notional cap $10,000): reported to show it works mechanically.
- A check that every fill and exit price lies inside its bar (allowing spread, fees and stop slippage),
  that no entry was filled at or past its own stop, and the usual invariants (no overnight, no entry after
  the day stop or halt, no trade over budget).

## Pass rules (each desk version on its own; all must hold)

1. Net profit after all costs over 2016-2024.
2. Made money in at least 70% of the 9 years.
3. No single year makes more than half of the total net profit.
4. Beat random entries in at least 95% of 200 draws (same number of trades, a random SPY/QQQ/IWM design
   day, a random bar 10:05-14:30, a random way, same hold, same notional, same costs).
5. PBO across the family {desk_open, desk_pct, no-selector open, no-selector pct} (daily P&L) under 0.2.
6. Deflated Sharpe at least 0.95, counting every trial in research/patterns/trials.jsonl plus this family.
7. Random-walk gate: on the random walk with jumping daily volatility it must NOT beat random 95%.
8. The mix adds: its net AND its daily Sharpe are at least those of its best single part under the same exits.
9. Clean: every fill and exit inside its bar, no entry at or past its own stop, invariants clean.

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026) only with Nil's yes, then paper
only on his signature. Nothing here touches the live settings or the signed rule table.
A fail is final for this mix and selector.

## Result (Dec 18 2026, run 50270724146): FAILED, final

Both desk versions failed 3 of 9 pass rules: deflated Sharpe (desk_open 0.30, desk_pct 0.22; needs 0.95
with 3,493 trials counted), "the mix adds" (desk_open $9,913 vs the noise-band breakout alone $11,886;
desk_pct $7,469 vs $9,796) and "clean" (2 QQQ trades risked $50.81 and $58.93 against the $50 budget:
the open gapped past the sizing price; no fill or exit outside its bar, none at or past its own stop).
They passed the rest: net positive, 8/9 years up (desk_open) and 7/9 (desk_pct), beat random entries in
100% of 200 draws, PBO 0.05, honest on the random walk, no year over half the total, no day stops or halts.

What it shows: the noise-band breakout carries the desk ($10.9k of the $9.9k; the other three parts
together lost about $1k inside it). The selector helped the mix (desk $9.9k and 8/9 years vs the same
mix every day $7.1k and 5/9) and turned the noise band's 6/9 years into 8/9, but did not beat it on net
or Sharpe. Taking trend_repeat out would have made more ($10.8k), so it repeats nothing useful here.
SPY buy-and-hold on the same fresh $100,000 each year made about $141k over the 9 years.
A $10,000 account works mechanically ($983 over 9 years, 9/9 years up).
Full report: knowledge-base/research/patterns/combined-desk-v1-v1-2026-12-18.md. No re-tuning: a desk with
a different mix or selector, chosen after this result, needs its own page and carries every trial so far.

## How a new part joins (Nil, Dec 18: "Wait from the nightly build")

No second mix is chosen from the v1 result. The desk waits for new strategies from the senior expert's
nightly list (knowledge-base/sme/ranked.md). When one is tested on its own and passes or comes close
(net positive and beats random entries in at least 95% of draws, under its own pre-registered page):

1. Write a new desk page and desk file (desk-v2, v3, ...) BEFORE any combined run: the v1 mix plus the
   new part, which kinds of day it may trade, and the same pass rules as v1. The page names the new part
   and why, and says that the rest of the mix and the selector are unchanged from v1.
2. Run `research combined --config config/desk/desk-vN.json` (pattern research workflow, action combined).
3. The deflated Sharpe counts every trial so far. A pass earns the 3 reviewers; the vault run needs Nil's
   yes; anything live needs his signature.
