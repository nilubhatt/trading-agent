"""The live (paper) runner. ``tick()`` is called once a minute during market hours.

Each tick:
1. Load state. On a new session: load today's params, build a fresh engine, warm up its
   indicators on recent bars, and record the day's starting equity for the guardrails.
2. Sync with the broker: record entry fills, stops that fired, and exits that completed.
3. Feed newly completed 5-minute bars (built from 1-minute bars) to the engine.
4. Check the guardrails against the account's equity; flatten everything on a breach.
5. Carry out the engine's actions at the broker. Save state.

After the close, ``end_of_day()`` writes the journal, the day's bars and trades to the
knowledge base and prepares the review packet, so the nightly review (either version) can
work from those files alone.

Two plain-code checks sit between the engine and the broker:
* settings are only used if their signature verifies (``signing.py``); otherwise the runner
  keeps the last verified settings (or the built-in defaults) and raises an alert;
* every action passes the risk gate (``risk_gate.py``) before it is sent.
"""

from __future__ import annotations

import json
import time
import uuid
from datetime import datetime, timedelta, timezone

from .. import params as params_mod
from .. import signing
from ..backtest.data import bars_to_csv, resample
from ..clock import ET, in_regular_session, session_day
from ..engine import Engine
from ..guardrails import GuardState, RiskGuard
from .. import tradingview
from ..knowledge import journal
from ..models import EnterAction, ExitAction, MoveStopAction, Side
from ..risk_gate import RiskGate
from ..storage import FileStore
from . import actions as action_ledger
from . import overnight
from .broker import Broker
from .state import StateStore

BAR_MINUTES = 5
WARMUP_DAYS = 3
RANGE_HISTORY_DAYS = 21  # calendar days of 5-minute bars, about 14 sessions, for the sit-out filter


def _log(state: dict, msg: str) -> None:
    state.setdefault("log", []).append(f"{datetime.now(timezone.utc).isoformat()} {msg}")
    state["log"] = state["log"][-500:]


def early_close_hhmm(clock, now: datetime) -> str | None:
    """'HH:MM' (ET) when today's session closes before 16:00 by the exchange calendar Alpaca's clock gives, else None."""
    nc = getattr(clock, "next_close", None)
    if not nc:
        return None
    close_et = nc.astimezone(ET)
    if close_et.date() != now.astimezone(ET).date() or close_et.hour >= 16 or nc <= now:
        return None
    return close_et.strftime("%H:%M")


def close_out_actions(engine: Engine, clock, now: datetime) -> list:
    """Flat by the close on the clock, not only when a price bar arrives: at 15:55 ET, or 5 minutes before an early
    close (when the early close also stops new entries 30 minutes before it). Nothing to do when nothing is open."""
    early = early_close_hhmm(clock, now)
    if early:
        engine.set_early_close(early)
    if (engine.open_trades or engine.pending) and now.astimezone(ET).time() >= engine.flat_time():
        why = f"flat 5 minutes before the early close ({early} ET)" if early else "flat by the close"
        return engine.flatten_all(why)
    return []


def tick(broker: Broker, store: StateStore, files: FileStore, now: datetime | None = None) -> dict:
    """One minute of trading. If anything in it fails, the last saved state gets an alert and an error count
    (so the evening report and the desk show it), and the error is raised again (so the AWS error count shows it)."""
    try:
        return _tick(broker, store, files, now)
    except Exception as e:
        record_tick_error(store, e, now)
        raise


def record_tick_error(store: StateStore, err: Exception, now: datetime | None = None) -> None:
    try:
        state = store.load() or {}
        when = (now or datetime.now(timezone.utc)).isoformat(timespec="seconds")
        state["tick_errors"] = int(state.get("tick_errors", 0)) + 1
        state["last_tick_error"] = f"{when} {type(err).__name__}: {err}"[:300]
        msg = f"ALERT: a trading minute failed ({type(err).__name__}: {str(err)[:160]}); errors so far today: " \
              f"{state['tick_errors']}"
        alerts = state.setdefault("alerts", [])
        if not any(str(a).startswith(f"ALERT: a trading minute failed ({type(err).__name__}") for a in alerts):
            alerts.append(msg)
        _log(state, f"ERROR tick failed: {type(err).__name__}: {err}")
        store.save(state)
    except Exception:  # noqa: BLE001  the store itself failing: nothing more can be written
        pass


