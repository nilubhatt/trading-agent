# Vault plan: QQQ pair (written before the run, 2026-12-23)

Nil's yes: "Yes, run it once" (Dec 23 2026), to the question whether to run the QQQ pair once, unchanged, on the
locked 2025-2026 years. The pair failed the design-year luck checks (deflated Sharpe 0.57, PBO 0.93) but beat random
entries in 200 of 200 draws; it has traded on paper since Dec 22 2026. These years are used once for it.

## Window

Sessions from 2025-01-02 to 2026-12-21 (the last full session before it went live on paper). QQQ 5-minute bars from
Oct 1 2024 are loaded as look-back only; no trade before 2025 counts. SPY bars over the same dates are loaded for the
buy-and-hold comparison only. Vault id: QQP|QQQ (logged as started before any result is computed).

## Judged: the rule exactly as first tested

knowledge-base/strategies/qqq_pair/README.md, run 50979455657, code research/qqq_pair_test.py, nothing re-tuned:
NB = noise_band_breakout on QQQ through the engine, held to 15:55 with a 1R stop; BH = the first Brooks B9a hourly
signal of the day, no stop, held to 15:55; one QQQ position at a time; same bar same way = one trade, opposite ways =
none; $50 risk (0.05% of $100,000), $50,000 notional cap, spread, fees, stop slippage. Each backtest year starts
fresh, as in the design test.

## Reported beside it, not judged: the version that trades live

strategies/qqq_pair.py through the engine with the signed settings (v7): Nil's quiet-market rule on, the real stop
on the Brooks part, the release blackout and the cost check. Same single run.

## What counts (fixed now)

- **Held up:** net profit after costs above 0 AND beat random entries in at least 95% of 200 draws (same trades per
  year, random QQQ day in that year, random entry 10:00-15:30, random way, same exit kind and R).
- **Failed:** net profit at or below 0.
- **Unclear:** net profit above 0 but beat random below 95%.
- Reported against 2016-2024, not part of the verdict: dollars a year, each year, trades, win rate, green days,
  worst drop (design: -$2,237 over 2016-2024), yearly Sharpe (design: 1.27), NB and BH parts alone, SPY bought and
  held over the same dates.

## How sure about 430 trades can make us

About two years and about 430 trades. If the design Sharpe of 1.27 were real, two years would show a profit about
96% of the time; if there were no edge, about half the time. So a loss is strong evidence against the pair, while
holding up raises our confidence without proving it (random-entry beat at 95% keeps a lucky pass to about 1 in 20).
The paper trading keeps adding evidence either way.

## What was read on these years before

- Dec 16 2026, the climax-range vault run read QQQ (and SPY, IWM, GLD, UNG) 5-minute bars for 2024-2026 and
  computed only the climax-range fade's trades. Nobody has computed noise-band, Brooks hourly or the pair on 2025-2026.
- The live system traded other strategies on paper from Dec 14 2026, and on Dec 22-23 I rebuilt the Brooks part for
  Dec 22 only, using the minute bars of Dec 14-21 as context. No pair, noise-band or Brooks results for any day in
  the window were looked at.

## What happens next

Whatever the result, nothing live changes and nothing is deployed. Failed: switching off the paper trading is
Nil's call. Held up or unclear: the paper trading goes on toward 50 trades, and Nil decides on the trial-count question.
