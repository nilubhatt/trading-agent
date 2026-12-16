# Flaw hunt: climax-range fade (Q60f_5), Dec 16 2026

Scope: the rule as coded (`brooks_more.q60` + `full`, `brooks._fill`/`manage`, `days`, `ladder`,
`final_exam`, `minute_check`, `vault`, `history`, `universe`) and the result files in
`knowledge-base/research/patterns/`. I did not open `review/rebuild` or `review/stress`, used no network
and changed nothing in the repo. I did not see the real price data. Numbers marked **synthetic** come from
data I generated (a pure random walk on a 1-cent grid, so there is no edge by construction), run through
the lab's own code, imported read-only. Numbers from real data will come from `audit/run.py`.

`run.py` reproduces the lab's engine exactly. On the synthetic data its trades and net bps match
`ladder._trades` (5-minute) and `minute_check.compare` (1-minute) for all 5 ETFs, trade for trade.

## Ranked findings

### 1. CRITICAL: a stop on the wrong side of the entry is booked as a sure profit

- **Where:** `brooks_more.py:360/362` (q60 puts the protective stop at the pair's end); `brooks_more.py:607`
  (the only check is `entry == stop`); `brooks.py:535-538` (manage); `brooks_more.py:581-583` (manage_m1).
- **What it does:** q60 sets the protective stop at the pair end ± 1c, whatever the signal bar's position.
  A bull signal bar only needs its **low** within 0.25×R20 of the pair low. When price has already broken
  below the pair, the whole signal bar can sit below the pair low. The buy stop (signal high + 1c, filled
  1c worse) is then **below** the "protective" sell stop at pair low − 1c. The same holds in mirror for
  sells above the pair high.
- **How the engine scores it:** manage checks `low <= stop` in the entry bar. That is always true here,
  because the bar traded at the entry, which is below the stop. It then books the exit at stop − 1c,
  which is above the entry. Every such trade is a win of (stop − entry) with no price ever needing to
  get there. A real broker would treat a sell stop above the market as a market sell: a scratch minus
  costs.
- **The 1-minute "re-check" has the same rule.** In the fill minute it checks `lo <= stop` and exits at
  stop − 1c. It could not catch this, and it "confirmed" SPY and QQQ.
- **Synthetic result (random walk, no edge):**
  - The lab's unmodified engine shows +47 / +23 / +17 / +14 / +17 bps a trade for SPY / QQQ / IWM / GLD / UNG.
  - 38-52% of trades have the stop on the profit side. They win 67-100% of the time and carry 82-124% of
    all net bps.
  - Without them, what is left is −7 to +7 bps, which is noise.
- **It also fits the lab's own numbers:**
  - Average holds are 3-4 minutes, because these trades exit in the entry bar.
  - The average win is about 2x the average loss, although the target is closer than the stop.
  - The scan form Q60s (same signal, enter at the next open, hold) has no edge: t = −0.3 to 1.1.
  - The full forms have t = 4-11 gross on 8 of 8 ETFs, including those that fail on costs.
  - The best year is 2022.
- **Size:** likely most of the reported edge. `run.py` reports the count and share of net for these
  trades ("STOP ON THE PROFIT SIDE" line), plus "FIX" rows that drop them. On any real data, that is the
  number to read first.

### 2. HIGH: UNG's reverse split makes fixed cents and spread too small in design years

- **Where:** `days.py:113-115`; `brooks.py:29-30`; `history.py:67` (`adjustment="all"`).
- **What it does:** split-adjusted pre-split UNG prices are the traded price × the split ratio. The
  engine's $0.01 tick, $0.01 slippage, 1c "trade through" and $0.005 half-spread are therefore 1/4 of a
  real cent if the factor is 4. At a real $8, the true 1-cent spread is about 12.5 bps a round trip,
  against about 3 bps charged, and every cent of slippage is understated the same way.
- **The lab's own cost model is not used.** `universe.py:45-52` has `stop_slippage_bps`: UNG 5,
  IWM/GLD 1.5, SPY/QQQ 1. Q60 charges only the half-spread, although its entries are stop orders.
- **It fits the results:** UNG made 19.5 bps a trade in design years and 1.2 in the vault, where prices
  are close to the real ones.
- **What `run.py` measures:** it estimates the adjustment factor per year from the data (the smallest
  price step) and re-runs the rule with real ticks and the lab's stop slippage.

### 3. HIGH (process): the overfitting gates were loosened after the lead failed, and they cannot see the problem anyway

- **PBO:**
  - On Dec 14 the lead failed PBO on its own forms, with 0.36-0.96 for every ETF
    (`leads-climax-range-2026-12-14.md`).
  - On Dec 16 a "wide" PBO across 24 versions (3 forms × 8 ETFs) was added (`ladder.py:104-163`, commit
    a2c7de8) and gave 0.049. That is the same number for all five leads, so it judges none of them.
  - In that matrix, the version that is best in-sample is always a full form inflated by finding 1
    (usually UNG), and it stays on top out of sample. So PBO is low by construction.
  - Neither PBO ever varies the free numbers: 2×R20, 0.25×R20, bars +2..+24, 40% body, 2/3 close,
    adjacent bars, first pair only.
- **Deflated Sharpe:** the luck threshold was changed earlier (commit 8077774), after other leads failed.
  It now uses n = 3479 tests and a variance of 1/T, which is fair for luck but blind to bias.
- **Random-entry benchmark:** random direction and random time give a mean of about −cost, so beating 95%
  of runs is close to just "made money". The engine beats it on a random walk.
- **The rule differs from rules.md B60.** The pair there is "within 3 bars", and up to 2 trades per
  pattern are allowed. The code uses adjacent bars and the first pair only. These are untracked choices.
- **ETF selection:** the 5 leads are 5 of 8 ETFs, chosen on design results. XLE, XLF and XLK were
  dropped.

### 4. MEDIUM: the 1-minute check failed for IWM, and the 5- and 1-minute files may be on different price scales

- **What happened:** IWM lost 309 of 646 trades in the minute replay (`brooks_more.py:589-591`, `617`),
  and its net fell from 10.5 to 4.9 bps a trade, with 7 of 9 years up. The lead went to the vault anyway.
- **A likely cause:** on synthetic data, a 0.3% scale difference between the two files reproduces this
  pattern. About half the trades vanish: the side whose trigger the other file never reaches.
- **Why the scales can differ:** `history.py:4` says "Past years never change". That is false for
  `adjustment="all"`, because each new dividend rescales all history. Files downloaded on different days
  therefore have different bases. IWM goes ex-dividend in mid-December; this is a hypothesis to check.
- **What `run.py` measures:** the 5-minute / 1-minute price scale per year, and a replay with the minute
  prices rescaled.

### 5. MEDIUM-LOW: target fills

- **Where:** `brooks.py:540,547`.
- **What it does:** the target is not checked in the entry bar. The exit is then at
  max(target, next bar's open). When the entry bar runs through the target, a resting limit order would
  fill at the target, but the backtest takes the better next open. The reverse case (touch, then reverse)
  cuts the other way.
- **What `run.py` measures:** a "target_beyond" share and a "target capped at target" row. Probably small.

### 6. LOW-MEDIUM: entry fill realism

- The entry stop must be live at the first print after the signal bar closes. It fills at trigger + 1c or
  at the bar's open.
- There is no latency, queue or spread widening, although climax bars are exactly when IWM and UNG spreads
  widen. GLD's $0.02 half-spread is generous.
- Checking the stop first in the entry bar is cautious.
- `run.py` has rows for +1, +2 and +3 cents on entry, double spread and the lab's stop slippage.

### 7. LOW: look-ahead

None found in the signal itself:
- R20 for the pair is taken at j−2, so it excludes both pair bars.
- R20 at the signal bar includes that bar, which is closed at decision time.
- Earlier sessions are used only as context.
- Each day has a single signal, so "first fill wins" is moot.

Future-dependent filters:
- **(a) The 75-of-78-bars day filter** (`days.py:117`; `ladder.py:53,66,123`; `final_exam.py`) uses bars
  after the trade. It mostly removes half-days, which are known in advance, and data gaps. `run.py` counts
  dropped days and the trades the rule would have taken on them.
- **(b) The "target not beyond entry" skip** is decided after the fill (`brooks_more.py:611`). A trader
  filled through a gap would hold the position.
- **(c) A trade is dropped when the 15:55 bar is missing.**
- **(d) `ok_signal` needs a later bar** (`brooks.py:95`). This is trivial.
- **(e) Dividend-adjusted price levels include dividends up to Dec 2026.** This affects only cents
  measured in bps, and it is cautious for dividend payers.

### 8. Was the vault clean?

- **Yes, as far as I can see:**
  - The design paths use `design_only` (`cli.py:293,332,348`) and `assert_design`.
  - The vault run read bars from Oct 2024 on and logged each lead before computing.
  - q60 has not changed since commit c0b04d0.
  - Nothing from 2025 on fed design.
- **But the vault tests overfitting, not the engine.** The same bug runs on 2025-2026, so a clean vault
  cannot catch it.

### 9. Why the locked years beat design for four ETFs

1. **More profit-side-stop trades.** Finding 1 pays most when price breaks past the climax pair before a
   reversal bar, which happens in trending, volatile tape. 2025-2026 fit that, and so do the design
   years: 2022 was best and 2017 worst.
2. **More trades a year in the vault:** SPY 54 vs 39, QQQ 84 vs 59, IWM 89 vs 72, GLD 92 vs 83.
3. **Higher prices.** SPY and GLD prices roughly tripled since 2016, so the rule's 3-4 fixed cents a round
   trip cost fewer bps.
4. **The design average is pulled down by 2016-2017.**
5. **UNG lost its finding-2 subsidy in the vault,** which is why it went the other way.

`run.py` gives the per-year price, the fixed-cent friction in bps and R20 in bps.

## Bottom line

Do not move this lead to shadow or paper until `run.py`'s FIX rows are seen. Fixing finding 1 means
skipping a trade whose stop is not beyond the entry, or scoring it as an immediate scratch. That fix
changes the rule, so it becomes a new, counted hypothesis that needs a fresh vault (2025-2026 has now been
seen).

## run.py

`python -I run.py --data <dir> --out <dir>` opens only the 2016-2024 files (2025+ never opened, later rows
dropped). It writes `audit-results.json` and `audit-measures.md`. Tested on synthetic data, including a
reverse-split UNG and an IWM minute file on a 0.3% different scale; a run on 2 years takes about 8 s.