def _tick(broker: Broker, store: StateStore, files: FileStore, now: datetime | None = None) -> dict:
    state = store.load() or {}
    clock = broker.clock()
    now = now or clock.timestamp
    if not clock.is_open:
        return {"status": "market closed"}

    acct = broker.account()
    day = session_day(now)

    if state.get("day") != day:
        previous = getattr(state.get("engine"), "open_trades", None) or {}
        state = _start_session(state, broker, files, day, acct.last_equity, now)
        state["previous_open"] = {s: _trade_note(t) for s, t in previous.items()}
    broker = action_ledger.wrap(broker, state)  # every order sent, changed or cancelled is written down
    try:  # the overnight hold's shares are sold at the open (never treated as leftovers)
        if state.get("overnight_morning_done") != day:
            state["overnight_unsold"] = sorted(overnight.morning(broker, state, files, day, now, _log))
            try:  # before the guard sees today's equity; on failure the night counts, as before option 2
                night = overnight.night_result(broker, files, day, now)
                if night is not None:
                    state["engine"].guard.set_night_result(night)
            except Exception as e:  # noqa: BLE001
                _log(state, f"ERROR overnight hold night result: {type(e).__name__}: {e}")
            if not state["overnight_unsold"]:
                state["overnight_morning_done"] = day
    except Exception as e:  # noqa: BLE001  try again next minute; day trades in those funds wait
        state["overnight_unsold"] = sorted(overnight.unsold(files))
        _log(state, f"ERROR overnight hold morning step: {type(e).__name__}: {e}")
    if not state.get("leftovers_checked"):  # flat by the close: anything still open is a leftover
        try:
            close_leftovers(broker, state, files, day, known=set(state["engine"].open_trades)
                            | set(state["engine"].pending) | set(state.get("overnight_unsold") or [])
                            | overnight.unsold(files), previous=state.get("previous_open"))
            # done only once every leftover is flat at Alpaca; until then, try again each minute
            state["leftovers_checked"] = not unresolved_leftovers(state)
        except Exception as e:  # noqa: BLE001  try again next minute
            _log(state, f"ERROR checking for positions left open: {type(e).__name__}: {e}")

    engine: Engine = state["engine"]
    orders: dict = state["orders"]  # symbol -> {"entry": id, "stop": id, "exit": id, "exit_reason": str}

    engine.tick_now = now  # for the decision log's lag figure only
    _sync_fills(engine, broker, orders, state)

    # New completed bars since the last one processed.
    since = state["last_bar_end"]
    minute_bars = broker.bars(engine.symbols, since, now)
    five = [b for b in resample(minute_bars, BAR_MINUTES)
            if b.ts >= since and b.ts + timedelta(minutes=BAR_MINUTES) <= now]
    state["today_bars"].extend(minute_bars)

    actions = list(engine.check_guard(acct.equity, now))
    actions += close_out_actions(engine, clock, now)
    for b in five:
        actions += engine.on_bar(b, acct.equity)
    actions = _apply_holds(actions, files, day, state)
    paused = _paused(files, state)
    if paused:  # manual pause: no new entries; stops, exits and the end-of-day flatten still run
        for a in [a for a in actions if isinstance(a, EnterAction)]:
            engine.on_entry_cancelled(a.symbol)
            engine.rejections.append({"ts": now.isoformat(), "symbol": a.symbol, "strategy": a.strategy,
                                      "why": f"manual pause by {paused.get('who', '?')}"})
        actions = [a for a in actions if not isinstance(a, EnterAction)]
    if five:
        state["last_bar_end"] = max(b.ts for b in five) + timedelta(minutes=BAR_MINUTES)

    actions = retry_exits(engine, orders) + actions  # an exit the broker refused last time goes again
    _execute(actions, engine, broker, orders, state, now)
    try:  # the overnight hold's 15:55 buy (off unless the guardrail exception exists and Nil signed it on)
        overnight.evening(broker, state, engine, files, day, now, paused, _log, state.get("today_bars"))
    except Exception as e:  # noqa: BLE001  try again next minute, until 15:58
        _log(state, f"ERROR overnight hold evening step: {type(e).__name__}: {e}")
    tv = _tradingview(engine, broker, orders, state, files, day, now, acct.equity, minute_bars, paused)
    desk = _desk(engine, broker, orders, state, files, day, now, acct.equity, {}, paused)
    store.save(state)
    return {"status": "ok", "bars": len(five), "actions": len(actions), "tradingview": tv, "desk": desk,
            "open": list(engine.open_trades), "equity": acct.equity}


def desk_tick(broker: Broker, store: StateStore, files: FileStore, now: datetime | None = None) -> dict:
    """A quick pass the trading desk asks for right after Nil places an order, so it does not wait
    for the next minute. Only syncs fills and carries out desk orders (each through the engine and
    the risk gate); bars and the agent's own signals stay with the minute tick. Runs in the same
    function as the tick, which never runs twice at once, so the two cannot overwrite each other."""
    state = store.load() or {}
    clock = broker.clock()
    now = now or clock.timestamp
    if not clock.is_open or state.get("day") != session_day(now) or state.get("finalized"):
        return {"status": "desk orders wait for the session's first tick"}
    broker = action_ledger.wrap(broker, state, "desk")
    engine: Engine = state["engine"]
    orders: dict = state["orders"]
    _sync_fills(engine, broker, orders, state)
    acct = broker.account()
    try:
        latest = broker.latest_prices(engine.symbols)
    except Exception as e:  # noqa: BLE001  fall back to the last bar prices
        _log(state, f"desk: could not read latest prices ({type(e).__name__})")
        latest = {}
    desk = _desk(engine, broker, orders, state, files, session_day(now), now, acct.equity, latest,
                 _paused(files, state))
    store.save(state)
    return {"status": "ok", "desk": desk}


