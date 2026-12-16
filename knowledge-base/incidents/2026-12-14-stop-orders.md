# Incident: Mon Dec 14 2026, stop moves failed and the close was refused

Status: fixed in commit b760774 (deployed Dec 15 before the open). Read before every review.

## What happened (facts from the Dec 14 journal and order log)
- 5 entries during the first live paper session. 2 closed normally and were recorded:
  SPY long -$26.84, UNG long -$16.85.
- 3 shorts were never closed by the system: GLD 105 sh at 337.136, XLE 354 sh at 58.89,
  XLF 523 sh at 54.30.
- Each trade's first stop move worked. Every later move was refused by Alpaca with 422
  "order already replaced", so those stops stayed at their first moved level.
- At 3:55 PM ET the flat-by-close exits were refused with 403 "insufficient qty available"
  (held_for_orders): the stop order still held the shares.
- The 4:10 PM ET safety flatten ran after hours, so its closes were most likely queued for
  Tuesday's open.
- Account ended at $100,695.12, so the three shorts were about +$740 at the close. That gain
  was luck, not the strategy: the positions had no working protection after the first move.
- The evening report was written but never reached Nil's inbox (cause unconfirmed; the send
  result was not recorded).
- No scheduled GitHub workflow had ever run (sync included), so after-close results only
  reached the repo by manual runs.

## Causes
1. Alpaca replaces an order with a NEW id when it is changed (PATCH). The code kept the old id,
   so every later change or cancel aimed at a dead order.
2. A close was sent while a stop still held the shares. Alpaca refuses that.
3. A refused exit was not retried, and nothing checked at the next open for positions the
   system didn't know about.
4. The email send result wasn't saved anywhere, so a failed send was invisible.

## Lessons (rules for code and review)
- After any order change, use the id the broker returns. Never assume an id survives a change.
- Before closing a position, cancel every open order for that symbol and confirm none remain.
- A refused exit is retried on the next tick until it is flat or the day ends.
- At each session start, any broker position the system didn't open today is a leftover:
  cancel its orders, close it, alert, and record it as an unmanaged trade.
- Every outside action (orders, emails, syncs) records its result, success or error.
- Unrecorded or unmanaged trades are excluded from strategy statistics. Their P&L is reported
  separately as execution outcome, never as evidence for or against a strategy.
- An execution failure is never a reason to change strategy parameters.

## Unmanaged trades from this session
| Symbol | Side | Qty | Entry | Status at Dec 14 close |
|---|---|---|---|---|
| GLD | short | 105 | 337.136 | open, close likely queued for Dec 15 open |
| XLE | short | 354 | 58.89 | open, close likely queued for Dec 15 open |
| XLF | short | 523 | 54.30 | open, close likely queued for Dec 15 open |

Their exit price and P&L are filled in by the Dec 15 reconciliation (data/carryover/).

## Follow-up, Dec 15 (day 2) and the Dec 16 fix
- At the first tick on Dec 15 the three shorts were found, but one order per symbol was still
  open 3 seconds after its cancel, so the close was not sent, and the runner never tried again.
- New XLE and XLF trades that day overlapped the leftover shorts, so neither was tracked cleanly.
- Fix (Dec 16): retry every minute until flat; block new entries in that symbol until then;
  close a trade whose stop is no longer open; check Alpaca's real positions after the close.
- Lesson: a one-time safety step must keep retrying until the broker confirms the result.
