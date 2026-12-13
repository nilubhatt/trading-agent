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
from ..universe import BENCHMARK_CAPITAL_USD, GROUPS

MONTHLY_TARGET = (10_000, 15_000)  # stretch target agreed with Nil; a guide, not a promise
ACCOUNT = 100_000


def _day_moves(files: FileStore, day: str) -> dict[str, float]:
    """Each symbol's open-to-close move today, as a fraction."""
    first: dict[str, float] = {}
    last: dict[str, float] = {}
    for b in csv_to_bars(files.read(f"data/bars/1min/{day}.csv") or ""):
        first.setdefault(b.symbol, b.open)
        last[b.symbol] = b.close
    return {s: last[s] / first[s] - 1 for s in first if s in last and first[s]}


def _trades(files: FileStore, day: str) -> list[dict]:
    return json.loads(files.read(f"data/trades/{day}.json") or "[]")


def build(files: FileStore, day: str) -> dict:
    trades = _trades(files, day)
    net = round(sum(t["net_pnl"] for t in trades), 2)
    month_days = [p for p in files.list("data/trades") if p.split("/")[-1].startswith(day[:7])]
    mtd = round(sum(sum(t["net_pnl"] for t in json.loads(files.read(p) or "[]")) for p in month_days), 2)
    moves = _day_moves(files, day)
    spy = round(ACCOUNT * moves["SPY"], 2) if "SPY" in moves else None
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
    lines += ["", f"By instrument (buy-and-hold is ${BENCHMARK_CAPITAL_USD:,} held open to close):"]
    for g, syms in GROUPS.items():
        parts = []
        for sym in syms:
            st = [t for t in trades if t["symbol"] == sym]
            pnl = sum(t["net_pnl"] for t in st)
            bh = f"${BENCHMARK_CAPITAL_USD * moves[sym]:,.0f}" if sym in moves else "n/a"
            parts.append(f"{sym} ${pnl:,.0f} ({len(st)} trades) vs {bh}")
        lines.append(f"- {g}: " + "; ".join(parts))
    from .. import premarket
    lines += ["", "Morning market bias (an input only; it never trades):", *premarket.report_lines(files, day)]
    from .. import shadow_overnight
    lines += ["", "Intraday vs overnight hold, side by side (your pick: test both; overnight is a shadow, no orders):", *shadow_overnight.report_lines(files, day)]
    movement = json.loads(files.read(f"data/movement/{day}.json") or "null")
    if movement:
        sat = {k: v for k, v in movement.items() if v.get("status") != "active"}
        lines += ["", "Market movement (we only trade when an ETF is moving enough):"]
        if not sat:
            lines.append("- All ETFs were moving enough to trade.")
        elif len(sat) == len(movement):
            lines.append("- Sat out: market too quiet. No ETF moved enough to trade today. That is fine; "
                         "we don't need to trade every day.")
        for sym, m in sorted(sat.items()):
            lines.append(f"- {sym} sat out: {m.get('reason', 'market too quiet')}.")
    lines += ["", "Trades:"]
    if not trades:
        lines.append("- none")
    for t in trades:
        lines.append(f"- {t['entry_ts'][11:16]} UTC {t['side']} {t['qty']} {t['symbol']}: "
                     f"${t['net_pnl']:,.2f} ({t['exit_reason']})")
    try:
        from .. import tradingview
        tv = tradingview.day_records(files, day)
    except Exception:
        tv = []
    if tv:
        counts: dict[str, int] = {}
        for r in tv:
            counts[r.get("status", "?")] = counts.get(r.get("status", "?"), 0) + 1
        lines += ["", f"TradingView alerts: {len(tv)} received (" +
                  ", ".join(f"{n} {k}" for k, n in sorted(counts.items())) + "). Details in the journal."]
    lines += ["", "Tonight's review (agents propose, plain-code checks decide):"]
    if outcome is None:
        lines.append("- not run yet")
    else:
        results = outcome.get("results", [])
        if not results:
            lines.append(f"- {outcome.get('status', 'no proposals')}.")
        for r in results:
            lines.append(f"- {r['scope']}: {r['path']} -> {r['proposed']}: {r.get('status', '?')} "
                         f"({r.get('stage', '')}: {r.get('reason', '')}).")
        if outcome.get("accepted"):
            lines.append(f"- Live from the next session as settings v{outcome.get('params_version')}.")
    lines += ["", "Discipline:"]
    try:
        from ..review import discipline
        audit = json.loads(files.read(f"review/discipline/{day}.json") or "null")
        if audit and "error" in audit:
            lines.append(f"- The discipline audit failed: {audit['error']}")
        else:
            lines += discipline.summary_lines(audit, (outcome or {}).get("discipline_holds"))
    except Exception as e:
        lines.append(f"- The discipline audit could not be read: {type(e).__name__}")
    alerts = [l for l in journal_text.splitlines() if l.startswith("- ALERT")]
    if alerts:
        lines += ["", "Alerts:", *alerts]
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