def _apply_holds(actions: list, files: FileStore, day: str, state: dict) -> list:
    """Nil's holds (trading desk): drop a held trade's strategy exits. Stops, the guardrails and the
    end-of-day flatten still close it."""
    if not any(isinstance(a, ExitAction) for a in actions):
        return actions
    try:
        from ..desk import orders as desk_orders
        held = desk_orders.holds(files, day)
        if not held:
            return actions
        actions, dropped = desk_orders.drop_held_exits(actions, held)
    except Exception as e:  # can't read the holds: exits go ahead as normal, but say so
        _log(state, f"ERROR reading desk holds: {e}")
        return actions
    for a in dropped:
        _log(state, f"desk hold: kept {a.symbol} open ({a.reason})")
    return actions


def _desk(engine: Engine, broker: Broker, orders: dict, state: dict, files: FileStore, day: str,
          now: datetime, equity: float, latest: dict, paused: dict | None) -> dict | str:
    """Carry out Nil's working desk orders through the engine and the risk gate."""
    try:
        from ..desk import orders as desk_orders
        prices = dict(latest)
        for b in sorted(state["today_bars"], key=lambda b: b.ts):
            if b.symbol not in latest:
                prices[b.symbol] = b.close
        return desk_orders.process(
            files, engine, day, now, equity, prices, state["today_bars"], paused,
            execute=lambda acts: _execute(acts, engine, broker, orders, state, now),
            log=lambda msg: _log(state, msg))
    except Exception as e:  # a storage hiccup must not stop the rest of the tick
        _log(state, f"ERROR handling desk orders: {type(e).__name__}: {e}")
        return f"error: {type(e).__name__}"


def _paused(files: FileStore, state: dict) -> dict | None:
    try:
        from ..review.discipline import pause_state
        return pause_state(files)
    except Exception as e:  # can't read the switch: keep trading as normal, but say so
        _log(state, f"ERROR reading the pause switch: {e}")
        return None


def _tradingview(engine: Engine, broker: Broker, orders: dict, state: dict, files: FileStore,
                 day: str, now: datetime, equity: float, minute_bars, paused: dict | None = None) -> int:
    """Hand queued TradingView alerts to the engine and the risk gate, oldest first."""
    try:
        pending = tradingview.queued(files, day)
    except Exception as e:  # a storage hiccup must not stop the rest of the tick
        _log(state, f"ERROR reading TradingView alerts: {e}")
        return 0
    last_close = {}
    for b in sorted(state["today_bars"], key=lambda b: b.ts):
        last_close[b.symbol] = b.close
    for rec in pending:
        received = datetime.fromisoformat(rec["received"])
        if now - received > tradingview.MAX_AGE:
            tradingview.mark(files, rec, "expired", "too old by the time the runner saw it", now)
            continue
        sym = rec["symbol"]
        if paused and rec["action"] != "exit":
            tradingview.mark(files, rec, "refused", f"manual pause by {paused.get('who', '?')}", now)
            continue
        price = last_close.get(sym) or engine.last_price.get(sym)
        side = None if rec["action"] == "exit" else Side(rec["action"])
        action, why = engine.external_signal(sym, side, rec.get("stop"), tradingview.STRATEGY,
                                             rec.get("note") or "TradingView alert", now, price, equity)
        if action is None:
            tradingview.mark(files, rec, "refused", why, now)
            _log(state, f"TradingView {rec['action']} {sym} refused: {why}")
            continue
        result = _execute([action], engine, broker, orders, state, now)[0]
        if result[0]:
            tradingview.mark(files, rec, "sent", f"{type(action).__name__} sent to the broker", now)
        else:
            tradingview.mark(files, rec, "refused", f"risk gate: {result[1]}", now)
    return len(pending)


