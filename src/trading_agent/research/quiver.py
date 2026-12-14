"""Congress trades from Quiver Quantitative (Nil's one-month trial, Dec 14 2026: "We can try that
out .. for just one month to see if add values").

Nil signs up himself and keeps the API key in AWS at /trading-app/quiver-api-key; it is read only
by the nightly history job (it never goes in code, logs, chat or the repo). Plan needed: Quiver API
"Hobbyist" ($30/month as listed Dec 14) covers Congress Trading; insider trades and hedge fund
holdings need "Trader".

Disclosures are public on their report date, often weeks after the trade (the STOCK Act allows up
to 45 days), so any test may use a trade only from the session after ``ReportDate``, never from
``TransactionDate``.
"""

from __future__ import annotations

import json
import urllib.request
from datetime import datetime, timezone

BASE = "https://api.quiverquant.com"
BULK = "/beta/bulk/congresstrading"
OUT_PATH = "knowledge-base/research/patterns/events/congress-trades.json"
KEEP = ("Representative", "House", "Party", "ReportDate", "TransactionDate", "Ticker", "TickerType",
        "Transaction", "Range", "Amount")


def _get(url: str, key: str, timeout: float = 120):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {key}", "Accept": "application/json",
                                               "User-Agent": "trading-agent-research/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def _day(x) -> str | None:
    if not x:
        return None
    return str(x)[:10]


def slim(rows: list[dict]) -> list[dict]:
    out = []
    for r in rows or []:
        row = {k: r.get(k) for k in KEEP if r.get(k) is not None}
        row["ReportDate"], row["TransactionDate"] = _day(r.get("ReportDate")), _day(r.get("TransactionDate"))
        if row.get("Ticker") and row["ReportDate"]:
            out.append(row)
    out.sort(key=lambda r: (r["ReportDate"], r.get("Ticker", "")))
    return out


def refresh(files, key: str | None, today: str, get=_get) -> dict:
    """Download every congress trade once a day into the knowledge base. Never raises: a failure
    is written into the file so the report can say why (the key itself is never written)."""
    if not key:
        return {"status": "no key yet"}
    prev = files.read(OUT_PATH)
    if prev:
        try:
            if json.loads(prev).get("day") == today and json.loads(prev).get("rows"):
                return {"status": "already fetched"}
        except ValueError:
            pass
    out = {"source": "Quiver Quantitative congress trading (bulk)", "day": today, "fetched": datetime.now(timezone.utc).isoformat(
        timespec="seconds"), "rows": [], "error": None,
        "note": "Public on ReportDate; tests use a trade from the next session only."}
    try:
        out["rows"] = slim(get(BASE + BULK, key))
    except Exception as e:  # noqa: BLE001
        msg = str(e)
        out["error"] = (msg.replace(key, "***") if key else msg)[:300]
    files.write(OUT_PATH, json.dumps(out, indent=0), "Congress trades (Quiver)")
    return {"status": "error" if out["error"] else "fetched", "rows": len(out["rows"])}
