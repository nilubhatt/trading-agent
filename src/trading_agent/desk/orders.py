"""Desk orders: Nil's own buy, sell, exit, hold and close requests from the trading desk.

The web app only checks and records an order (``create``). The live runner carries it out
(``process``): each minute and, for speed, whenever the desk nudges it. Every entry goes through
``Engine.external_signal`` with the ``manual`` strategy slot and then the same risk gate as the
agent's trades, so the hard limits ($100 risk per trade, 1% daily stop, 10% drawdown halt, caps on
positions and trades, flat by the close) apply unchanged. Exits are always allowed, as for the agent.

Kinds
-----
* ``enter``     open a long or short: now, or when the price trades at or above / at or below a
                level. Optional stop (default 1.5 ATR), optional take-profit, optional share cap
                (it can only make the trade smaller; the engine sizes for the risk budget).
* ``exit_when`` close an open position (the agent's or Nil's) when the price trades at or above /
                at or below a level: a take-profit or a mental stop.
* ``close``     close an open position now (or cancel its waiting entry).
* ``hold``      keep an agent trade open when its strategy says the setup is gone or a profit
                target is hit. Stops, the trailing stop, the guardrails and the end-of-day flatten
                still close it. ``release`` ends a hold.

Every order is a file under ``signals/desk/<day>/`` (synced to GitHub) and every manual trade or
close is logged as a manual override for the Discipline check and the evening report.
"""

from __future__ import annotations

import json
import re
import uuid
from datetime import datetime, timedelta, timezone

from ..clock import ET, session_day
from ..models import EnterAction, ExitAction, Side
from ..universe import UNIVERSE

STRATEGY = "manual"
KINDS = ("enter", "exit_when", "close", "hold")
TRIGGERS = ("now", "above", "below")
NOW_MAX_AGE = timedelta(minutes=3)     # a "now" order the runner sees later than this is dropped
HOLDABLE_EXITS = ("setup no longer valid", "profit target")
MAX_QTY = 100_000
MAX_NOTE = 200
_NOTE_OK = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def folder(day: str) -> str:
    return f"signals/desk/{day}"


def _num(v, what: str) -> float | None:
    if v in (None, ""):
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        raise ValueError(f"{what} must be a number")
    if not x > 0 or x != x or x > 1_000_000:
        raise ValueError(f"{what} must be a positive price")
    return round(x, 2)


def parse(data: dict) -> dict:
    """Check the shape of a desk order. Raises ValueError with a plain reason."""
    if not isinstance(data, dict):
        raise ValueError("order must be a JSON object")
    allowed = {"kind", "symbol", "side", "trigger", "price", "stop", "take_profit", "max_qty", "note", "on"}
    extra = set(data) - allowed
    if extra:
        raise ValueError(f"unknown fields {sorted(extra)}")
    kind = str(data.get("kind", "")).strip().lower()
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {', '.join(KINDS)}")
    symbol = str(data.get("symbol", "")).strip().upper()
    if symbol not in UNIVERSE:
        raise ValueError(f"'{symbol}' is not one of the ETFs we trade ({', '.join(UNIVERSE)})")
    note = _NOTE_OK.sub(" ", str(data.get("note") or ""))[:MAX_NOTE].strip()
    out = {"kind": kind, "symbol": symbol, "note": note}
    if kind == "hold":
        out["on"] = bool(data.get("on", True))
        return out
    if kind == "close":
        return out
    trigger = str(data.get("trigger") or ("now" if kind == "enter" else "")).strip().lower()
    if trigger not in TRIGGERS or (kind == "exit_when" and trigger == "now"):
        raise ValueError("trigger must be now, above or below" if kind == "enter" else "trigger must be above or below")
    level = _num(data.get("price"), "trigger price")
    if trigger != "now" and level is None:
        raise ValueError("a trigger price is needed")
    out.update(trigger=trigger, price=level if trigger != "now" else None)
    if kind == "exit_when":
        return out
    side = str(data.get("side", "")).strip().lower()
    side = {"buy": "long", "long": "long", "sell": "short", "short": "short"}.get(side)
    if side is None:
        raise ValueError("side must be buy (long) or sell (short)")
    stop = _num(data.get("stop"), "stop")
    tp = _num(data.get("take_profit"), "take-profit")
    qty = data.get("max_qty")
    if qty in (None, ""):
        qty = None
    else:
        try:
            qty = int(qty)
        except (TypeError, ValueError):
            raise ValueError("max shares must be a whole number")
        if not 0 < qty <= MAX_QTY:
            raise ValueError("max shares must be above zero")
    ref = level  # where it would trigger; a "now" order is checked against the live price by the engine
    if ref is not None and stop is not None:
        if (side == "long" and stop >= ref) or (side == "short" and stop <= ref):
            raise ValueError("the stop is on the wrong side of the trigger price")
    if ref is not None and tp is not None:
        if (side == "long" and tp <= ref) or (side == "short" and tp >= ref):
            raise ValueError("the take-profit is on the wrong side of the trigger price")
    if stop is not None and tp is not None:
        if (side == "long" and tp <= stop) or (side == "short" and tp >= stop):
            raise ValueError("the take-profit is on the wrong side of the stop")
    out.update(side=side, stop=stop, take_profit=tp, max_qty=qty)
    return out