def _start_session(old: dict, broker: Broker, files: FileStore, day: str, equity: float, now: datetime) -> dict:
    guard_state = old.get("guard") or GuardState(high_water_mark=equity)
    guard = RiskGuard(guard_state)
    params, note = signing.read_verified(files)
    alert = None
    if params is None:
        params = old.get("last_good_params") or params_mod.default_params()
        source = "last verified settings" if old.get("last_good_params") else "built-in defaults"
        alert = f"ALERT: {note}; trading on the {source} (v{params.get('version')}) instead"
    # Rule tables (signed, versioned): which strategies may trade under which conditions. A missing
    # file means the built-in default (every enabled strategy, full size); a bad one means the
    # default plus an alert. Rules can only restrict, never loosen the risk gate.
    from .. import rulebook as rulebook_mod
    rb, rb_note = rulebook_mod.read_verified(files, params)
    engine = Engine(params, guard, bar_minutes=BAR_MINUTES, rulebook=rb, record_decisions=True)

    session_open = datetime.fromisoformat(f"{day}T09:30:00").replace(tzinfo=ET).astimezone(timezone.utc)

    # Warm up ATR on the last few sessions so the first signals of the day have context.
    warm = broker.bars(engine.symbols, session_open - timedelta(days=WARMUP_DAYS + 2), session_open)
    for b in resample(warm, BAR_MINUTES):
        if b.symbol in engine.atr:
            engine.atr[b.symbol].update(b.high, b.low, b.close)

    # Strategies that need earlier sessions of 5-minute bars (live engines are built fresh each morning).
    # If this fails they have no history and don't trade today, which is the safe side.
    want = engine.warmup_sessions()
    _warm_alert = None
    if want:
        try:
            back = timedelta(days=int(max(want.values()) * 1.6) + 7)
            hist = broker.bars(sorted(want), session_open - back, session_open)
            hist = [b for b in resample(hist, BAR_MINUTES) if in_regular_session(b.ts)]
            engine.warm_strategies(hist)
        except Exception as e:  # noqa: BLE001
            _warm_note = (f"ALERT: could not load earlier sessions for {', '.join(sorted(want))} "
                          f"({type(e).__name__}); strategies that need them won't trade today")
            _warm_alert = _warm_note

    engine.start_day(day, equity)

    # The sizing value (Nil, Dec 28 2026: "We should let it grow"): read once, now, from the prior close, checked
    # against our own last end-of-day record. Only strategies a person signed to grow use it.
    from .. import sizing_equity
    from . import overnight as _on
    sizing_value, sizing_alert = sizing_equity.compute(equity, old.get("eod_equity"))
    engine.set_sizing_equity(sizing_value)
    growing = (any(engine.grows(s, st.name) for s, lst in engine.strategies.items() for st in lst)
               or any(_on.grows(params, s) for s in _on.TESTED_SYMBOLS))

    # Range history for the sit-out filter (Nil's rule: sit out quiet markets). 5-minute bars over
    # the last few weeks give each ETF's normal regular-session range. If this fails, the filter
    # has no history and every ETF sits out today, which is the safe side.
    from .. import sit_out
    try:
        hist = broker.bars(engine.symbols, session_open - timedelta(days=RANGE_HISTORY_DAYS), session_open,
                           timeframe="5Min")
        engine.seed_ranges(sit_out.daily_ranges(hist))
        from .. import chop
        engine.seed_profiles(chop.profiles_from_bars(hist))
        from ..engine import prior_days_from_bars
        engine.seed_prior_days(prior_days_from_bars(hist, day))
    except Exception as e:  # noqa: BLE001
        _log_later = f"ALERT: could not load range history for the sit-out filter ({type(e).__name__}); sitting out today"
    else:
        _log_later = None

    # Morning market bias (pre-market job) and multi-day trend: inputs that can only make the engine
    # pickier. The trend is computed here from daily bars so the trend filter works even when the
    # pre-market job failed; events come from the calendar in the knowledge base.
    from .. import premarket, trend
    morning_note = None
    try:
        daily = broker.bars(engine.symbols, session_open - timedelta(days=45), session_open, timeframe="1Day")
        closes = trend.daily_closes([b for b in daily if b.ts.astimezone(ET).date().isoformat() < day])
        trends = {s: trend.detect(closes.get(s, [])) for s in engine.symbols}
    except Exception as e:  # noqa: BLE001
        trends = {}
        morning_note = f"could not load daily bars for the trend ({type(e).__name__}); no trend filter today"
    events = premarket.events_for(day, files)
    bias = premarket.load(files, day) or {}
    engine.set_morning(bias.get("symbols", {}), trends, premarket.high_impact_groups(events))
    engine.set_events(events)  # Dec 16 lesson: no new entries around scheduled releases
    # Replay check: keep a copy of the engine as it stands after the morning setup, and journal
    # every call into it from here on. After the close the copy is fed the same calls (replay.py).
    import pickle
    engine.journal = []
    engine_start = pickle.dumps(engine)
    state = {
        "day": day, "engine": engine, "guard": guard_state, "orders": {},
        "last_bar_end": session_open, "today_bars": [], "params_version": params.get("version"),
        "finalized": False, "log": old.get("log", []),
        "gate": RiskGate(params), "last_good_params": params if alert is None else old.get("last_good_params"),
        "alerts": [alert] if alert else [],
        "engine_start": engine_start, "rulebook_note": rb_note,
        "sizing_equity": sizing_value, "eod_equity": old.get("eod_equity"),
    }
    if growing:
        _log(state, f"sizes grow with the account: sizing value ${sizing_value:,.2f}")
        if sizing_alert:
            state["alerts"].append(sizing_alert)
            _log(state, sizing_alert)
    _log(state, f"session {day} started, equity {equity:,.2f}, params v{params.get('version')} ({note})")
    _log(state, rb_note)
    if rb_note.startswith("ALERT"):
        state["alerts"].append(rb_note)
    if alert:
        _log(state, alert)
    if _log_later:
        state["alerts"].append(_log_later)
        _log(state, _log_later)
    if _warm_alert:
        state["alerts"].append(_warm_alert)
        _log(state, _warm_alert)
    if morning_note:
        _log(state, morning_note)
    if engine.trend_dir:
        _log(state, "trend filter: " + ", ".join(f"{s} only {'long' if d == 'up' else 'short'}"
                                                   for s, d in sorted(engine.trend_dir.items())))
    if events:
        _log(state, "events today: " + "; ".join(f"{e['time']} {e['name']}" for e in events))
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
            st = _live_stop(broker, o)
            if st is not None and st.status == "filled":
                t = engine.open_trades[sym]
                reason = "trailing stop (gain locked)" if t.locked_in else "stop loss"
                engine.on_exit_fill(sym, st.filled_avg_price, st.filled_at, reason)
                orders.pop(sym, None)
                _log(state, f"stop filled {sym} @ {st.filled_avg_price}")


