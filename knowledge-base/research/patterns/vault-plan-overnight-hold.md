# Vault plan: overnight hold at $5,000 a fund (written before the run, Dec 23 2026)

Nil, Dec 23 2026: "yes, but we should in parallel check what if we don't sell at open", answering whether to run the
$5,000-a-fund overnight hold once on the locked years, selling at the open. One run covers every version below,
because these years can be used only once for this rule. History only: no live change, no change to the flat-by-close
guardrail, no deploy.

**Label:** the overnight hold failed the random-entry check on 2016-2024; it is paid for owning the market overnight.
A good result here is a reason for paper, not a pass of our strategy checks.

## Window and data

Sessions 2025-01-02 to 2026-12-21 (the last full session before the QQQ pair went live on paper). Look-back only from
2023-01-01 (design years), so the 100-day trend and the 250-session gap95 are full on the first locked day. Trades
count only if they enter on or after 2025-01-02 and leave on or before 2026-12-21. Lead id "ONH|SPY" in the vault log
(QQQ and IWM come along); logged as started before any result, refused after a result.

## Versions

1. **MAIN, judged: sell at the open.** knowledge-base/strategies/overnight_sizing at $5,000 a fund, SPY, QQQ, IWM: in at
   the 15:55 open on up-trend sessions, out at the next session's first open. Spread and fees.
2. **Comparison, not judged** (exits as written in knowledge-base/strategies/crash_hold, plus one new):
   - CR1, hold to the 15:55 open after a bad night (open below the prior close by at least gap95).
   - CR2, after a bad night wait for half the fall back, a further gap95 stop, or the 15:55 open.
   - NOSELL, never sell at the open: out at the next session's 15:55 open on every night; if the fund is still in an
     up-trend then, it buys again at that price (costs paid again, which slightly overstates costs against simply
     keeping the shares). NOSELL had no design-year run yet, so it runs on 2016-2024 first (counted: ON_NOSELL and
     PAIR+ON_NOSELL in the fresh count) before the locked years see it.
   Each version alone and beside the QQQ pair as it trades live (those years were already used for the pair).
   If a comparison version does better than MAIN, it is a lead for paper chosen as the best of several, not a pass.

## What counts for MAIN (fixed now)

- **Held up:** net profit after costs; Sharpe at least half its 2016-2024 value (1.35, so at least 0.67); worst drop no
  worse than 1.5 times its 2016-2024 worst drop (-$1,424, so no worse than -$2,136); no night that lost over 1% of the
  account; the 10% stop never hit.
- **Failed:** net loss, or a night over 1%, or the 10% stop hit.
- **Unclear:** anything else.
About 500 nights in two years: enough to see whether it lost money, not enough to prove a small edge.

## Reported for every version

Money after costs, each year, worst drop, the five worst nights with dates, nights and days over 1%, whether the 10%
stop was hit, Sharpe, and alone and with the pair; SPY bought and held with $100,000 over the same days.

## Dry run first

The same code on 2024 (a design year), with look-back from 2022: MAIN, CR1 and CR2 must give the design runs' own
2024 results before the locked years are touched.

## Result (Dec 23 2026, vault run 51390491079; report vault-overnight-hold-2026-12-23.md): MAIN HELD UP

Prep first (run 51387859252): never-sell on 2016-2024 made $980 a year against $1,268 for selling at the open, worst
drop -$2,692; the dry run on 2024 matched the design runs to the cent. Fresh count 16.

Locked years, 2025-01-02 to 2026-12-21 (494 sessions):
- MAIN (sell at the open): +$2,680 ($1,340 a year), 2025 +$2,077, 2026 +$603, worst drop -$719, Sharpe 1.32 (design
  1.35), no night over 1%, 10% stop never hit. With the QQQ pair (live version): +$3,986, worst drop -$1,096.
- Beside it: hold to 15:55 after a bad night +$2,888; wait for half back +$3,010; never sell at the open +$1,702 (worst).
  The two bad-night exits did a little better here, as best of several: leads for paper, not passes.
- SPY bought and held with $100,000: +$26,566, worst drop -$19,454 (the hold has at most $15,000 in).
These years are now used for the overnight hold; nothing is re-tuned on them.
