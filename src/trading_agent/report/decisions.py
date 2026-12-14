"""The "why" behind each decision, for the evening report.

Nil (Dec 14 2026): "Make sure the report is detailed as to what data points drove what decisions"
and "what was the outcome of the review for both positive and negative trades". Standing rule in
knowledge-base/rules/evening-report-detail.md.

Everything here reads recorded data only (data/trades, data/decisions, data/movement,
data/premarket, review/outcomes), so the report says what the agent actually saw at the time.
"""

from __future__ import annotations

import json
from datetime import datetime
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
MAX_NOT_TAKEN = 15
MAX_STOP_MOVES = 5


def et(ts: str | None) -> str:
    """'2026-12-14T15:05:00+00:00' -> '10:05 ET'."""
    if not ts:
        return "?"
    try:
        return datetime.fromisoformat(ts).astimezone(ET).strftime("%H:%M ET")
    except ValueError:
        return ts[11:16]


def _pct(x) -> str:
    return f"{x:+.2%}" if isinstance(x, (int, float)) else "?"


def _money(x) -> str:
    return f"-${abs(x):,.2f}" if x < 0 else f"${x:,.2f}"


def _num(x, nd=2) -> str:
    return f"{x:,.{nd}f}" if isinstance(x, (int, float)) else "?"


def _context_bits(e: dict) -> list[str]:
    """The market data the entry checks looked at."""
    bits = []
    b = e.get("bar") or {}
    if b:
        bits.append(f"{b.get('minutes', 5)}-min bar from {et(b.get('start'))}: open {_num(b.get('open'))}, "
                    f"high {_num(b.get('high'))}, low {_num(b.get('low'))}, close {_num(b.get('close'))}, "
                    f"volume {_num(b.get('volume'), 0)}")
    if e.get("atr") is not None:
        bits.append(f"ATR {_num(e['atr'], 3)}")
    if e.get("vwap") is not None:
        bits.append(f"VWAP {_num(e['vwap'])}")
    if e.get("movement"):
        need = e.get("movement_needed")
        bits.append(e["movement"] + (f" (needs {need:.0%})" if isinstance(need, (int, float)) and "needs" not in e["movement"] else ""))
    mb = e.get("morning_bias") or {}
    if mb:
        part = f"morning bias {mb.get('direction', '?')}"
        if mb.get("gap_pct") is not None:
            part += f", pre-market gap {_pct(mb['gap_pct'])}"
        if mb.get("volatility"):
            part += f", expected volatility {mb['volatility']}"
        bits.append(part)
    else:
        bits.append("no morning bias for this ETF")
    if e.get("high_conviction"):
        bits.append("high conviction: " + "; ".join(map(str, e["high_conviction"])))
    if e.get("trend") or e.get("trend_filter"):
        bits.append(f"multi-day trend {e.get('trend') or e.get('trend_filter')}")
    if e.get("regime"):
        bits.append(f"regime {e['regime']}")
    if e.get("day_pnl_pct") is not None:
        bits.append(f"account {_pct(e['day_pnl_pct'])} on the day (daily stop at -1.00%)")
    if e.get("source"):
        bits.append(f"source: {e['source']}")
    return bits


def trade_lines(trades: list[dict], reviews: dict[str, dict], day: str) -> list[str]:
    """Each trade: why it was taken, how it was sized, how its stop moved, why it closed, and the
    review's verdict."""
    if not trades:
        return ["- none"]
    out: list[str] = []
    for i, t in enumerate(trades, start=1):
        dec = t.get("decision") or {}
        e, x = dec.get("entry") or {}, dec.get("exit") or {}
        r = x.get("r_multiple")
        r_txt = f", {r:+.1f}R" if isinstance(r, (int, float)) else ""
        out.append(f"{i}. {et(t.get('entry_ts'))} {t['side']} {t['qty']} {t['symbol']} ({t.get('strategy')}): "
                   f"net {_money(t['net_pnl'])} after ${t.get('spread_cost', 0):,.2f} spread and "
                   f"${t.get('fees', 0):,.2f} fees{r_txt}.")
        signal = e.get("signal") or t.get("entry_reason", "")
        q = e.get("quality")
        out.append(f"   Why in: {signal}" + (f" (setup quality {q:.2f})" if isinstance(q, (int, float)) else "") + ".")
        bits = _context_bits(e) if e else []
        if bits:
            out.append("   Data at entry: " + "; ".join(bits) + ".")
        sz = e.get("sizing") or {}
        if sz:
            fill = e.get("fill") or {}
            slip = fill.get("vs_estimate")
            out.append(
                f"   Size and risk: {sz.get('qty')} shares, stop {_num(sz.get('stop'))} "
                f"({_num(sz.get('stop_atr'))} ATR away), risk ${_num(sz.get('risk_usd'))} of the "
                f"${_num(sz.get('risk_budget_usd'), 0)} budget, ${_num(sz.get('notional'), 0)} position, "
                f"spread about ${_num(sz.get('spread_round_trip_usd'))} round trip"
                + (f"; filled at {_num(fill.get('price'))}, {abs(slip):.3f} {'worse' if slip > 0 else 'better'} "
                   f"than expected" if isinstance(slip, (int, float)) and slip else "") + ".")
        moves = dec.get("stop_moves") or []
        if moves:
            shown = "; ".join(f"{et(m.get('at'))} to {_num(m.get('to'))} ({m.get('rule')}, price "
                              f"{_num(m.get('price'))}, best {_num(m.get('best_price'))})"
                              for m in moves[:MAX_STOP_MOVES])
            more = f"; and {len(moves) - MAX_STOP_MOVES} more" if len(moves) > MAX_STOP_MOVES else ""
            out.append(f"   Stop moves: {shown}{more}.")
        why_out = x.get("why") or t.get("exit_reason", "")
        detail = []
        if x.get("price") is not None:
            detail.append(f"exit {_num(x['price'])} at {et(x.get('at') or t.get('exit_ts'))}")
        if x.get("best_price") is not None:
            detail.append(f"best price {_num(x['best_price'])} (best open gain ${_num(x.get('best_unrealized_usd'))})")
        if x.get("initial_stop") is not None:
            detail.append(f"stop started at {_num(x['initial_stop'])}, ended at {_num(x.get('final_stop'))}")
        if x.get("gain_locked"):
            detail.append("a gain was locked in before the exit")
        out.append(f"   Why out: {why_out}" + (f": {'; '.join(detail)}" if detail else "") + ".")
        rv = reviews.get(f"{day}#{i}")
        if rv:
            out.append(f"   Review ({rv.get('result')}): drove it: {rv.get('what_drove_it')} Worked: "
                       f"{rv.get('what_worked')} Went wrong: {rv.get('what_went_wrong')} Lesson: {rv.get('lesson')}")
        elif reviews is not None:
            out.append("   Review: not reviewed yet.")
    return out


