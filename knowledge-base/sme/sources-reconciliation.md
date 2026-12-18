# Where the sources disagree (senior trading expert)

Written 2026-12-18T04:16:12+00:00. Each ruling cites the catalog items on each side.

## Brooks's stated probabilities for the open versus our measurements
- **Follow:** Our measurements on the 8 ETFs, 2016-2024
- **Why:** Brooks's numbers come from Emini experience; on our ETFs trend-from-the-open days are 14% (random walk 13%, not 20%), strong first 30 minutes return to the open less often than a random walk, and the 18-bar measured move is reached on only 18% of days. The early-extreme hold rates are the claims that do beat random, so they set candidate contexts.
- **Sources:** courses-brooks-trading-course-rules-16 (courses/brooks-trading-course/rules.md); research-patterns-brooks-open-facts-2026-12-14-07 (research/patterns/brooks-open-facts-2026-12-14.md); courses-brooks-trading-course-rules-19 (courses/brooks-trading-course/rules.md); research-patterns-brooks-open-facts-2026-12-14-04 (research/patterns/brooks-open-facts-2026-12-14.md); courses-brooks-trading-course-rules-12 (courses/brooks-trading-course/rules.md); research-patterns-brooks-open-facts-2026-12-14-08 (research/patterns/brooks-open-facts-2026-12-14.md); research-patterns-brooks-open-facts-2026-12-14-09 (research/patterns/brooks-open-facts-2026-12-14.md)

## Breakout trading from the open versus measured lack of follow-through
- **Follow:** Neither by assumption: test the volatility-band breakout (rank 2) and the early-extreme reversal (rank 1) as separate contexts; do not test plain opening-range breakouts again
- **Why:** Plain ORB versions already lost here; the noise-area rule is a distinct idea with its own published evidence, while our open facts favour reversals at established extremes.
- **Sources:** research-2026-12-14-systematic-trading-landscape-04 (research/2026-12-14-systematic-trading-landscape.md); research-2026-12-14-systematic-trading-landscape-05 (research/2026-12-14-systematic-trading-landscape.md); courses-brooks-trading-course-videos-opening-breakouts-and-reversals-07 (courses/brooks-trading-course/videos/opening-breakouts-and-reversals.md); research-patterns-brooks-open-facts-2026-12-14-09 (research/patterns/brooks-open-facts-2026-12-14.md); research-patterns-scalp-facts-2026-12-16-18 (research/patterns/scalp-facts-2026-12-16.md)

## Hedging instead of a stop
- **Follow:** House rules: a hard stop on every trade, no hedging
- **Why:** Hedges leave no fixed maximum loss, and a same-ETF long and short net out in one Alpaca account; the source's own notes say it does not fit the agent.
- **Sources:** courses-arcisfx-blueprint-lessons-10-live-session-7-risk-management-and-hedging-03 (courses/arcisfx-blueprint/lessons/10-live-session-7-risk-management-and-hedging.md); courses-arcisfx-blueprint-lessons-14-natural-gas-hedging-strategy-02 (courses/arcisfx-blueprint/lessons/14-natural-gas-hedging-strategy.md); strategies-candle-at-level-readme-07 (strategies/candle_at_level/README.md)

## Scaling in / averaging into a position
- **Follow:** Single entry per signal; no averaging down
- **Why:** House rules forbid averaging down, and Brooks himself says scaling in is for experienced discretionary traders; candidates are tested with one entry and one stop.
- **Sources:** courses-brooks-trading-course-lessons-18b-06 (courses/brooks-trading-course/lessons/18B.md); courses-arcisfx-blueprint-lessons-22-risk-management-05 (courses/arcisfx-blueprint/lessons/22-risk-management.md); courses-brooks-trading-course-site-ask-al-trading-progress-getting-rid-losers-04 (courses/brooks-trading-course/site/ask-al/trading-progress-getting-rid-losers.md); strategies-candle-at-level-readme-07 (strategies/candle_at_level/README.md)

