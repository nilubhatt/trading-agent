# Code changes (repo-owned)

Changes made to the code in the repo, newest at the bottom. `changelog.md` belongs to AWS (the
nightly review writes it, and the sync copies AWS's version over the repo's), so a line added to it
in the repo is lost at the next sync. That happened to the fill-buffer entry on Dec 15 2026.

## 2026-12-14: fill buffer (Nil: "Add the buffer")

- Sizing allows for a fill max(0.15 ATR, 2 cents) a share worse, so risk at the fill stays within $100.
- Why: about 4% of past trades risked $106-117. Rule page: rules/fill-buffer.md.
- Past-data check tightened to any trade over the budget; results version 3.

## 2026-12-15: order handling fix (Monday's stop bug)

- What happened Dec 14: Alpaca gives a replaced order a new id. The runner kept the old stop id, so
  every stop move after the first failed ("order already replaced"). At 3:55 PM ET the flat-by-close
  cancelled the dead id, the live stop still held the shares, and Alpaca refused the close. GLD -105,
  XLE -354 and XLF -523 were open at the close; a safety close was sent at 4:10 PM ET, after hours.
- Fix: keep the new id after each stop move and follow the replaced chain when an old id turns up;
  before any close, cancel every open order for the symbol and check none is left; an exit the broker
  refuses is sent again on the next tick.
- At the open: any position the engine doesn't know about (everything is flat by the close, desk
  trades too) is closed, after cancelling its open orders so a queued close isn't doubled. Each one is
  an alert in the journal and a record in data/carryover/<day>.json, priced after the close.
- The evening email's result (sent, or the error) is written to reports/<day>.email.json.
- Tests: tests/test_order_handling.py replays Monday's sequence on a fake that keeps Alpaca's rules.

## 2026-12-16 Evening reports on the trading desk
- Nil, Dec 16: "Yep to trading desk". Tuesday's email landed in Gmail Spam, so each report is now also on the desk.
- Desk API: GET /api/reports (days, newest first) and GET /api/report?day= (the same Markdown the email carries, plus the email send record). Read-only; the desk already reads repo/*.
- Desk page: new "Evening reports" view (tab "Reports"), in the Full desk layout and a new "Reports" layout. Rendered with textContent only.
- Email sender left as is (Nil didn't ask to change it).

## 2026-12-16: leftover positions are closed until flat (Nil: "Yes, fix and deploy")
- Tue Dec 15: Monday's GLD/XLE/XLF shorts were found at the open, but a cancel had not cleared
  after 3 seconds, the close was refused once and never tried again, and new XLE/XLF trades then
  overlapped the leftovers.
- Now: each leftover is retried every minute until Alpaca shows it flat (cancel wait 5 s); no new
  entry in that symbol until then; a stop that is no longer open closes its trade instead of
  leaving it unprotected; after the close the runner reads Alpaca's real positions and raises an
  alert if any remain. Incident: knowledge-base/incidents/2026-12-14-stop-orders.md.

## 2026-12-16: five lessons live for Dec 17 (Nil's override of the discipline hold)

- Nil: "I think those changes are good enough to go now.. why waste tomorrows session.. all 5 are
  signed off by me" (Dec 16 22:24 UTC). Hold was 17 trades over 3 sessions vs 20 over 5.
- One index bet per direction; profit lock past 1R keeps 50%; fill using over 40% of the stop room
  closes next bar; skip trades whose costs exceed 10% of the risk budget; no entries 30 min before
  to 10 min after scheduled releases. Rule page: rules/lessons-dec-16.md.
- Past-data run results version 4 adds a profit lock on vs off comparison.

## 2026-12-16: phone sign button

- GitHub Actions "sign settings" (workflow_dispatch, main only) runs sign-params behind the GitHub
  environment `sign-settings`, which needs Nil's approval before it runs. Its AWS role
  (infra/sign-access.yaml, stack trading-agent-sign-access) can read only the signing key and write
  only the signed settings. Agents never start or approve it. Steps: INSTALL.md.

- Dec 16 23:05Z: removed. Nil's GitHub plan has no Required reviewers on private repos, so the
  workflow would run without his approval. He signs from his laptop. A test now fails if any
  workflow runs sign-params or sign-rulebook. Don't create the trading-agent-sign-access stack.