def movement_lines(movement: dict | None) -> list[str]:
    """Every ETF, measured movement against the threshold (Nil's sit-out rule)."""
    if not movement:
        return ["- no movement data recorded"]
    out = []
    sat = [s for s, m in movement.items() if m.get("status") != "active"]
    if len(sat) == len(movement):
        out.append("- Sat out: market too quiet. No ETF moved enough to trade today. That is fine; "
                   "we don't need to trade every day.")
    elif not sat:
        out.append("- All ETFs were moving enough to trade.")
    for sym, m in sorted(movement.items()):
        best = m.get("best_pace")
        need = m.get("need")
        nums = []
        if isinstance(best, (int, float)):
            nums.append(f"best {best:.0%} of a normal day's pace")
        if isinstance(need, (int, float)):
            nums.append(f"needed {need:.0%}")
        if m.get("checks"):
            nums.append(f"{m['checks']} checks")
        tail = f" ({', '.join(nums)})" if nums else ""
        if m.get("status") == "active":
            out.append(f"- {sym} active from {et(m.get('from'))}{tail}.")
        else:
            out.append(f"- {sym} {m.get('status', 'sat out')}: {m.get('reason', 'market too quiet')}{tail}.")
    return out


def not_taken_lines(files, day: str) -> list[str]:
    """Signals the engine, the risk gate or the sit-out rule turned down, with the data at the time."""
    rec = json.loads(files.read(f"data/decisions/{day}.json") or "null") or {}
    items = rec.get("signals_not_taken") or []
    if not items:
        return ["- none"]
    counts: dict[str, int] = {}
    for r in items:
        key = r.get("why", "?").split(":")[0]
        counts[key] = counts.get(key, 0) + 1
    out = [f"- {len(items)} in all: " + ", ".join(f"{n} {k}" for k, n in sorted(counts.items(), key=lambda kv: -kv[1]))]
    for r in items[:MAX_NOT_TAKEN]:
        inp = r.get("inputs") or {}
        data = []
        if inp.get("price") is not None:
            data.append(f"price {_num(inp['price'])}")
        if inp.get("atr") is not None:
            data.append(f"ATR {_num(inp['atr'], 3)}")
        if inp.get("movement"):
            data.append(inp["movement"])
        mb = inp.get("morning_bias") or {}
        if mb.get("direction"):
            data.append(f"morning bias {mb['direction']}")
        if inp.get("trend"):
            data.append(f"trend {inp['trend']}")
        side = f" {r['side']}" if r.get("side") else ""
        out.append(f"- {et(r.get('ts'))} {r.get('symbol')}{side} ({r.get('strategy') or 'n/a'}): {r.get('why')}"
                   + (f". Data: {'; '.join(data)}" if data else "") + ".")
    if len(items) > MAX_NOT_TAKEN:
        out.append(f"- and {len(items) - MAX_NOT_TAKEN} more in the journal.")
    return out


def conviction_lines(files, day: str) -> list[str]:
    """Why the morning bias rated an ETF high conviction (what the overnight shadow may act on)."""
    bias = json.loads(files.read(f"data/premarket/{day}.json") or "null") or {}
    out = []
    for sym, row in sorted((bias.get("symbols") or {}).items()):
        conv = row.get("conviction") or {}
        if conv.get("high"):
            out.append(f"  - {sym} {conv.get('direction')}: " + "; ".join(map(str, conv.get("reasons") or [])))
    return ["  - Why high conviction:", *out] if out else []


def review_lines(outcome: dict | None) -> list[str]:
    """Tonight's review: each proposal with its hypothesis and result, and the lessons kept."""
    if outcome is None:
        return ["- not run yet"]
    out = []
    results = outcome.get("results", [])
    if not results:
        out.append(f"- {outcome.get('status', 'no proposals')}.")
    for r in results:
        out.append(f"- {r['scope']}: {r['path']} -> {r['proposed']}: {r.get('status', '?')} "
                   f"({r.get('stage', '')}: {r.get('reason', '')}).")
        if r.get("hypothesis"):
            out.append(f"  Why it was proposed: {r['hypothesis']}")
    if outcome.get("accepted"):
        out.append(f"- Live from the next session as settings v{outcome.get('params_version')}.")
    tr = outcome.get("trade_reviews") or []
    if tr:
        wins = sum(1 for r in tr if r.get("result") == "win")
        losses = sum(1 for r in tr if r.get("result") == "loss")
        out.append(f"- Trades reviewed: {len(tr)} ({wins} wins, {losses} losses); each verdict is under its trade above.")
    for l in outcome.get("lessons") or []:
        out.append(f"- Lesson kept: {l}")
    return out
