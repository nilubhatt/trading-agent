# Learning packet for 2026-12-16



## Tonight's reconciliation report (written by plain code; cite items by id)

# Reconciliation 2026-12-16

_Written by the reconciler (plain code). Facts only: the system's records compared with Alpaca's. Lessons are the learning expert's job, in the trade reviews and lessons._

- Status: **clean**
- Orders the system sent or changed: 26 (0 refused by Alpaca)
- Alpaca orders today: 19; fills: 65; recorded trades: 8
- Orders the system didn't send: 0
- Account equity change: $519.79

| Symbol | Alpaca shares | Recorded shares | Alpaca P&L | Recorded P&L |
|---|---|---|---|---|
| GLD | 285 | 285 | $408.74 | $408.74 |
| IWM | 324 | 324 | $18.88 | $18.88 |
| QQQ | 68 | 68 | $-98.26 | $-98.26 |
| SPY | 134 | 134 | $-97.15 | $-97.15 |
| UNG | 996 | 996 | $-24.90 | $-24.90 |
| XLE | 538 | 538 | $-18.89 | $-18.89 |
| XLF | 848 | 848 | $84.80 | $84.80 |
| XLK | 180 | 180 | $37.22 | $37.22 |

## Items

- R1 [note, unmanaged_position] GLD -105 shares were left open from an earlier session and closed at 333.942381, P&L before costs $335.35
- R2 [note, equity_not_checked] account equity was not compared: positions were carried from an earlier session or fills are unrecorded, so yesterday's closing equity already counted part of them
- R3 [note, system_error] 2026-12-14T16:00:41.294324+00:00 ERROR MoveStopAction GLD: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/bc474d59-6298-4f8e-86f5-1449798aff4f -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R4 [note, system_error] 2026-12-14T16:05:40.654625+00:00 ERROR MoveStopAction XLE: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/a6ee141a-a5f3-4f11-9b5c-3fb6f99424fb -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R5 [note, system_error] 2026-12-14T16:10:40.643151+00:00 ERROR MoveStopAction XLE: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/a6ee141a-a5f3-4f11-9b5c-3fb6f99424fb -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R6 [note, system_error] 2026-12-14T16:40:40.755830+00:00 ERROR MoveStopAction GLD: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/bc474d59-6298-4f8e-86f5-1449798aff4f -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R7 [note, system_error] 2026-12-14T16:40:40.872513+00:00 ERROR MoveStopAction XLE: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/a6ee141a-a5f3-4f11-9b5c-3fb6f99424fb -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R8 [note, system_error] 2026-12-14T16:40:40.938313+00:00 ERROR MoveStopAction XLF: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/57bb9bc5-a267-408b-aa3d-e23aa5a3e460 -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R9 [note, system_error] 2026-12-14T16:45:40.986396+00:00 ERROR MoveStopAction GLD: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/bc474d59-6298-4f8e-86f5-1449798aff4f -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R10 [note, system_error] 2026-12-14T16:45:41.078950+00:00 ERROR MoveStopAction XLF: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/57bb9bc5-a267-408b-aa3d-e23aa5a3e460 -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R11 [note, system_error] 2026-12-14T16:50:40.999647+00:00 ERROR MoveStopAction GLD: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/bc474d59-6298-4f8e-86f5-1449798aff4f -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R12 [note, system_error] 2026-12-14T16:50:41.068045+00:00 ERROR MoveStopAction XLF: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/57bb9bc5-a267-408b-aa3d-e23aa5a3e460 -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R13 [note, system_error] 2026-12-14T17:00:41.274872+00:00 ERROR MoveStopAction XLF: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/57bb9bc5-a267-408b-aa3d-e23aa5a3e460 -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R14 [note, system_error] 2026-12-14T17:05:40.811764+00:00 ERROR MoveStopAction XLE: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/a6ee141a-a5f3-4f11-9b5c-3fb6f99424fb -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R15 [note, system_error] 2026-12-14T17:20:40.691460+00:00 ERROR MoveStopAction GLD: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/bc474d59-6298-4f8e-86f5-1449798aff4f -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R16 [note, system_error] 2026-12-14T17:25:40.755995+00:00 ERROR MoveStopAction GLD: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/bc474d59-6298-4f8e-86f5-1449798aff4f -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R17 [note, system_error] 2026-12-14T17:25:40.902867+00:00 ERROR MoveStopAction XLF: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/57bb9bc5-a267-408b-aa3d-e23aa5a3e460 -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R18 [note, system_error] 2026-12-14T17:30:41.216168+00:00 ERROR MoveStopAction GLD: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/bc474d59-6298-4f8e-86f5-1449798aff4f -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R19 [note, system_error] 2026-12-14T17:30:41.399871+00:00 ERROR MoveStopAction XLF: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/57bb9bc5-a267-408b-aa3d-e23aa5a3e460 -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R20 [note, system_error] 2026-12-14T17:35:40.685223+00:00 ERROR MoveStopAction XLF: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/57bb9bc5-a267-408b-aa3d-e23aa5a3e460 -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R21 [note, system_error] 2026-12-14T17:40:40.873776+00:00 ERROR MoveStopAction XLF: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/57bb9bc5-a267-408b-aa3d-e23aa5a3e460 -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R22 [note, system_error] 2026-12-14T17:45:40.658201+00:00 ERROR MoveStopAction XLF: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/57bb9bc5-a267-408b-aa3d-e23aa5a3e460 -> 422: b'{"code":42210000,"message":"order already replaced"}'
- R23 [note, system_error] 2026-12-14T20:55:41.139177+00:00 ERROR ExitAction GLD: Alpaca DELETE https://paper-api.alpaca.markets/v2/positions/GLD -> 403: b'{"available":"0","code":40310000,"existing_qty":"105","held_for_orders":"105","message":"insufficient qty available for order (requested: 105, available: 0)","symbol":"GLD
- R24 [note, system_error] 2026-12-14T20:55:41.287407+00:00 ERROR ExitAction XLE: Alpaca DELETE https://paper-api.alpaca.markets/v2/positions/XLE -> 403: b'{"available":"0","code":40310000,"existing_qty":"354","held_for_orders":"354","message":"insufficient qty available for order (requested: 354, available: 0)","symbol":"XLE
- R25 [note, system_error] 2026-12-14T20:55:41.430421+00:00 ERROR ExitAction XLF: Alpaca DELETE https://paper-api.alpaca.markets/v2/positions/XLF -> 403: b'{"available":"0","code":40310000,"existing_qty":"523","held_for_orders":"523","message":"insufficient qty available for order (requested: 523, available: 0)","symbol":"XLF
- R26 [note, system_error] 2026-12-14T21:10:12.765067+00:00 WARNING positions open after close: ['GLD', 'XLE', 'XLF']
- R27 [note, system_error] 2026-12-15T14:30:49.152020+00:00 ALERT: GLD -105 shares were left open from an earlier session; could NOT close: open orders still hold the shares
- R28 [note, system_error] 2026-12-15T14:30:52.942822+00:00 ALERT: XLE -354 shares were left open from an earlier session; could NOT close: open orders still hold the shares
- R29 [note, system_error] 2026-12-15T14:30:56.374399+00:00 ALERT: XLF -430 shares were left open from an earlier session; could NOT close: open orders still hold the shares
- R30 [note, system_error] 2026-12-15T16:50:40.666981+00:00 ERROR MoveStopAction XLF: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/d9ec77ac-ff7d-4bb4-bc7e-2a2541d9e765 -> 422: b'{"code":42210000,"message":"order is not open"}'
- R31 [note, system_error] 2026-12-15T17:15:40.769254+00:00 ERROR MoveStopAction XLF: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/d9ec77ac-ff7d-4bb4-bc7e-2a2541d9e765 -> 422: b'{"code":42210000,"message":"order is not open"}'
- R32 [note, system_error] 2026-12-15T17:25:40.804064+00:00 ERROR MoveStopAction XLF: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/d9ec77ac-ff7d-4bb4-bc7e-2a2541d9e765 -> 422: b'{"code":42210000,"message":"order is not open"}'
- R33 [note, system_error] 2026-12-15T17:30:40.930239+00:00 ERROR MoveStopAction XLF: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/d9ec77ac-ff7d-4bb4-bc7e-2a2541d9e765 -> 422: b'{"code":42210000,"message":"order is not open"}'
- R34 [note, system_error] 2026-12-15T17:35:40.722923+00:00 ERROR MoveStopAction XLF: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/d9ec77ac-ff7d-4bb4-bc7e-2a2541d9e765 -> 422: b'{"code":42210000,"message":"order is not open"}'
- R35 [note, system_error] 2026-12-15T17:45:40.745456+00:00 ERROR MoveStopAction XLF: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/d9ec77ac-ff7d-4bb4-bc7e-2a2541d9e765 -> 422: b'{"code":42210000,"message":"order is not open"}'
- R36 [note, system_error] 2026-12-15T17:50:40.710535+00:00 ERROR MoveStopAction XLF: Alpaca PATCH https://paper-api.alpaca.markets/v2/orders/d9ec77ac-ff7d-4bb4-bc7e-2a2541d9e765 -> 422: b'{"code":42210000,"message":"order is not open"}'
- R37 [note, system_error] 2026-12-16T14:30:45.206636+00:00 ALERT: GLD -105 shares were left open from an earlier session; closing them


