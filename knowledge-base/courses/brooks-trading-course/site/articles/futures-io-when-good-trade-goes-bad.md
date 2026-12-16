# futures.io webinar: Tuesday 21 February When a good trade goes bad

- URL: https://www.brookstradingcourse.com/webinars-lectures/futures-io-when-good-trade-goes-bad/
- Date: posted February 23, 2017 (webinar February 21, 2017). Presenter: Al Brooks. Category: Webinars &
  Lectures.
- Citation id: **Brooks site, article: futures.io webinar: When a good trade goes bad**
- Read: as text on the public site, Dec 16 2026, with the WebFetch tool.
- Status: read (topic outline only; the 1:13 video and slides PDF were not read). Slides from course
  video #54.

## Brooks (our paraphrase), outline only
- About **market risk**: losses that come from probability, not from mistakes (mistakes are a separate
  December 2016 webinar).
- Experienced traders keep losses small; you need rules to avoid big losses; every trade should have
  three kinds of protection (not listed on the page).
- If you are stopped out and the trend then resumes, you can get back in.
- Mental stops are not recommended.
- All trends eventually disappoint; how to manage that.
- If the premise of the trade changes, the management style should change too.
- What to do when trapped in a losing trade; reasonable entries usually allow an exit without a loss.

## Ours
- "No mental stops" = our design already (hard stops on every trade).
- "Change management when the premise changes" maps onto existing exits (X11, X30, X75).
- The re-entry point is codeable.

## Candidate rules (untested)
**A20. One re-entry after a stop-out when the trend resumes.** Untested.
- Basis (Brooks): if stopped out and the trend resumes, re-enter.
- Rule: a with-trend trade (B8, B12, B20, B41, A12, A13) is stopped out. Within 10 bars (O), if trend
  context still holds on the trade's side (rules.md: ≥ 14 of the last 20 closes on that side of the EMA)
  and a new good signal bar in the original direction appears, re-enter on its stop, once per original
  trade.
- Stop: 1 tick beyond the extreme of the move that stopped the first trade. Target 2R.
- Risk: the re-entry is a new $100 trade; it counts toward the daily 1% stop. Overlap: B20's built-in
  re-entries (max 3 a day), B15 (failed reversal → resumption).
