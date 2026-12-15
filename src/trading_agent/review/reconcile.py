"""The reconciler: after the close, check every action the system took against Alpaca's own records.

Plain code, no AI, no opinions. It answers one question: do our records match the broker's?
Nil (Dec 15): "It should review all actions and reconcile.. then another Expert agent should
read the report create the learning loop.. separate responsibilities to avoid cross pollination
or hallucinations". So this module only states facts. The learning expert (review role
"learner") reads its report and draws the lessons; it never writes here, and nothing here
interprets.

Inputs
- the action ledger (data/actions/<day>.json): every order the system sent, changed, cancelled
  or closed, with Alpaca's answer or error
- the recorded trades (the engine's closed trades) and leftover positions (data/carryover/)
- Alpaca: all orders for the day, all fills for the day, positions and equity after the close
- the runner's log lines marked ERROR, WARNING or ALERT

Output: review/reconcile/<day>.json (items numbered R1, R2, ... so the learner can cite them)
and knowledge-base/reconciliation/<day>.md. Status is "clean" or "mismatch". A mismatch means
the day's records can't be trusted as evidence, so the validator holds every strategy change.
"""

from __future__ import annotations

import json
from collections import defaultdict

PNL_TOLERANCE_USD = 1.0
EQUITY_TOLERANCE_USD = 5.0

# Item kinds. "mismatch" kinds make the day's records untrustworthy; the rest are facts to learn from.
MISMATCH_KINDS = {"unrecorded_fills", "pnl_mismatch", "open_after_close", "missing_at_broker",
                  "replace_chain_broken", "equity_mismatch"}


def _f(x, default=0.0) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def _signed(side: str) -> int:
    return 1 if str(side).lower() == "buy" else -1


class _Items:
    def __init__(self):
        self.items: list[dict] = []

    def add(self, kind: str, text: str, **data) -> None:
        self.items.append({"id": f"R{len(self.items) + 1}", "kind": kind,
                           "severity": "mismatch" if kind in MISMATCH_KINDS else "note",
                           "text": text, **{k: v for k, v in data.items() if v is not None}})


