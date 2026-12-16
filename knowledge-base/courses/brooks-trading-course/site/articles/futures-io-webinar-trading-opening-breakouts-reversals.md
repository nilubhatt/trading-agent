# futures.io webinar: Tuesday 17 October Trading Opening Breakouts and Reversals

- URL: https://www.brookstradingcourse.com/webinars-lectures/futures-io-webinar-trading-opening-breakouts-reversals/
- Date: posted October 18, 2017 (webinar October 17, 2017). Presenter: Al Brooks. Category: Webinars &
  Lectures.
- Citation id: **Brooks site, article: futures.io webinar: Trading Opening Breakouts and Reversals**
- Read: as text on the public site, Dec 16 2026, with the WebFetch tool (page text plus Brooks's own
  reply in the comments, Oct 21 2017).
- Status: read (outline + one substantive Brooks comment; the 1:10 replay and slides were not watched).
  Same talk as our YouTube notes [../../videos/opening-breakouts-and-reversals.md](../../videos/opening-breakouts-and-reversals.md)
  (tag OBR in rules.md).

## Brooks (our paraphrase)
- Outline: **50%** of strong moves on the open fail and reverse; by the **18th bar** there is a **90%**
  chance the high or low of the day is in; opening-range breakouts (breakout-mode opens); breakouts of the
  18-bar range; failed breakouts of yesterday's high or low.
- From his comment reply:
  - The **first bar** stays the high or the low of the day about **20–25%** of the time.
  - The high or low of the day is in by the close of bar 18 about **90%** of the time; he believes the
    odds are the same on all days, gap days included.
  - When the first 18 bars have a **very small range**, a failed breakout of that range followed by a
    breakout the other way is more likely.
  - After a breakout of the 18-bar range by **more than 2 ticks**, the chance that the market does **not**
    go beyond the opposite extreme is **70–80%**.

## Ours
- **Conflict with rules.md**: B12 and measurement #2 rest on "90% the other end holds" (OBR 5:18). Here
  Brooks gives **70–80%** for the same event (opposite extreme holds after an 18-bar breakout). The 90% in
  this comment is about the day's high **or** low being in by bar 18 (measurement #1), a different
  statement. Measurement #2 should report against both numbers; treat 90% as an upper bound.
- First bar 20–25% matches #1 ("20% a side, up to 30%").
- The "very small range → fail then reverse" point is new and is a filter on the 18-bar failed-breakout
  rule (B15's 18-bar form, research O2).

## Candidate rules (untested)
**A19. Small 18-bar range filter: favour fail-then-reverse over the straight breakout.** Untested.
- Basis (Brooks): a very small first-18-bar range makes a failed breakout followed by an opposite
  breakout more likely.
- Rule: H18 = height of Range(1..18). Small if H18 ≤ 2.5 × R20 (O); variant: H18 in the lowest quartile of
  the ETF's last 60 days of H18 (O). On small days, run B15's 18-bar form (research O2: failed break one
  side, then break the other) and skip B12; on other days, the reverse.
- Measured first as a split of measurement #2 by H18 bucket. Overlap: B12, B15 (18-bar form), O2, F43 /
  F81 (tight-range filters).