def _execute(actions, engine: Engine, broker: Broker, orders: dict, state: dict,
             now: datetime | None = None) -> list[tuple[bool, str]]:
    """Send actions that pass the risk gate. Returns (sent, reason) per action."""
    gate: RiskGate = state["gate"]
    now = now or datetime.now(timezone.utc)
    results: list[tuple[bool, str]] = []
    blocked = set(unresolved_leftovers(state)) | set(state.get("overnight_unsold") or [])
    for a in actions:
        if isinstance(a, EnterAction) and a.symbol in blocked:
            # Dec 15: new XLE/XLF trades overlapped Monday's unclosed shorts, so neither was tracked
            engine.on_entry_cancelled(a.symbol)
            why = "a position left open from an earlier session is not closed yet"
            engine.rejections.append({"ts": now.isoformat(), "symbol": a.symbol, "strategy": a.strategy, "why": why})
            _log(state, f"entry {a.symbol} held back: {why}")
            results.append((False, why))
            continue
        decision = gate.check(a, ts=now, price=engine.last_price.get(a.symbol, 0.0), engine=engine)
        if not decision.allowed:
            if isinstance(a, EnterAction):
                engine.on_entry_cancelled(a.symbol)
            _log(state, f"RISK GATE refused {type(a).__name__} {a.symbol}: {decision.reason}")
            results.append((False, decision.reason))
            continue
        results.append((True, "sent"))
        try:
            if isinstance(a, EnterAction):
                # the id repeats if a tick sends an entry and then fails before saving, so Alpaca refuses the
                # second copy and the earlier order is taken over instead of doubled
                seq = state.setdefault("entry_seq", {})
                seq[a.symbol] = int(seq.get(a.symbol, 0)) + 1
                cid = f"ta-{state.get('day', '')}-{a.symbol}-{seq[a.symbol]}"
                try:
                    oid = broker.submit_entry(a.symbol, a.side, a.qty, a.stop_price, cid)
                except Exception as e:  # noqa: BLE001
                    text = str(e).lower()
                    if "client_order_id" not in text and "unique" not in text:
                        raise
                    oid = broker.order_id_by_client_id(cid)
                    if not oid:
                        raise
                    _log(state, f"entry {a.symbol} was already sent by a minute that failed to save; took it over")
                orders[a.symbol] = {"entry": oid}
                _log(state, f"enter {a.side.value} {a.qty} {a.symbol} stop {a.stop_price} ({a.reason})")
            elif isinstance(a, MoveStopAction):
                o = orders.get(a.symbol, {})
                if o.get("stop"):
                    _move_stop(broker, o, a.stop_price)
                    _log(state, f"stop {a.symbol} -> {a.stop_price}")
            elif isinstance(a, ExitAction):
                o = orders.setdefault(a.symbol, {})
                if a.symbol in engine.pending and o.get("entry"):
                    broker.cancel(o["entry"])
                    engine.on_entry_cancelled(a.symbol)
                    continue
                if o.get("exit"):
                    continue
                o["exit_failed"] = a.reason  # cleared once the close is accepted; retried each tick
                left = cancel_all_for(broker, a.symbol, o)
                if left:
                    raise RuntimeError(f"open orders still holding the shares after cancelling: {left}")
                o["exit"] = broker.close_position(a.symbol)
                o["exit_reason"] = a.reason
                o.pop("exit_failed", None)
                _log(state, f"exit {a.symbol}: {a.reason}")
        except Exception as e:  # keep going; the broker-side stop still protects the position
            _log(state, f"ERROR {type(a).__name__} {a.symbol}: {e}")
            results[-1] = (False, f"broker error: {e}")
    return results


# -- order handling (Dec 15 fix) -------------------------------------------------------------------
# Alpaca gives a replaced order a NEW id; the old one is dead (amending or cancelling it fails with
# "order already replaced"). On Dec 14 the runner kept the old stop id, so every later stop move
# failed, the flat-by-close cancelled the dead id, the live stop still held the shares, and Alpaca
# refused the close. The runner now keeps the new id after each move, follows the replaced chain
# when it meets an old id, and before any close cancels every open order for the symbol and checks
# they are gone.

CANCEL_WAIT_SECONDS = 5.0  # Dec 15: 3 s was not enough; a stuck one is retried next minute anyway (tick limit 55 s)


def _follow(broker: Broker, order_id: str):
    """The order at the end of a chain of replacements (or the order itself)."""
    st = broker.order(order_id)
    for _ in range(20):
        nxt = getattr(st, "replaced_by", None)
        if st.status != "replaced" or not nxt:
            break
        st = broker.order(nxt)
    return st


def _live_stop(broker: Broker, o: dict):
    if not o.get("stop"):
        return None
    st = _follow(broker, o["stop"])
    o["stop"] = st.id
    return st


OPEN_ORDER_STATUSES = ("new", "accepted", "held", "pending_new", "pending_replace", "partially_filled",
                       "accepted_for_bidding", "calculated")


