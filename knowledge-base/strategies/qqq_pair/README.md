# QQQ pair: noise-band breakout and the Brooks hourly pattern as one strategy (pre-registered Dec 22 2026)

Written and committed BEFORE this test runs. Nothing below changes after a result; a fail is final.

## Why

Nil, Dec 22 ("ok" to testing the two together on QQQ). Both entry sets beat random entries in 100% of draws on
the unseen years 2019-2024 in exits round 1 (knowledge-base/strategies/exits_round_1/README.md), but each alone
was too small and noisy to pass the luck checks: noise-band $1,768 a year (4/6 years up), Brooks hourly $861 a
year (5/6). Nil's rule: "a couple of strategies and a couple of instruments that work... day in and day out".
Both made most of their money on QQQ.

**How far this can be trusted, said up front:** 2016-2024 has now been looked at for both parts, and their exits
below were chosen from those years (the exits round's own walk-forward picks). So this test can at best say
"worth a forward proof". It cannot by itself show an edge; only new data can (the locked 2025-2026 years once,
then paper trading).

## The rule (QQQ only, 5-minute regular-hours bars)

Entries (unchanged from their first tests):
1. **NB**: noise-band breakout, band_vwap version (strategies/noise_band.py), run by the live engine on QQQ
   alone. R = entry minus its first stop (the band/VWAP level).
2. **BH**: Brooks confluence B9a on 60-minute bars (research/brooks.py, scan form: the first signal of the day,
   entered at the open of the next 60-minute bar). R = entry minus the signal's own protective stop.

Exits (the pair the exits round's walk-forward picked for each part in its last year):
- NB: stop 1R below (above) entry, no target, out at 15:55 (pair E3).
- BH: no stop, out at 15:55 (its own exit, pair E0), sized as if risking 1R.

Combining (one QQQ position at a time):
- Entries in time order through the day. While a position is open, any new entry of either part is skipped.
- Both enter at the same bar the same way: one trade, with NB's stop and exit.
- Both enter at the same bar opposite ways: no trade on either.
- At most one NB entry and one BH entry a day (each part's own limits as first tested).

Size: risk 0.05% of the account on R (Nil, Dec 18), whole shares, $50,000 notional cap. One fresh $100,000
account a year. Costs as in the exits round simulator (half spread each way, stop slippage, SEC and FINRA fees).
Not modelled: the 1% daily stop and the fill-drift and cost-share lessons. Design years 2016-2024 only;
2025-2026 stays locked.

## Pass rules (judged on 2019-2024, the years the exits round treated as unseen)

1. Net profit after all costs.
2. Made money in at least 70% of the 6 years (5 of 6).
3. Beat random entries in at least 95% of 200 draws: the same number of trades per year, a random QQQ day of
   that year, a random entry bar 10:00-15:30, a random way, the same exit kind and the same R in % of price.
4. Deflated Sharpe at least 0.95 on daily P&L, counting every trial in trials.jsonl plus this one.
5. PBO under 0.2 across the three: the pair, NB alone on QQQ, BH alone (daily P&L, 2016-2024).
6. Random-walk gate: the same procedure on the random walk must NOT beat random entries in 95% of draws.
7. At least 300 trades in 2019-2024.
8. The pair beats each part alone on 2019-2024 in net dollars (otherwise combining adds nothing).

Reported as well: dollars a year at 0.05% risk, years up, share of green days (of days with a trade), trades a
year, worst drop, 2016-2018 results, and the overlap (days both signal, entries skipped because a position was
open, same-bar agreements and clashes).

A pass earns the 3 independent reviewers, then ONE vault run (2025-2026), then paper trading only on Nil's
signature. Nothing live changes in this test.

## Result (Dec 22 2026, run 50979455657): FAILED (deflated Sharpe, PBO), final for this rule

On 2019-2024 at 0.05% risk: $1,972 a year ($11,832, 213 trades a year), up in 5 of 6 years, 49% of trading days
green, 44% wins, worst drop -$2,323, beat random entries in 100% of 200 draws, and more than either part alone
(noise-band alone $1,668 a year, Brooks hourly alone $1,064). 2016-2018 (not judged): +$3,393, 3 of 3 years up.
It failed deflated Sharpe (0.57, needs 0.95 with 3,540 trials counted) and PBO (0.93 across the pair and each part
alone). Overlap: 508 days with entries from both; 279 noise-band and 168 Brooks entries skipped while a position
was open; 105 same-bar agreements, no same-bar clashes. Random-walk gate ok (beat random 80%). Meets the combined
desk's joining test. These years were already looked at for both parts, so even a pass would only have meant
"worth a forward proof". Full report: knowledge-base/research/patterns/qqq-pair-v1-2026-12-22.md.

## Paper-only live version (Nil "Yes for paper", Dec 22 2026)

Code: `src/trading_agent/strategies/qqq_pair.py`, strategy name `qqq_pair`. It is OFF until Nil signs it on, and
it is paper only, to prove on new data what the design years can't. Its trades carry the strategy name
`qqq_pair`, and each reason starts with `NB:` or `BH:`, so the report and the desk count its paper trades apart.

What it does is the rule above, QQQ only, with these points where live trading differs from the test:

- **BH stop:** the test held BH trades with no stop (sized as if the stop were at the signal bar). Live needs a
  stop, so BH trades have a real stop one tick beyond the signal bar. In the exits round this stop cost the
  Brooks hourly entries about $420 over 2016-2024 ($5,427 vs $5,850).
- **Held as tested:** the strategy sets `hold_exits`, so the engine leaves its trades alone after entry: the stop
  never moves and the trade is held to 15:55. The live lessons (breakeven, trail, giveback, the profit lock that
  keeps half the gain past 1R, and the close when a fill uses over 40% of the stop room) do not apply to it,
  because the test had none of them. Nil's choice: with them on, it is no longer the rule that was tested.
- **Entry checks that still apply:** the sit-out filter for quiet markets (Nil's rule), the release blackout,
  the cost check, the stop-distance check, the 1% daily stop and the 10% drawdown stop. The test's noise-band
  entries already went through all of these; its Brooks entries didn't, so the sit-out filter will block some.
- **Risk:** `risk_mult` 0.5 of the account's $100 budget = $50 = 0.05% of $100k, as tested.
- **History:** live engines start fresh each morning, so the runner feeds it the last 20 sessions of 5-minute
  bars first. If that fails it doesn't trade that day (alert in the log). In the backtest each year starts
  fresh (as in the test), so the first sessions of each year have no signals.
- **Sharing QQQ:** one position per ETF. If the climax-bar strategy stays on for QQQ, whichever signals first
  takes QQQ, and a pair trade held to 15:55 keeps the climax-bar strategy out of QQQ for the rest of the day.
  The pair can be switched on for QQQ alone (`symbols.QQQ.strategies.qqq_pair`), and the climax-bar strategy can
  be switched off for QQQ alone while it stays on for the other ETFs.

Replay check (live code vs the test, same bars, design years): `research cand --rules qqq_pair_replay`; report
in knowledge-base/research/patterns/qqq-pair-replay-<date>.md.

## Vault run (Dec 23 2026, run 51230021498, plan vault-plan-qqq-pair.md): HELD UP, narrowly

Sessions 2025-01-02 to 2026-12-21, the rule exactly as first tested: net $2,588 ($1,320 a year), 431 trades, beat
random entries in 95.5% of 200 draws (needed 95%), win rate 42%, 46% of trade days green, worst drop -$759, yearly
Sharpe 1.02 (design 1.27). 2025 +$350, 2026 +$2,238. The noise-band part alone made $2,195 and the Brooks part
alone lost $605. The live version (quiet-market rule on, real stop on the Brooks part) made $1,306. SPY bought and
held made $26,566 (worst drop -$19,454). These years are now used for the pair; nothing is to be re-tuned on them.
Report: knowledge-base/research/patterns/vault-qqq-pair-2026-12-23.md.