# ---- storage ---------------------------------------------------------------------------------------

def _write(files, rec: dict, msg: str) -> None:
    out = {k: v for k, v in rec.items() if k != "_path"}
    files.write(f"{folder(rec['day'])}/{rec['id']}.json", json.dumps(out, indent=1, default=str) + "\n", msg)


def create(files, order: dict, who: str, now: datetime | None = None, parent: str | None = None) -> dict:
    """Record a checked order as working. Holds replace the symbol's earlier hold for the day."""
    now = now or datetime.now(timezone.utc)
    day = session_day(now)
    oid = f"{now.astimezone(ET).strftime('%H%M%S')}-{uuid.uuid4().hex[:6]}"
    rec = {**order, "id": oid, "day": day, "created": now.isoformat(), "who": who,
           "status": "working", "reason": "", "history": [{"at": now.isoformat(), "status": "working"}]}
    if parent:
        rec["parent"] = parent
    if order["kind"] == "hold":
        for old in day_records(files, day):
            if old["kind"] == "hold" and old["symbol"] == order["symbol"] and old["status"] == "active":
                mark(files, old, "released", "replaced by a newer hold switch", now)
        rec["status"] = "active" if order["on"] else "released"
        rec["history"] = [{"at": now.isoformat(), "status": rec["status"]}]
    _write(files, rec, f"Desk order {oid}")
    return rec


def day_records(files, day: str) -> list[dict]:
    out = []
    for path in files.list(folder(day)):
        if path.endswith(".json"):
            text = files.read(path)
            if text:
                try:
                    out.append({**json.loads(text), "_path": path})
                except json.JSONDecodeError:
                    continue
    return sorted(out, key=lambda r: (r.get("created", ""), r.get("id", "")))


def get(files, day: str, oid: str) -> dict | None:
    if not re.fullmatch(r"[0-9]{6}-[0-9a-f]{6}", oid or ""):
        return None
    text = files.read(f"{folder(day)}/{oid}.json")
    return json.loads(text) if text else None


def mark(files, rec: dict, status: str, reason: str, now: datetime | None = None, **extra) -> dict:
    now = now or datetime.now(timezone.utc)
    rec = {**rec, **extra, "status": status, "reason": reason}
    rec["history"] = list(rec.get("history", [])) + [{"at": now.isoformat(), "status": status, "reason": reason}]
    _write(files, rec, f"Desk order {rec['id']} {status}")
    return rec


def cancel(files, day: str, oid: str, now: datetime | None = None) -> dict:
    rec = get(files, day, oid)
    if rec is None:
        raise KeyError("no such order today")
    if rec["status"] != "working":
        raise ValueError(f"order is already {rec['status']}")
    return mark(files, rec, "cancelled", "cancelled on the desk", now)


def holds(files, day: str) -> set[str]:
    return {r["symbol"] for r in day_records(files, day) if r["kind"] == "hold" and r["status"] == "active"}


def drop_held_exits(actions: list, held: set[str]) -> tuple[list, list]:
    """Remove the strategy exits Nil asked to hold. Stops, guardrail and end-of-day exits stay."""
    keep, dropped = [], []
    for a in actions:
        if isinstance(a, ExitAction) and a.symbol in held and a.reason in HOLDABLE_EXITS:
            dropped.append(a)
        else:
            keep.append(a)
    return keep, dropped


# ---- carrying orders out (called by the live runner) ----------------------------------------------

def touched(rec: dict, bars, last: float | None) -> bool:
    """Has the price traded at the trigger level since the order was placed?"""
    if rec.get("trigger") in (None, "now"):
        return True
    level = rec["price"]
    since = datetime.fromisoformat(rec["created"])
    highs = [b.high for b in bars if b.symbol == rec["symbol"] and b.ts >= since.replace(second=0, microsecond=0)
             and b.ts + timedelta(minutes=1) > since]
    lows = [b.low for b in bars if b.symbol == rec["symbol"] and b.ts >= since.replace(second=0, microsecond=0)
            and b.ts + timedelta(minutes=1) > since]
    if last is not None:
        highs.append(last)
        lows.append(last)
    if rec["trigger"] == "above":
        return any(h >= level for h in highs)
    return any(lo <= level for lo in lows)