def reconcile(day: str, ledger: list[dict], trades: list[dict], carryover: list[dict],
              broker_orders: list[dict], broker_fills: list[dict], positions_after: list[dict],
              account: dict | None, log_lines: list[str]) -> dict:
    """Pure function: compare the system's records with the broker's and list every difference."""
    it = _Items()
    by_id = {o["id"]: o for o in broker_orders if o.get("id")}

    # 1. Every action the system took, and what Alpaca shows for it.
    sent = refused = 0
    ours: set[str] = set()
    for a in ledger:
        if a.get("error"):
            refused += 1
            it.add("refused_action", f"{a['action']} {a.get('symbol') or a.get('order_id', '')} was refused: {a['error']}",
                   ts=a.get("ts"), action=a["action"], symbol=a.get("symbol"), order_id=a.get("order_id"),
                   source=a.get("source"))
            continue
        sent += 1
        rid = a.get("result_id")
        if rid:
            ours.add(rid)
        if a.get("order_id"):
            ours.add(a["order_id"])
        if a["action"] in ("submit_entry", "close_position") and rid and rid not in by_id:
            it.add("missing_at_broker", f"{a['action']} {a.get('symbol', '')} got order {rid}, but Alpaca lists no such order today",
                   ts=a.get("ts"), order_id=rid)
        if a["action"] == "replace_stop":
            old = by_id.get(a.get("order_id") or "")
            if old is not None and rid and old.get("replaced_by") not in (None, rid):
                it.add("replace_chain_broken", f"stop {a['order_id']} was changed to {rid}, but Alpaca says it was "
                       f"replaced by {old.get('replaced_by')}", ts=a.get("ts"), order_id=a.get("order_id"))

    # Orders Alpaca has that the system never sent (legs and replacements of ours count as ours).
    def is_ours(o: dict) -> bool:
        seen = set()
        while o and o.get("id") not in seen:
            seen.add(o.get("id"))
            if o.get("id") in ours or o.get("parent") in ours:
                return True
            o = by_id.get(o.get("replaces") or "") or by_id.get(o.get("parent") or "")
        return False

    foreign = [o for o in broker_orders if not is_ours(o)]
    for o in foreign:
        it.add("order_not_sent_by_system",
               f"Alpaca has a {o.get('side')} {o.get('type')} order for {o.get('qty')} {o.get('symbol')} "
               f"({o.get('status')}) that the system did not send today", order_id=o.get("id"),
               symbol=o.get("symbol"), submitted_at=o.get("submitted_at"))

    # 2. Fills: shares and P&L per symbol, broker vs records.
    fills = defaultdict(list)
    for f in broker_fills:
        fills[f.get("symbol")].append(f)
    rec_trades = defaultdict(list)
    for t in trades:
        rec_trades[t["symbol"]].append(t)
    carry = {c["symbol"]: c for c in carryover}
    end_pos = {p.get("symbol"): p for p in positions_after}

    per_symbol = {}
    for sym in sorted(set(fills) | set(rec_trades) | set(carry)):
        fs = fills.get(sym, [])
        broker_shares = sum(abs(_f(f.get("qty"))) for f in fs)
        cash = sum(-_signed(f.get("side")) * _f(f.get("qty")) * _f(f.get("price")) for f in fs)
        ts = rec_trades.get(sym, [])
        rec_shares = sum(2 * abs(int(t["qty"])) for t in ts)
        rec_gross = sum(_f(t.get("gross_pnl")) for t in ts)
        c = carry.get(sym)
        start_qty, start_px = 0, 0.0
        if c:
            start_qty = int(c.get("qty") or 0)
            start_px = _f((c.get("previous") or {}).get("entry_price") or c.get("broker_avg_entry_price"))
            if c.get("fill_price") is not None or c.get("close_order"):
                rec_shares += abs(start_qty)
        p_end = end_pos.get(sym) or {}
        end_qty = int(_f(p_end.get("qty")))
        end_px = _f(p_end.get("current_price"))
        broker_pnl = None
        if not c or start_px:
            broker_pnl = round(cash - start_qty * start_px + end_qty * end_px, 2)
        recorded_pnl = round(rec_gross + _f((c or {}).get("pnl_before_costs")), 2)
        row = {"broker_shares": broker_shares, "recorded_shares": rec_shares, "broker_pnl": broker_pnl,
               "recorded_pnl": recorded_pnl, "recorded_trades": len(ts), "fills": len(fs),
               "left_over_from_earlier": start_qty or None, "open_after_close": end_qty or None}
        per_symbol[sym] = row
        if broker_shares != rec_shares:
            it.add("unrecorded_fills", f"{sym}: Alpaca filled {broker_shares:g} shares, the records account for "
                   f"{rec_shares:g}", symbol=sym, broker_shares=broker_shares, recorded_shares=rec_shares)
        elif broker_pnl is not None and abs(broker_pnl - recorded_pnl) > PNL_TOLERANCE_USD:
            it.add("pnl_mismatch", f"{sym}: Alpaca's fills give ${broker_pnl:,.2f}, the records ${recorded_pnl:,.2f}",
                   symbol=sym, broker_pnl=broker_pnl, recorded_pnl=recorded_pnl)
        if c:
            it.add("unmanaged_position", f"{sym} {start_qty:+d} shares were left open from an earlier session and "
                   + (f"closed at {c['fill_price']}" if c.get("fill_price") else (c.get("closed") or c.get("error") or "a close was sent"))
                   + (f", P&L before costs ${_f(c.get('pnl_before_costs')):,.2f}" if c.get("pnl_before_costs") is not None else ""),
                   symbol=sym, pnl_before_costs=c.get("pnl_before_costs"))
    for sym, p in end_pos.items():
        q = int(_f(p.get("qty")))
        if q:
            it.add("open_after_close", f"{sym} {q:+d} shares were still open after the close "
                   f"(unrealized ${_f(p.get('unrealized_pl')):,.2f})", symbol=sym, qty=q)
            per_symbol.setdefault(sym, {})["open_after_close"] = q

    # 3. Account: equity change vs the P&L the records explain.
    equity_change = None
    if account and account.get("equity") is not None and account.get("last_equity") is not None:
        equity_change = round(_f(account["equity"]) - _f(account["last_equity"]), 2)
    overnight = bool(carry) or any(i["kind"] == "unrecorded_fills" for i in it.items)
    if overnight:  # yesterday's closing equity marked those positions at yesterday's price: not comparable
        it.add("equity_not_checked", "account equity was not compared: positions were carried from an earlier "
               "session or fills are unrecorded, so yesterday's closing equity already counted part of them")
    elif equity_change is not None:
        explained = round(sum(r["broker_pnl"] for r in per_symbol.values() if r.get("broker_pnl") is not None), 2)
        recorded = round(sum(r.get("recorded_pnl", 0.0) for r in per_symbol.values()), 2)
        if abs(equity_change - explained) > EQUITY_TOLERANCE_USD:
            it.add("equity_mismatch", f"account equity changed ${equity_change:,.2f}; Alpaca's own fills explain "
                   f"${explained:,.2f}", equity_change=equity_change, explained_by_fills=explained)
        elif abs(explained - recorded) > EQUITY_TOLERANCE_USD and not any(
                i["kind"] in ("unrecorded_fills", "pnl_mismatch") for i in it.items):
            it.add("pnl_mismatch", f"Alpaca's fills give ${explained:,.2f} for the day, the records ${recorded:,.2f}",
                   broker_pnl=explained, recorded_pnl=recorded)

    # 4. The system's own errors and warnings.
    for line in log_lines:
        if any(w in line for w in ("ERROR", "WARNING", "ALERT")):
            it.add("system_error", line[:300])

    mism = [i for i in it.items if i["severity"] == "mismatch"]
    counts = {"actions": len(ledger), "refused": refused, "broker_orders": len(broker_orders),
              "broker_fills": len(broker_fills), "recorded_trades": len(trades),
              "not_sent_by_system": len(foreign), "mismatches": len(mism), "items": len(it.items)}
    return {"day": day, "status": "mismatch" if mism else "clean", "counts": counts,
            "equity_change": equity_change, "per_symbol": per_symbol, "items": it.items}