## Past incidents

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


## Lessons so far

# Lessons

Short lessons in plain language, newest at the bottom. Each line is dated.
- 2026-12-14: 2026-12-14: Two trades in one session from a placeholder strategy are noise; outperforming SPY buy-and-hold on a down day came from being mostly flat, not from edge.
- 2026-12-14: 2026-12-14: On UNG, round-trip spread was about a third of a small losing trade; on low-priced volatile ETFs, costs dominate quick exits.
- 2026-12-14: 2026-12-14: Check the journal against the Facts before judging a group. Positions in GLD, XLE and XLF appeared in the journal (with failed stop updates and a late flatten) but not in the trade facts.
- 2026-12-15: 2026-12-15: Simultaneous opening-range signals on SPY, QQQ and IWM are one correlated bet, not three; on Dec 15 the three index shorts at 14:50 gave two stop-outs within a minute.
- 2026-12-15: 2026-12-15: When the entry fill drifts toward the stop, the real stop gets much tighter than intended (IWM initial risk 40.76 vs budget 91.21) and noise takes it out; compare initial_risk_usd with risk_usd when reviewing losers.
- 2026-12-15: 2026-12-15: A breakeven stop can still net almost nothing after spread and stop-fill slippage: XLK reached 141.83 open profit and closed at +1.71 with 3.78 spread paid.