def _move_stop(broker: Broker, o: dict, price: float) -> None:
    try:
        new = broker.replace_stop(o["stop"], price)
    except RuntimeError as e:
        if "422" not in str(e) and "replaced" not in str(e):
            raise
        st = _live_stop(broker, o)  # moved under an id we did not hold, or no longer open: look it up
        if st is not None and st.status in OPEN_ORDER_STATUSES:
            new = broker.replace_stop(st.id, price)
        elif st is not None and st.status == "filled":
            return  # the stop already closed the trade; the fill sync records it next tick
        else:  # Dec 15 (XLF): the stop is gone but the trade is open. Close it rather than run unprotected.
            o["exit_failed"] = "stop order no longer open"
            raise RuntimeError(f"stop for this trade is {getattr(st, 'status', 'missing')}; closing the trade") from e
    if new:
        o["stop"] = new


def cancel_all_for(broker: Broker, symbol: str, o: dict | None = None) -> list[str]:
    """Cancel every open order for one symbol and wait until Alpaca shows none. Returns the ids
    still open after the wait (empty means the shares are free to close)."""
    lister = getattr(broker, "open_order_ids", None)
    if lister is None:  # a broker without order listing (old test fakes): cancel the known stop
        if o and o.get("stop"):
            broker.cancel(o["stop"])
        return []
    deadline = time.monotonic() + CANCEL_WAIT_SECONDS
    while True:
        ids = lister(symbol)
        if not ids:
            return []
        for oid in ids:
            try:
                broker.cancel(oid)
            except RuntimeError as e:  # already filled, cancelled or replaced: the next list shows it
                if "422" not in str(e):
                    raise
        if time.monotonic() > deadline:
            return lister(symbol)
        time.sleep(0.25)


def retry_exits(engine: Engine, orders: dict) -> list:
    """Exits the broker refused on an earlier tick, to send again."""
    return [ExitAction(sym, o["exit_failed"]) for sym, o in orders.items()
            if o.get("exit_failed") and not o.get("exit") and sym in engine.open_trades]


def _trade_note(t) -> dict:
    return {"side": getattr(getattr(t, "side", None), "value", None), "qty": getattr(t, "qty", None),
            "entry_price": getattr(t, "entry_price", None), "strategy": getattr(t, "strategy", None),
            "entry_ts": t.entry_ts.isoformat() if getattr(t, "entry_ts", None) else None}


def unresolved_leftovers(state: dict) -> list[str]:
    """Symbols with a position left from an earlier session that is not flat yet."""
    return sorted(sym for sym, lo in (state.get("leftovers") or {}).items() if not lo.get("closed"))


def close_leftovers(broker: Broker, state: dict, files: FileStore, day: str, known: set[str],
                    previous: dict | None = None) -> list[str]:
    """Close any position the engine does not know about (every trade is flat by the close, the
    trading desk's too, so a position at the start of a session was left open by mistake). Open
    orders for it are cancelled first, so a close queued after hours is not doubled. Each one is
    written to data/carryover/<day>.json and raised as an alert for the evening report.

    Runs every minute until each leftover is flat at Alpaca (Dec 15: one failed try left three
    shorts open all day). New entries in that symbol wait until then (see ``_execute``).
    Returns the symbols found on this call."""
    left = state.setdefault("leftovers", {})
    found = []
    for sym, qty in sorted(broker.positions().items()):
        if not qty or sym in known or sym in left:
            continue
        basis = None
        try:  # the broker's own average entry price, in case the engine has no record of the trade
            basis = next((float(p["avg_entry_price"]) for p in broker.positions_detail()
                          if p.get("symbol") == sym and p.get("avg_entry_price")), None)
        except Exception:  # noqa: BLE001
            pass
        left[sym] = {"qty": qty, "tries": 0, "closed": False}
        _record_carryover(files, day, {"symbol": sym, "qty": qty, "found_at": datetime.now(timezone.utc).isoformat(),
                                       "previous": (previous or {}).get(sym), "broker_avg_entry_price": basis})
        msg = f"ALERT: {sym} {qty:+d} shares were left open from an earlier session; closing them"
        state.setdefault("alerts", []).append(msg)
        _log(state, msg)
        found.append(sym)

    for sym in unresolved_leftovers(state):
        lo = left[sym]
        if broker.positions().get(sym, 0) == 0:
            _leftover_closed(state, files, day, sym, lo)
            continue
        if lo.get("close_order"):
            try:
                st = broker.order(lo["close_order"])
            except Exception:  # noqa: BLE001
                st = None
            if st is not None and st.status in OPEN_ORDER_STATUSES:
                continue  # the close is working; check again next minute
        lo["tries"] += 1
        still = cancel_all_for(broker, sym)
        if broker.positions().get(sym, 0) == 0:
            _leftover_closed(state, files, day, sym, lo)
            continue
        if still:
            lo["error"] = f"open orders still hold the shares: {still}"
        else:
            try:
                lo["close_order"] = broker.close_position(sym)
                lo.pop("error", None)
                _update_carryover(files, day, sym, close_order=lo["close_order"], tries=lo["tries"])
                _log(state, f"leftover {sym}: close sent (try {lo['tries']})")
                continue
            except Exception as e:  # noqa: BLE001
                lo["error"] = f"{type(e).__name__}: {e}"
        if lo["tries"] == 1 or lo["tries"] % 10 == 0:  # don't fill the log with the same line each minute
            _log(state, f"leftover {sym}: could not close yet (try {lo['tries']}): {lo['error']}; trying again")
        _update_carryover(files, day, sym, error=lo["error"], tries=lo["tries"])
    return found