## Tight signal-bar stops versus structural stops
- **Follow:** Stops beyond a structural point (pullback low, day's extreme, range edge) with a minimum-distance guard
- **Why:** Tiny stops on ETFs get hit by noise and fill drift, and every tight-stop scalp we tested lost after costs.
- **Sources:** courses-brooks-trading-course-lessons-22a-02 (courses/brooks-trading-course/lessons/22A.md); courses-brooks-trading-course-site-ask-al-tight-stops-selling-wedge-top-01 (courses/brooks-trading-course/site/ask-al/tight-stops-selling-wedge-top.md); lessons-06 (lessons.md); research-patterns-scalp-facts-2026-12-16-09 (research/patterns/scalp-facts-2026-12-16.md)

## Daily/4-hour course patterns moved to 5-minute bars
- **Follow:** Use only setups the sources define for intraday use, with intraday context; do not port daily patterns as-is
- **Why:** Our scans found no 5-minute candidates and results improved on slower bars; the six course strategies built from daily/4-hour teaching showed no edge on 5-minute bars.
- **Sources:** strategies-false-break-fade-readme-08 (strategies/false_break_fade/README.md); courses-arcisfx-blueprint-lessons-18-swing-trading-2nd-live-session-pre-record-04 (courses/arcisfx-blueprint/lessons/18-swing-trading-2nd-live-session-pre-record.md); research-patterns-scan-brooks-2026-12-14-10 (research/patterns/scan-brooks-2026-12-14.md); strategies-course-results-01 (strategies/course-results.md)

## Nil's 0.1% target with 0.05% loss cap for quick re-entry styles versus the scalp evidence
- **Follow:** Read the figures as % of account equity (risk 0.05% of equity per trade, target about 2R), not as a 0.05% price stop
- **Why:** If read as price moves, every 0.05%/0.1% stop-target scalp we tested lost after spread, even random entries; as account-% sizing it fits every candidate here, which are all written in R.
- **Sources:** research-patterns-scan-scalp-2026-12-16-03 (research/patterns/scan-scalp-2026-12-16.md); research-patterns-scalp-facts-2026-12-16-08 (research/patterns/scalp-facts-2026-12-16.md); research-patterns-scalp-facts-2026-12-16-09 (research/patterns/scalp-facts-2026-12-16.md)

## Moving stops to breakeven and early profit-taking
- **Follow:** Test each candidate with the exit its source gives (fixed bracket or stated trail), with no breakeven move, and compare against the engine's breakeven/trail only as a separate run
- **Why:** Breakeven stops netted about zero after costs and winners gave back much of their open profit; the exit must not hide whether the entry has an edge.
- **Sources:** lessons-07 (lessons.md); lessons-12 (lessons.md); courses-brooks-trading-course-lessons-18b-06 (courses/brooks-trading-course/lessons/18B.md); research-2026-12-13-nav-trading-psychology-video-08 (research/2026-12-13-nav-trading-psychology-video.md)

## Late-day momentum versus the no-entries-after-15:30 setting
- **Follow:** The current setting; the 15:30 entry candidate waits on Nil
- **Why:** Settings and guardrails are Nil's call; other candidates were kept inside the existing window.
- **Sources:** research-2026-12-14-systematic-trading-landscape-02 (research/2026-12-14-systematic-trading-landscape.md); courses-brooks-trading-course-lessons-43d-11 (courses/brooks-trading-course/lessons/43D.md)

## Counter-trend candle signals: entries (Brooks range fades) or exits only (Nison)
- **Follow:** Counter-trend entries only where our measured day context supports them (rank 1); otherwise with-trend only
- **Why:** Generic reversal-candle and range-edge fades already lost in our tests; the early-extreme facts are the one measured basis for fading.
- **Sources:** books-nison-candlesticks-ch04-reversal-patterns-09 (books/nison-candlesticks/ch04-reversal-patterns.md); books-nison-candlesticks-ch04-reversal-patterns-13 (books/nison-candlesticks/ch04-reversal-patterns.md); courses-brooks-trading-course-lessons-15a-12 (courses/brooks-trading-course/lessons/15A.md)

## Stop-order versus limit-order entries and fill realism
- **Follow:** Stop entries, with a check that the protective stop is beyond the entry; limit and target fills count only when price trades through
- **Why:** The climax-range lead died because entries past their own stop were booked as wins, and target fills were optimistic.
- **Sources:** courses-brooks-trading-course-site-how-to-trade-manual-stop-orders-02 (courses/brooks-trading-course/site/how-to-trade-manual/stop-orders.md); courses-brooks-trading-course-site-how-to-trade-manual-stop-orders-06 (courses/brooks-trading-course/site/how-to-trade-manual/stop-orders.md); research-reviews-climax-range-review-2026-12-16-02 (research/reviews/climax-range-review-2026-12-16.md); research-reviews-audit-report-2026-12-16-12 (research/reviews/audit-report-2026-12-16.md)