def to_markdown(rep: dict) -> str:
    lines = [f"# Reconciliation {rep['day']}", "",
             "_Written by the reconciler (plain code). Facts only: the system's records compared with "
             "Alpaca's. Lessons are the learning expert's job, in the trade reviews and lessons._", "",
             f"- Status: **{rep['status']}**"]
    if rep.get("error"):
        lines += [f"- The reconciliation could not run: {rep['error']}", ""]
        return "\n".join(lines) + "\n"
    c = rep["counts"]
    lines += [f"- Orders the system sent or changed: {c['actions']} ({c['refused']} refused by Alpaca)",
              f"- Alpaca orders today: {c['broker_orders']}; fills: {c['broker_fills']}; "
              f"recorded trades: {c['recorded_trades']}",
              f"- Orders the system didn't send: {c['not_sent_by_system']}"]
    if rep.get("equity_change") is not None:
        lines.append(f"- Account equity change: ${rep['equity_change']:,.2f}")
    if rep["per_symbol"]:
        lines += ["", "| Symbol | Alpaca shares | Recorded shares | Alpaca P&L | Recorded P&L |", "|---|---|---|---|---|"]
        for s, r in rep["per_symbol"].items():
            bp = r.get("broker_pnl")
            lines.append(f"| {s} | {r.get('broker_shares', 0):g} | {r.get('recorded_shares', 0):g} | "
                         f"{'n/a' if bp is None else f'${bp:,.2f}'} | ${r.get('recorded_pnl', 0.0):,.2f} |")
    if rep["items"]:
        lines += ["", "## Items", ""]
        lines += [f"- {i['id']} [{i['severity']}, {i['kind']}] {i['text']}" for i in rep["items"]]
    else:
        lines += ["", "Everything matched."]
    return "\n".join(lines) + "\n"


def _read_json(files, path, default):
    try:
        return json.loads(files.read(path) or "null") or default
    except Exception:  # noqa: BLE001
        return default


def run(files, day: str, broker, closed_trades, log_lines: list[str]) -> dict:
    """Gather the inputs, reconcile, and write the report. Raises if Alpaca can't be read."""
    ledger = _read_json(files, f"data/actions/{day}.json", [])
    carryover = _read_json(files, f"data/carryover/{day}.json", [])
    trades = [t.to_dict() if hasattr(t, "to_dict") else dict(t) for t in closed_trades]
    rep = reconcile(day, ledger, trades, carryover, broker.orders_for_day(day), broker.fills_for_day(day),
                    broker.positions_detail(), broker.account_detail(), log_lines)
    save(files, day, rep)
    return rep


def save(files, day: str, rep: dict) -> None:
    files.write(f"review/reconcile/{day}.json", json.dumps(rep, indent=1, default=str) + "\n", f"Reconciliation {day}")
    files.write(f"knowledge-base/reconciliation/{day}.md", to_markdown(rep), f"Reconciliation {day}")


def write_failed(files, day: str, error: str) -> None:
    save(files, day, {"day": day, "status": "failed", "error": error[:400], "counts": {}, "per_symbol": {}, "items": []})


def load(files, day: str) -> dict | None:
    return _read_json(files, f"review/reconcile/{day}.json", None)


def trustworthy(files, day: str) -> tuple[bool, str]:
    """For the validator: may today's records be used as evidence for a strategy change?"""
    rep = load(files, day)
    if rep is None:
        return True, "no reconciliation for this day"  # backtest-only days, older days
    if rep.get("status") == "failed":
        return False, f"the reconciliation could not run ({rep.get('error', '')[:120]})"
    if rep.get("status") == "mismatch":
        n = rep.get("counts", {}).get("mismatches", 0)
        return False, f"the records don't match Alpaca's ({n} mismatch{'es' if n != 1 else ''})"
    return True, "records match Alpaca's"