def _leftover_closed(state: dict, files: FileStore, day: str, sym: str, lo: dict) -> None:
    lo["closed"] = True
    lo.pop("error", None)
    at = datetime.now(timezone.utc).isoformat()
    _update_carryover(files, day, sym, closed_at=at, tries=lo["tries"], error=None,
                      closed=None if lo.get("close_order") else "flat without our close (a queued or cancelled order)")
    msg = f"{sym}: the position left open from an earlier session is now flat"
    state.setdefault("alerts", []).append(msg)
    _log(state, msg)


def _update_carryover(files: FileStore, day: str, sym: str, **fields) -> None:
    path = f"data/carryover/{day}.json"
    try:
        recs = json.loads(files.read(path) or "[]")
    except Exception:  # noqa: BLE001
        return
    for r in reversed(recs):
        if r.get("symbol") == sym:
            for k, v in fields.items():
                if v is None:
                    r.pop(k, None)
                else:
                    r[k] = v
            break
    files.write(path, json.dumps(recs, indent=1, default=str), f"Positions left open, {day}")


def _settle_carryover(broker: Broker, files: FileStore, day: str, state: dict) -> None:
    """After the close: add the fill price and the P&L of each leftover position closed today."""
    path = f"data/carryover/{day}.json"
    try:
        recs = json.loads(files.read(path) or "[]")
    except Exception:  # noqa: BLE001
        return
    if not recs:
        return
    for r in recs:
        if r.get("close_order") and r.get("fill_price") is None:
            try:
                st = broker.order(r["close_order"])
                if st.status == "filled":
                    r["fill_price"] = st.filled_avg_price
                    entry = (r.get("previous") or {}).get("entry_price") or r.get("broker_avg_entry_price")
                    if entry and st.filled_avg_price:
                        sign = 1 if r["qty"] > 0 else -1
                        r["pnl_before_costs"] = round((st.filled_avg_price - entry) * abs(r["qty"]) * sign, 2)
            except Exception as e:  # noqa: BLE001
                r["fill_error"] = f"{type(e).__name__}: {e}"
        line = (f"{r['symbol']} {r['qty']:+d} left open from an earlier session: "
                + (f"closed at {r['fill_price']}" if r.get("fill_price") else r.get("closed") or r.get("error") or "close sent")
                + (f", P&L before costs ${r['pnl_before_costs']:,.2f}" if r.get("pnl_before_costs") is not None else ""))
        _log(state, line)
    files.write(path, json.dumps(recs, indent=1, default=str), f"Positions left open, settled {day}")


def _record_carryover(files: FileStore, day: str, rec: dict) -> None:
    path = f"data/carryover/{day}.json"
    try:
        old = json.loads(files.read(path) or "[]")
    except Exception:  # noqa: BLE001
        old = []
    old.append(rec)
    files.write(path, json.dumps(old, indent=1, default=str), f"Positions left open, found {day}")


def _tradingview_day(files: FileStore, day: str) -> list[str]:
    try:
        for rec in tradingview.queued(files, day):  # never picked up (market closed, runner down)
            tradingview.mark(files, rec, "expired", "not picked up before the close")
        return tradingview.summary(files, day)
    except Exception as e:
        return [f"could not read TradingView alerts: {e}"]


def _desk_day(files: FileStore, day: str) -> list[str]:
    try:
        from ..desk import orders as desk_orders
        return desk_orders.expire_day(files, day)
    except Exception as e:  # noqa: BLE001
        return [f"could not read desk orders: {e}"]


