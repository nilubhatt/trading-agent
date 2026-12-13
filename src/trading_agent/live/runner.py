"""The live (paper) runner. ``tick()`` is called once a minute during market hours.

Each tick:
1. Load state. On a new session: load today's params, build a fresh engine, warm up its
   indicators on recent bars, and record the day's starting equity for the guardrails.
2. Sync with the broker: record entry fills, stops that fired, and exits that completed.
3. Feed newly completed 5-minute bars (built from 1-minute bars) to the engine.
4. Check the guardrails against the account's equity; flatten everything on a breach.
5. Carry out the engine's actions at the broker. Save state.

After the close, ``end_of_day()`` writes the journal, the day's bars and trades to the
knowledge base so the nightly review (either version) can work from the repo alone.
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta, timezone

from .. import params as params_mod
from ..backtest.data import bars_to_csv, resample
from ..clock import ET, session_day
from ..engine import Engine
from ..guardrails import GuardState, RiskGuard
from ..knowledge import journal
from ..models import EnterAction, ExitAction, MoveStopAction
from ..storage import FileStore
from .broker import Broker
from .state import StateStore

BAR_MINUTES = 5
WARMUP_DAYS = 3


def _log(state: dict, msg: str) -> None:
    state.setdefault("log", []).append(f"{datetime.now(timezone.utc).isoformat()} {msg}")
    state["log"] = state["log"][-500:]


def tick(broker: Broker, store: StateStore, files: FileStore, now: datetime | None = None) -> dict:
    state = store.load() or {}
    clock = broker.clock()
    now = now or clock.timestamp
    if not clock.is_open:
        return {"status": "market closed"}

    acct = broker.account()
    day = session_day(now)

    if state.get("day") != day:
        state = _start_session(state, broker, files, day, acct.last_equity, now)

    engine: Engine = state["engine"]
    orders: dict = state["orders"]  # symbol -> {"entry": id, "stop": id, "exit": id, "exit_reason": str}

    _sync_fills(engine, broker, orders, state)

    # New completed bars since the last one processed.
    since = state["last_bar_end"]
    minute_bars = broker.bars(engine.symbols, since, now)
    five = [b for b in resample(minute_bars, BAR_MINUTES)
            if b.ts >= since and b.ts + timedelta(minutes=BAR_MINUTES) <= now]
    state["today_bars"].extend(minute_bars)

    actions = list(engine.check_guard(acct.equity, now))
    for b in five:
        actions += engine.on_bar(b, acct.equity)
    if five:
        state["last_bar_end"] = max(b.ts for b in five) + timedelta(minutes=BAR_MINUTES)

    _execute(actions, engine, broker, orders, state)
    store.save(state)
    return {"status": "ok", "bars": len(five), "actions": len(actions),
            "open": list(engine.open_trades), "equity": acct.equity}


def _start_session(old: dict, broker: Broker, files: FileStore, day: str, equity: float, now: datetime) -> dict:
    guard_state = old.get("guard") or GuardState(high_water_mark=equity)
    guard = RiskGuard(guard_state)
    params = params_mod.merged(json.loads(files.read("config/params.json") or "{}"))
    engine = Engine(params, guard, bar_minutes=BAR_MINUTES)

    session_open = datetime.fromisoformat(f"{day}T09:30:00").replace(tzinfo=ET).astimezone(timezone.utc)

    # Warm up ATR on the last few sessions so the first signals of the day have context.
    warm = broker.bars(engine.symbols, session_open - timedelta(days=WARMUP_DAYS + 2), session_open)
    for b in resample(warm, BAR_MINUTES):
        if b.symbol in engine.atr:
            engine.atr[b.symbol].update(b.high, b.low, b.close)

    engine.start_day(day, equity)
    state = {
        "day": day, "engine": engine, "guard": guard_state, "orders": {},
        "last_bar_end": session_open, "today_bars": [], "params_version": params.get("version"),
        "finalized": False, "log": old.get("log", []),
    }
    _log(state, f"session {day} started, equity {equity:,.2f}, params v{params.get('version')}")
    return state


def _sync_fills(engine: Engine, broker: Broker, orders: dict, state: dict) -> None:
    positions = broker.positions()
    for sym in list(engine.pending):
        o = orders.get(sym, {})
        if not o.get("entry"):
            continue
        st = broker.order(o["entry"])
        if st.status == "filled":
            engine.on_entry_fill(sym, st.filled_avg_price, st.filled_qty, st.filled_at)
            o["stop"] = st.stop_leg_id
            _log(state, f"entry filled {sym} {st.filled_qty} @ {st.filled_avg_price}")
        elif st.status in ("canceled", "rejected", "expired"):
            engine.on_entry_cancelled(sym)
            orders.pop(sym, None)
            _log(state, f"entry {st.status} {sym}")

    for sym in list(engine.open_trades):
        o = orders.get(sym, {})
        if o.get("exit"):
            st = broker.order(o["exit"])
            if st.status == "filled":
                engine.on_exit_fill(sym, st.filled_avg_price, st.filled_at, o.get("exit_reason", "exit"))
                orders.pop(sym, None)
            continue
        if positions.get(sym, 0) == 0 and o.get("stop"):
            st = broker.order(o["stop"])
            if st.status == "filled":
                t = engine.open_trades[sym]
                reason = "trailing stop (gain locked)" if t.locked_in else "stop loss"
                engine.on_exit_fill(sym, st.filled_avg_price, st.filled_at, reason)
                orders.pop(sym, None)
                _log(state, f"stop filled {sym} @ {st.filled_avg_price}")


def _execute(actions, engine: Engine, broker: Broker, orders: dict, state: dict) -> None:
    for a in actions:
        try:
            if isinstance(a, EnterAction):
                cid = f"ta-{a.symbol}-{uuid.uuid4().hex[:10]}"
                oid = broker.submit_entry(a.symbol, a.side, a.qty, a.stop_price, cid)
                orders[a.symbol] = {"entry": oid}
                _log(state, f"enter {a.side.value} {a.qty} {a.symbol} stop {a.stop_price} ({a.reason})")
            elif isinstance(a, MoveStopAction):
                stop_id = orders.get(a.symbol, {}).get("stop")
                if stop_id:
                    broker.replace_stop(stop_id, a.stop_price)
                    _log(state, f"stop {a.symbol} -> {a.stop_price}")
            elif isinstance(a, ExitAction):
                o = orders.setdefault(a.symbol, {})
                if a.symbol in engine.pending and o.get("entry"):
                    broker.cancel(o["entry"])
                    engine.on_entry_cancelled(a.symbol)
                    continue
                if o.get("exit"):
                    continue
                if o.get("stop"):
                    broker.cancel(o["stop"])
                o["exit"] = broker.close_position(a.symbol)
                o["exit_reason"] = a.reason
                _log(state, f"exit {a.symbol}: {a.reason}")
        except Exception as e:  # keep going; the broker-side stop still protects the position
            _log(state, f"ERROR {type(a).__name__} {a.symbol}: {e}")


def end_of_day(broker: Broker, store: StateStore, files: FileStore) -> dict:
    """After the close: make sure we are flat, then write the day to the knowledge base."""
    state = store.load()
    if not state or state.get("finalized"):
        return {"status": "nothing to do"}
    engine: Engine = state["engine"]
    orders = state["orders"]
    _sync_fills(engine, broker, orders, state)
    if engine.open_trades:  # should never happen; flatten now and record it loudly
        _log(state, f"WARNING positions open after close: {list(engine.open_trades)}")
        _execute(engine.flatten_all("end of day safety flatten"), engine, broker, orders, state)

    day = state["day"]
    acct = broker.account()
    day_bars = sorted({(b.ts, b.symbol): b for b in state["today_bars"]}.values(), key=lambda b: (b.ts, b.symbol))
    files.write(f"data/bars/1min/{day}.csv", bars_to_csv(day_bars), f"Bars for {day}")
    journal.write_day(files, day=day, trades=engine.closed, rejections=engine.rejections,
                      guard=engine.guard.state, start_equity=engine.guard.state.day_start_equity,
                      end_equity=acct.equity, params_version=state.get("params_version"),
                      log=state.get("log", [])[-50:])
    state["finalized"] = True
    store.save(state)
    return {"status": "finalized", "day": day, "trades": len(engine.closed)}
