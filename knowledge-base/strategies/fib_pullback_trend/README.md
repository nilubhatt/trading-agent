# fib_pullback_trend: fib_pullback, only in the direction of the daily trend

**Status:** new, off everywhere. Our own variant of the course strategy fib_pullback (see ../fib_pullback/README.md for the full rules).

**Why:** on Dec 14 the new-exits test found fib_pullback on SPY/QQQ/IWM with the late wide trail was the only setup that made money over 11 years (+$2.2k, break-even, beat 84% of random entries, short of the 95% bar). The agreed next step was to add a daily trend filter.

**Extra rule (written before testing):**
- Daily trend is up when the last completed daily close is above its `trend_sma_days` (10) day average AND above the close `trend_slope_days` (5) sessions back; down is the mirror; anything else is no trend.
- Longs only in an up trend, shorts only in a down trend, no trades with no trend.
- Only completed prior sessions are used, so there is no look-ahead.

**Test:** equity index group, late wide trail exits, design years 2016-2024 ONLY (vault years removed before the run), the full ladder. Honest caveat: fib_pullback itself was already tested on 2025-2026 in earlier runs, so its vault is not clean; any pass here gets a forward shadow period before Nil decides.

**Worth tuning:** trend_sma_days (5-10), trend_slope_days (2-9).
