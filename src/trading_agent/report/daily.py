"""The daily report emailed to Nil each evening.

Built only from files in the repo (trades, bars, review outcome), so both versions produce
the same report. The AWS version sends it with Amazon SES; the in-channel version saves it
to ``reports/<day>.md`` and Claude sends it from the Duet channel.
"""

from __future__ import annotations

import html
import json
import os

from ..backtest.data import csv_to_bars
from ..storage import FileStore

MONTHLY_TARGET = (10_000, 15_000)  # stretch target agreed with Nil; a guide, not a promise
ACCOUNT = 100_000


def _spy_day_pnl(files: FileStore, day: str) -> float | None:
    text = files.read(f"data/bars/1min/{day}.csv")
    if not text:
        return None
    spy = [b for b in csv_to_bars(text) if b.symbol == "SPY"]
    if len(spy) < 2:
        return None
    return round(ACCOUNT * (spy[-1].close / spy[0].open - 1), 2)


def _trades(files: FileStore, day: str) -> list[dict]:
    return json.loads(files.read(f"data/trades/{day}.json") or "[]")


def build(files: FileStore, day: str) -> dict:
    trades = _trades(files, day)
    net = round(sum(t["net_pnl"] for t in trades), 2)
    month_days = [p for p in files.list("data/trades") if p.split("/")[-1].startswith(day[:7])]
    mtd = round(sum(sum(t["net_pnl"] for t in json.loads(files.read(p) or "[]")) for p in month_days), 2)
    spy = _spy_day_pnl(files, day)
    outcome = json.loads(files.read(f"review/outcomes/{day}.json") or "null")
    journal_text = files.read(f"knowledge-base/journal/{day}.md") or ""
    halted = "HALTED" in journal_text

    lines = [
        f"Paper trading report for {day}",
        "",
        f"Day P&L after spread and fees: ${net:,.2f} on {len(trades)} trades."
        + (f" SPY buy-and-hold on ${ACCOUNT:,}: ${spy:,.2f}." if spy is not None else ""),
        f"Month to date: ${mtd:,.2f} (stretch target ${MONTHLY_TARGET[0]:,} to ${MONTHLY_TARGET[1]:,} a month).",
    ]
    if halted:
        lines.append("A guardrail stopped trading today. See the journal for details.")
    lines += ["", "Trades:"]
    if not trades:
        lines.append("- none")
    for t in trades:
        lines.append(f"- {t['entry_ts'][11:16]} UTC {t['side']} {t['qty']} {t['symbol']}: "
                     f"${t['net_pnl']:,.2f} ({t['exit_reason']})")
    lines += ["", "Tonight's review:"]
    if outcome is None:
        lines.append("- not run yet")
    else:
        p = outcome.get("proposal", {})
        if p.get("action") == "change":
            lines.append(f"- Tested {p['path']}: {outcome.get('old')} -> {outcome.get('new')}. "
                         f"{outcome['status'].capitalize()}: {outcome['decision']}.")
            lines.append(f"- Why: {p.get('hypothesis')}")
            if outcome["status"] == "accepted":
                lines.append("- This change is live from the next session.")
        else:
            lines.append("- No change tonight. " + (p.get("observations", "")[:300]))
    lines += ["", "Paper account only. No real money is traded."]
    text = "\n".join(lines) + "\n"
    body_html = "<pre style='font-family:system-ui, sans-serif; white-space:pre-wrap'>" + html.escape(text) + "</pre>"
    subject = f"Trading agent {day}: ${net:,.0f} today, ${mtd:,.0f} this month"
    return {"subject": subject, "text": text, "html": body_html}


def save(files: FileStore, day: str, report: dict) -> str:
    path = f"reports/{day}.md"
    files.write(path, f"# {report['subject']}\n\n{report['text']}", f"Report {day}")
    return path


def send_ses(report: dict, to_addr: str | None = None, from_addr: str | None = None) -> None:
    import boto3

    to_addr = to_addr or os.environ["REPORT_TO"]
    from_addr = from_addr or os.environ.get("REPORT_FROM", to_addr)
    boto3.client("ses").send_email(
        Source=from_addr, Destination={"ToAddresses": [to_addr]},
        Message={"Subject": {"Data": report["subject"]},
                 "Body": {"Text": {"Data": report["text"]}, "Html": {"Data": report["html"]}}},
    )
