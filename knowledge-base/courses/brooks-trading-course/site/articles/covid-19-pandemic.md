# Covid-19 pandemic vaccine and its euphoric market impact

- URL: https://www.brookstradingcourse.com/report/covid-19-pandemic/
- Date: July 19, 2020 (modified August 19, 2021). Author: Al Brooks. Category: Special Report.
- Citation id: **Brooks site, article: Covid-19 pandemic vaccine and its euphoric market impact**
- Read: as text on the public site, Dec 16 2026, with the WebFetch tool (a digest of the page).
- Status: read. Most of the article is about vaccine trials (not summarised here); only its last
  section, "Buy the rumor, sell the news", is about markets. The other four Special Report posts have
  no market teaching and were skipped (see the README).

## Brooks (our paraphrase), market section only
- Markets anticipate news: before it is confirmed, price moves toward where traders think it belongs if
  the news comes out as expected.
- When the news is released there can be a brief strong rally, but if it was fully priced in, that rally
  usually fails ("buy the rumor, sell the news").
- The release can bring a final euphoric burst beyond a reasonable price; traders take profits into it,
  expecting a buy climax and a reversal back toward the pre-news fair price.
- Expecting a breakout far above prior highs just because the awaited news arrives misreads how markets
  work.

## Ours
- Brooks wrote this about a multi-week story (a vaccine), not an intraday event. The intraday analogue
  on our ETFs is a scheduled release inside the session; FOMC at 14:00 ET is the only regular one (CPI
  and jobs come out at 08:30, before our first bar). This is a loose adaptation; label it as ours.
- rules.md already flags macro days (F85 blocks signals on the report bar; research `-nomacro` copies).

## Candidate rules (untested)
**A17. Fade the post-announcement climax back to the pre-news price (FOMC days).** Untested; loose
adaptation.
- Basis (Brooks): a priced-in release gives a brief strong move that usually fails, a climax that
  reverses toward the pre-news price.
- Rule (bull spike shown): FOMC days only. In bars 55–57 (14:00–14:15 ET) a big bull bar (range ≥ 2.0 ×
  R20, O) makes a new high of the day. Then the first good bear signal bar within 6 bars (O) → sell stop
  1 tick below it.
- Stop: 1 tick above the post-release high. Target: the 13:55 close (pre-news price); skip if < 1R away;
  else exit at 15:55.
- Mirror for a bear spike. Overlap: F85 (no signal on the report bar; A17's signal comes later), B61
  (fade a late climax bar), B52.