def process(files, engine, day: str, now: datetime, equity: float, prices: dict[str, float], bars,
            paused: dict | None, execute, log=lambda msg: None) -> dict:
    """Carry out working desk orders, oldest first. ``execute(actions)`` sends actions through the
    risk gate and returns ``[(sent, reason), ...]``. Returns counts for the tick summary."""
    from ..review import discipline

    done = {"sent": 0, "refused": 0, "waiting": 0}
    for rec in day_records(files, day):
        if rec["status"] != "working" or rec["kind"] == "hold":
            continue
        sym = rec["symbol"]
        created = datetime.fromisoformat(rec["created"])
        if rec.get("trigger") == "now" or rec["kind"] == "close":
            if now - created > NOW_MAX_AGE:
                mark(files, rec, "expired", "too old by the time the runner saw it", now)
                continue
        price = prices.get(sym) or engine.last_price.get(sym)

        if rec["kind"] in ("close", "exit_when"):
            has_trade = sym in engine.open_trades
            if rec["kind"] == "exit_when":
                state = _exit_target(files, day, rec, engine)
                if state == "wait":
                    done["waiting"] += 1  # its entry has not triggered or filled yet
                    continue
                if state != "ok":
                    mark(files, rec, "done", state, now)
                    continue
                if "trade_entry" not in rec:
                    rec = mark(files, rec, "working", "watching the open position", now,
                               trade_entry=engine.open_trades[sym].entry_ts.isoformat())
                if not touched(rec, bars, price):
                    done["waiting"] += 1
                    continue
            elif not has_trade and sym not in engine.pending:
                mark(files, rec, "refused", f"no open {sym} position", now)
                done["refused"] += 1
                continue
            what = "take-profit / exit level reached" if rec["kind"] == "exit_when" else "closed on the desk"
            reason = f"desk: {rec.get('note') or what}"
            sent, why = execute([ExitAction(sym, reason)])[0]
            if sent:
                mark(files, rec, "sent", f"exit sent to the broker at about {price}", now, at_price=price)
                discipline.log_override(files, "manual-close", rec.get("who", "nil"), reason,
                                        {"order": rec["id"], "symbol": sym, "price": price}, now=now)
                done["sent"] += 1
            else:
                mark(files, rec, "refused", why, now)
                done["refused"] += 1
            continue

        # enter
        if paused:
            mark(files, rec, "refused", f"manual pause by {paused.get('who', '?')}", now)
            done["refused"] += 1
            continue
        if not touched(rec, bars, price):
            done["waiting"] += 1
            continue
        side = Side(rec["side"])
        action, why = engine.external_signal(sym, side, rec.get("stop"), STRATEGY,
                                             rec.get("note") or "desk order", now, price, equity,
                                             source="trading desk", filters=False, max_qty=rec.get("max_qty"))
        if action is None:
            mark(files, rec, "refused", why, now)
            log(f"desk {rec['id']} {side.value} {sym} refused: {why}")
            done["refused"] += 1
            continue
        sent, why = execute([action])[0]
        if not sent:
            mark(files, rec, "refused", f"risk gate: {why}", now)
            done["refused"] += 1
            continue
        rec = mark(files, rec, "sent", f"{action.qty} shares sent to the broker, stop {action.stop_price}", now,
                   qty=action.qty, stop_sent=action.stop_price, at_price=price)
        discipline.log_override(files, "manual-trade", rec.get("who", "nil"),
                                f"{side.value} {action.qty} {sym} from the desk",
                                {"order": rec["id"], "symbol": sym, "qty": action.qty, "stop": action.stop_price,
                                 "price": price, "take_profit": rec.get("take_profit")}, now=now)
        done["sent"] += 1
        if rec.get("take_profit"):
            create(files, {"kind": "exit_when", "symbol": sym, "note": "take-profit",
                           "trigger": "above" if side is Side.LONG else "below", "price": rec["take_profit"]},
                   rec.get("who", "nil"), now, parent=rec["id"])
    return done


def _exit_target(files, day: str, rec: dict, engine) -> str:
    """"ok" when the position this exit order is for is open, "wait" while its entry is still on
    the way, otherwise the reason it is done. An exit order belongs to one trade: a take-profit to
    the trade its desk entry opened, any other exit order to the trade open when it was first seen."""
    sym = rec["symbol"]
    t = engine.open_trades.get(sym)
    if rec.get("parent"):
        parent = get(files, day, rec["parent"]) or {}
        if parent.get("status") == "working" or (parent.get("status") == "sent" and sym in engine.pending):
            return "wait"
        if t is None or t.strategy != STRATEGY:
            return "the position it was for has closed"
    if t is None:
        return "no open position (already closed)"
    if rec.get("trade_entry") and t.entry_ts.isoformat() != rec["trade_entry"]:
        return "the position it was for has closed"
    return "ok"


def expire_day(files, day: str, now: datetime | None = None) -> list[str]:
    """After the close: working orders lapse (every desk order is a day order). One line each for
    the journal."""
    lines = []
    for rec in day_records(files, day):
        if rec["status"] == "working":
            rec = mark(files, rec, "expired", "day order, not triggered before the close", now)
        if rec["kind"] == "hold" and rec["status"] == "active":
            rec = mark(files, rec, "released", "end of day", now)
        what = f"{rec['kind']} {rec.get('side', '')} {rec['symbol']}".replace("  ", " ")
        lvl = f" {rec['trigger']} {rec['price']}" if rec.get("price") else ""
        lines.append(f"{rec['created'][11:16]} UTC {what}{lvl}: {rec['status']}"
                     + (f" ({rec['reason']})" if rec.get("reason") else ""))
    return lines