def end_of_day(broker: Broker, store: StateStore, files: FileStore, prepare_review: bool = True) -> dict:
    """After the close: make sure we are flat, then write the day to the knowledge base."""
    state = store.load()
    if not state or state.get("finalized"):
        return {"status": "nothing to do"}
    broker = action_ledger.wrap(broker, state, "end of day")
    engine: Engine = state["engine"]
    orders = state["orders"]
    _sync_fills(engine, broker, orders, state)
    if engine.open_trades:  # should never happen; flatten now and record it loudly
        _log(state, f"WARNING positions open after close: {list(engine.open_trades)}")
        _execute(engine.flatten_all("end of day safety flatten"), engine, broker, orders, state)

    day = state["day"]
    _settle_carryover(broker, files, day, state)
    for sym in unresolved_leftovers(state):
        lo = state["leftovers"][sym]
        msg = f"ALERT: {sym} {lo['qty']:+d} left from an earlier session was NOT closed today: {lo.get('error', '?')}"
        state.setdefault("alerts", []).append(msg)
        _log(state, msg)
    expected: dict = {}
    try:  # the overnight hold: record tonight's buys, check fills (these shares are meant to be held)
        day_bars0 = [b for b in state["today_bars"]]
        expected = overnight.settle_evening(broker, state, files, day, day_bars0, _log)
        fc = overnight.fill_check(files, day_bars0, day)
        if fc.get("alert"):
            state.setdefault("alerts", []).append(fc["alert"])
            _log(state, fc["alert"])
        if expected:
            _log(state, f"overnight hold: holding {expected} until the open")
    except Exception as e:  # noqa: BLE001
        msg = f"ALERT: overnight hold end-of-day step failed ({type(e).__name__}: {e})"
        state.setdefault("alerts", []).append(msg)
        _log(state, msg)
    try:  # Dec 15: what Alpaca really holds after the close (should be nothing but the overnight hold)
        real = {s: q for s, q in broker.positions().items() if q and q != expected.get(s)}
        state["eod_positions"] = real
        if real:
            msg = f"ALERT: Alpaca still shows positions after the close: {real}; the next session closes them at the open"
            state.setdefault("alerts", []).append(msg)
            _log(state, msg)
        else:
            _log(state, "end-of-day check: Alpaca shows no open positions")
    except Exception as e:  # noqa: BLE001
        msg = f"ALERT: could not read Alpaca's positions after the close ({type(e).__name__}: {e})"
        state.setdefault("alerts", []).append(msg)
        _log(state, msg)
    acct = broker.account()
    day_bars = sorted({(b.ts, b.symbol): b for b in state["today_bars"]}.values(), key=lambda b: (b.ts, b.symbol))
    files.write(f"data/bars/1min/{day}.csv", bars_to_csv(day_bars), f"Bars for {day}")
    from .. import premarket, shadow_overnight
    try:  # overnight-hold shadow for commodities (no orders; Nil: "Test both")
        start = datetime.fromisoformat(f"{day}T09:30:00").replace(tzinfo=ET).astimezone(timezone.utc)
        hist = [b for b in broker.bars(list(shadow_overnight.SYMBOLS), start - timedelta(days=60), start, timeframe="1Day")
                if b.ts.astimezone(ET).date().isoformat() < day]
        shadow_overnight.update(files, day, hist, day_bars)
    except Exception as e:  # noqa: BLE001
        _log(state, f"could not run the overnight shadow ({type(e).__name__})")
    try:  # how well did this morning's bias call the open and the day?
        premarket.score_day(files, day, day_bars)
    except Exception as e:  # noqa: BLE001
        _log(state, f"could not score the morning bias ({type(e).__name__})")
    from .. import decision_loop
    try:  # decision log + replay check (decisions reproducible from the logged inputs?)
        dl = decision_loop.end_of_day(files, day, engine, state.get("engine_start"), getattr(engine, "journal", None))
        if dl["alert"]:
            state.setdefault("alerts", []).append(dl["alert"])
            _log(state, dl["alert"])
        elif dl["replay"]:
            _log(state, f"replay check identical ({dl['replay']['events']} engine calls)")
    except Exception as e:  # noqa: BLE001
        msg = f"ALERT: decision log or replay check failed ({type(e).__name__}: {e}); rule changes held tonight"
        state.setdefault("alerts", []).append(msg)
        _log(state, msg)
        files.write(f"data/replay-checks/{day}.json", json.dumps({"day": day, "identical": False,
                    "events": 0, "mismatches": [{"call": "end_of_day", "live": "", "replay": msg}]}), "Replay check")
    gate_refusals = [{"ts": r["ts"], "symbol": r["symbol"], "strategy": r.get("strategy", ""),
                      "why": "risk gate: " + r["refused"]} for r in state["gate"].log]
    journal.write_day(files, day=day, trades=engine.closed, rejections=engine.rejections + gate_refusals,
                      guard=engine.guard.state, start_equity=engine.guard.state.day_start_equity,
                      end_equity=acct.equity, params_version=state.get("params_version"),
                      log=state.get("log", [])[-50:], alerts=state.get("alerts", []),
                      tradingview=_tradingview_day(files, day), movement=engine.movement_summary(),
                      desk=_desk_day(files, day))
    files.write(f"data/actions/{day}.json", json.dumps(state.get("actions", []), indent=1, default=str),
                f"Orders sent {day}")
    from ..review import reconcile
    try:  # the reconciler: plain code, facts only, compares the system's records with Alpaca's
        rec = reconcile.run(files, day, getattr(broker, "_broker", broker), engine.closed, state.get("log", []))
        _log(state, f"reconciliation {rec['status']}: {rec['counts']}")
    except Exception as e:  # noqa: BLE001  the day is still recorded; the report says it failed
        reconcile.write_failed(files, day, f"{type(e).__name__}: {e}")
        _log(state, f"ERROR reconciliation failed: {type(e).__name__}: {e}")
    # our own record: tomorrow's sizing value is checked against it. It may rise at most SIZING_EQUITY_MAX_JUMP a day
    # above today's sizing value, so a bad closing value can't be recorded and then trusted the next morning.
    from .. import sizing_equity
    rec, rec_alert = sizing_equity.record(acct.equity, state.get("sizing_equity"), state.get("eod_equity"))
    state["eod_equity"] = rec
    if rec_alert:
        state.setdefault("alerts", []).append(rec_alert)
        _log(state, rec_alert)
    state["finalized"] = True
    store.save(state)
    out = {"status": "finalized", "day": day, "trades": len(engine.closed)}
    if prepare_review:
        from ..review.orchestrator import prepare
        try:
            prepare(files, day)
            out["review_packet"] = f"review/inbox/{day}/packet.md"
        except Exception as e:  # the day is recorded either way; the review just has no packet
            out["review_packet_error"] = f"{type(e).__name__}: {e}"
    return out
