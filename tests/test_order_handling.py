"""Order handling against a broker that behaves like Alpaca (Monday Dec 14 2026 bug).

On Monday every stop move after the first failed with "order already replaced", because Alpaca
gives a replaced order a new id and the runner kept the old one. At 3:55 PM ET the runner
cancelled the old (dead) stop id, the live stop still held the shares, Alpaca refused the
flat-by-close, and three shorts (GLD, XLE, XLF) were still open at the close.

These tests replay that sequence on a fake that keeps Alpaca's rules:
* a replaced order gets a new id; amending or cancelling the old id fails (422);
* shares held by an open stop cannot be closed (403 insufficient qty available);
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from trading_agent import params as params_mod
from trading_agent.engine import Engine
from trading_agent.guardrails import GuardState, RiskGuard
from trading_agent.live import runner
from trading_agent.live.broker import Account, Clock, OrderStatus
from trading_agent.models import EnterAction, ExitAction, MoveStopAction, Side
from trading_agent.risk_gate import RiskGate

T0 = datetime(2026, 12, 14, 15, 0, tzinfo=timezone.utc)  # 10:00 AM ET Monday
OPEN = ("new", "accepted", "held", "pending_new", "pending_replace")


class AlpacaLike:
    def __init__(self):
        self.orders: dict[str, dict] = {}
        self.pos: dict[str, int] = {}
        self.n = 0
        self.closes = 0
        self.now = T0

    def _id(self):
        self.n += 1
        return f"o{self.n}"

    # account
    def clock(self):
        return Clock(True, self.now, self.now, self.now)

    def account(self):
        return Account(100_000.0, 100_000.0, False)

    def positions(self):
        return {k: v for k, v in self.pos.items() if v}

    # orders
    def submit_entry(self, symbol, side, qty, stop_price, client_id):
        oid, sid = self._id(), self._id()
        self.pos[symbol] = qty * side.sign
        self.orders[oid] = dict(symbol=symbol, status="filled", qty=qty, px=100.0, leg=sid, replaced_by=None)
        self.orders[sid] = dict(symbol=symbol, status="held", qty=qty, px=None, stop=stop_price, leg=None,
                                replaced_by=None)
        return oid

    def order(self, oid):
        o = self.orders[oid]
        return OrderStatus(oid, o["status"], o["qty"] if o["status"] == "filled" else 0, o["px"],
                           self.now if o["status"] == "filled" else None, stop_leg_id=o["leg"],
                           replaced_by=o["replaced_by"])

    def replace_stop(self, sid, price):
        o = self.orders[sid]
        if o["status"] == "replaced":
            raise RuntimeError(f"Alpaca PATCH /v2/orders/{sid} -> 422: b'order already replaced'")
        if o["status"] not in OPEN:
            raise RuntimeError(f"Alpaca PATCH /v2/orders/{sid} -> 422: b'order is {o['status']}'")
        new = self._id()
        self.orders[new] = dict(o, stop=price, replaced_by=None)
        o["status"], o["replaced_by"] = "replaced", new
        return new

    def cancel(self, oid):
        o = self.orders[oid]
        if o["status"] not in OPEN:
            raise RuntimeError(f"Alpaca DELETE /v2/orders/{oid} -> 422: b'order is {o['status']}'")
        o["status"] = "canceled"

    def open_order_ids(self, symbol):
        return [k for k, o in self.orders.items() if o["symbol"] == symbol and o["status"] in OPEN]

    def close_position(self, symbol):
        held = sum(o["qty"] for o in self.orders.values() if o["symbol"] == symbol and o["status"] in OPEN
                   and o.get("stop") is not None)
        q = abs(self.pos.get(symbol, 0))
        if q == 0:
            raise RuntimeError(f"Alpaca DELETE /v2/positions/{symbol} -> 404: b'position not found'")
        if held:
            raise RuntimeError(f"Alpaca DELETE /v2/positions/{symbol} -> 403: b'insufficient qty available "
                               f"for order (requested: {q}, available: 0)'")
        oid = self._id()
        self.pos[symbol] = 0
        self.closes += 1
        self.orders[oid] = dict(symbol=symbol, status="filled", qty=q, px=101.0, leg=None, replaced_by=None)
        return oid

    def fire_stop(self, symbol):
        for k, o in self.orders.items():
            if o["symbol"] == symbol and o["status"] in OPEN and o.get("stop") is not None:
                o["status"], o["px"] = "filled", o["stop"]
                self.pos[symbol] = 0
                return k
        raise AssertionError("no live stop")


def _setup(symbol="GLD", side=Side.SHORT, qty=105, stop=338.13, px=337.13):
    params = params_mod.default_params()
    engine = Engine(params, RiskGuard(GuardState(high_water_mark=100_000.0)), bar_minutes=5)
    engine.start_day("2026-12-14", 100_000.0)
    engine.last_price[symbol] = px
    broker = AlpacaLike()
    state = {"gate": RiskGate(params), "log": [], "alerts": []}
    orders: dict = {}
    enter = EnterAction(symbol, side, qty, stop, "orb_placeholder", "test entry")
    engine.pending[symbol] = enter
    orders[symbol] = {"entry": broker.submit_entry(symbol, side, qty, stop, "cid")}
    runner._sync_fills(engine, broker, orders, state)
    assert symbol in engine.open_trades and orders[symbol]["stop"]
    return engine, broker, state, orders


def _errors(state):
    return [m for m in state["log"] if "ERROR" in m]


def test_every_stop_move_keeps_the_new_order_id():
    engine, broker, state, orders = _setup()
    for i, p in enumerate((336.96, 336.70, 336.40)):
        runner._execute([MoveStopAction("GLD", p, "trail")], engine, broker, orders, state, T0 + timedelta(minutes=5 * i))
        live = broker.open_order_ids("GLD")
        assert live == [orders["GLD"]["stop"]], "the runner must hold the id of the live stop"
        assert broker.orders[live[0]]["stop"] == p
    assert not _errors(state)


def test_mondays_sequence_ends_flat_at_the_close():
    """Short GLD, move the stop three times, then the 3:55 PM flat-by-close."""
    engine, broker, state, orders = _setup()
    for p in (336.96, 336.70, 336.40):
        runner._execute([MoveStopAction("GLD", p, "trail")], engine, broker, orders, state, T0)
    runner._execute([ExitAction("GLD", "flat by the close")], engine, broker, orders, state, T0)
    assert broker.positions() == {}
    assert broker.open_order_ids("GLD") == []
    runner._sync_fills(engine, broker, orders, state)
    assert "GLD" not in engine.open_trades and engine.closed[-1].exit_reason == "flat by the close"
    assert not _errors(state)


def test_a_stale_stop_id_from_old_state_still_closes():
    """State saved before the fix holds the dead id: cancel every open order for the symbol first."""
    engine, broker, state, orders = _setup()
    first = orders["GLD"]["stop"]
    broker.replace_stop(first, 336.96)  # Alpaca now has a new id; state still has the old one
    assert orders["GLD"]["stop"] == first
    runner._execute([ExitAction("GLD", "flat by the close")], engine, broker, orders, state, T0)
    assert broker.positions() == {} and broker.open_order_ids("GLD") == []


def test_a_move_on_a_replaced_id_follows_the_chain():
    engine, broker, state, orders = _setup()
    broker.replace_stop(orders["GLD"]["stop"], 336.96)  # moved outside the runner's knowledge
    runner._execute([MoveStopAction("GLD", 336.50, "trail")], engine, broker, orders, state, T0)
    live = broker.open_order_ids("GLD")
    assert live == [orders["GLD"]["stop"]] and broker.orders[live[0]]["stop"] == 336.50
    assert not _errors(state)


def test_a_stop_that_fires_after_a_move_is_recorded():
    engine, broker, state, orders = _setup()
    runner._execute([MoveStopAction("GLD", 336.96, "trail")], engine, broker, orders, state, T0)
    broker.fire_stop("GLD")
    runner._sync_fills(engine, broker, orders, state)
    assert "GLD" not in engine.open_trades
    assert engine.closed[-1].exit_price == 336.96


def test_a_stop_that_fires_is_found_even_from_a_stale_id():
    engine, broker, state, orders = _setup()
    stale = orders["GLD"]["stop"]
    broker.replace_stop(stale, 336.96)
    broker.fire_stop("GLD")
    runner._sync_fills(engine, broker, orders, state)
    assert "GLD" not in engine.open_trades and engine.closed[-1].exit_price == 336.96


def test_a_failed_exit_is_tried_again_next_tick():
    engine, broker, state, orders = _setup()
    real_close = broker.close_position
    calls = {"n": 0}

    def flaky(sym):
        calls["n"] += 1
        if calls["n"] == 1:
            raise RuntimeError("Alpaca DELETE -> 500: b'server error'")
        return real_close(sym)

    broker.close_position = flaky
    runner._execute([ExitAction("GLD", "flat by the close")], engine, broker, orders, state, T0)
    assert broker.positions() == {"GLD": -105}
    assert runner.retry_exits(engine, orders) == [ExitAction("GLD", "flat by the close")]
    runner._execute(runner.retry_exits(engine, orders), engine, broker, orders, state, T0 + timedelta(minutes=1))
    assert broker.positions() == {}


def test_leftover_positions_at_the_open_are_closed_and_reported():
    """A position the new session's engine doesn't know about is closed at the open, once,
    with any queued order for it (such as an after-hours close) cancelled first."""
    broker = AlpacaLike()
    broker.pos = {"GLD": -105, "XLE": -354, "XLF": -523}
    queued = broker._id()  # the 4:10 PM safety close, queued for the open
    broker.orders[queued] = dict(symbol="XLE", status="accepted", qty=354, px=None, leg=None, replaced_by=None)
    state = {"log": [], "alerts": []}
    files = _MemFiles()
    found = runner.close_leftovers(broker, state, files, "2026-12-15", known=set())
    assert sorted(found) == ["GLD", "XLE", "XLF"]
    assert broker.positions() == {}
    assert broker.closes == 3
    assert broker.orders[queued]["status"] == "canceled"
    assert any("left open" in a for a in state["alerts"])
    assert "data/carryover/2026-12-15.json" in files.files
    # Running it again finds nothing and sends nothing.
    assert runner.close_leftovers(broker, state, files, "2026-12-15", known=set()) == []
    assert broker.closes == 3


def test_positions_the_engine_knows_are_not_leftovers():
    broker = AlpacaLike()
    broker.pos = {"SPY": 70}
    state = {"log": [], "alerts": []}
    assert runner.close_leftovers(broker, state, _MemFiles(), "2026-12-15", known={"SPY"}) == []
    assert broker.positions() == {"SPY": 70}


class _MemFiles:
    def __init__(self):
        self.files = {}

    def write(self, path, text, message=""):
        self.files[path] = text

    def read(self, path):
        return self.files.get(path)

    def exists(self, path):
        return path in self.files


def test_the_leftover_close_is_priced_after_the_close():
    broker = AlpacaLike()
    broker.pos = {"GLD": -105}
    state = {"log": [], "alerts": []}
    files = _MemFiles()
    runner.close_leftovers(broker, state, files, "2026-12-15", known=set(),
                           previous={"GLD": {"side": "short", "qty": 105, "entry_price": 337.13}})
    runner._settle_carryover(broker, files, "2026-12-15", state)
    import json as _j
    rec = _j.loads(files.files["data/carryover/2026-12-15.json"])[0]
    assert rec["fill_price"] == 101.0 and rec["pnl_before_costs"] == round((101.0 - 337.13) * 105 * -1, 2)


def test_the_report_email_result_is_recorded_either_way():
    from trading_agent import aws_handlers
    files = _MemFiles()
    rec = aws_handlers.send_report(files, "2026-12-14", {"subject": "s", "text": "t", "html": "h"},
                                   sender=lambda r: {"MessageId": "m1"})
    assert rec["sent"] and rec["message_id"] == "m1"

    def boom(r):
        raise RuntimeError("Email address is not verified")
    rec = aws_handlers.send_report(files, "2026-12-14", {"subject": "s"}, sender=boom)
    assert rec["sent"] is False and "not verified" in rec["error"]
    assert "reports/2026-12-14.email.json" in files.files


# ---- Dec 16 fix: Tuesday's leftover shorts stayed open all day ------------------------------------
def _stuck_cancel(broker, symbol, times):
    """An order for ``symbol`` whose cancel does not clear for ``times`` tries (pending_cancel)."""
    oid = broker._id()
    broker.orders[oid] = dict(symbol=symbol, status="accepted", qty=1, px=None, stop=1.0, leg=None, replaced_by=None)
    real_cancel = broker.cancel
    left = {"n": times}

    def cancel(o):
        if o == oid and left["n"] > 0:
            left["n"] -= 1
            return  # Alpaca accepted the cancel but the order is still open
        real_cancel(o)
    broker.cancel = cancel
    return oid


def test_a_leftover_that_cannot_close_at_first_is_retried_until_flat(monkeypatch):
    monkeypatch.setattr(runner, "CANCEL_WAIT_SECONDS", 0.0)
    monkeypatch.setattr(runner.time, "sleep", lambda s: None)
    broker = AlpacaLike()
    broker.pos = {"GLD": -105}
    _stuck_cancel(broker, "GLD", times=2)
    state, files = {"log": [], "alerts": []}, _MemFiles()
    assert runner.close_leftovers(broker, state, files, "2026-12-16", known=set()) == ["GLD"]
    assert broker.positions() == {"GLD": -105} and runner.unresolved_leftovers(state) == ["GLD"]
    runner.close_leftovers(broker, state, files, "2026-12-16", known=set())  # next minute: still stuck
    runner.close_leftovers(broker, state, files, "2026-12-16", known=set())  # cancel clears, close sent
    assert broker.positions() == {} and broker.closes == 1
    runner.close_leftovers(broker, state, files, "2026-12-16", known=set())
    assert runner.unresolved_leftovers(state) == []
    import json as _j
    recs = _j.loads(files.files["data/carryover/2026-12-16.json"])
    assert len(recs) == 1 and recs[0]["close_order"] and recs[0]["closed_at"] and "error" not in recs[0]
    assert any("now flat" in a for a in state["alerts"])


def test_no_new_entry_in_a_symbol_whose_leftover_is_still_open():
    engine, broker, state, orders = _setup(symbol="SPY", side=Side.LONG, qty=10, stop=99.0, px=100.0)
    state["leftovers"] = {"XLE": {"qty": -354, "tries": 3, "closed": False}}
    engine.pending["XLE"] = EnterAction("XLE", Side.SHORT, 100, 60.0, "orb_placeholder", "t")
    res = runner._execute([EnterAction("XLE", Side.SHORT, 100, 60.0, "orb_placeholder", "t")],
                          engine, broker, orders, state, T0)
    assert res == [(False, "a position left open from an earlier session is not closed yet")]
    assert "XLE" not in broker.pos and "XLE" not in orders and "XLE" not in engine.pending
    state["leftovers"]["XLE"]["closed"] = True
    engine.pending["XLE"] = EnterAction("XLE", Side.SHORT, 100, 60.0, "orb_placeholder", "t")
    engine.last_price["XLE"] = 59.0
    res = runner._execute([EnterAction("XLE", Side.SHORT, 100, 60.0, "orb_placeholder", "t")],
                          engine, broker, orders, state, T0)
    assert "a position left open" not in res[0][1]


def test_a_stop_that_is_no_longer_open_closes_the_trade_next_tick():
    engine, broker, state, orders = _setup()
    broker.orders[orders["GLD"]["stop"]]["status"] = "canceled"  # gone, trade still open
    runner._execute([MoveStopAction("GLD", 336.5, "trail")], engine, broker, orders, state, T0)
    assert orders["GLD"]["exit_failed"] == "stop order no longer open"
    runner._execute(runner.retry_exits(engine, orders), engine, broker, orders, state, T0 + timedelta(minutes=1))
    assert broker.positions() == {}


def test_a_stop_that_already_filled_is_left_to_the_fill_sync():
    engine, broker, state, orders = _setup()
    broker.fire_stop("GLD")
    runner._execute([MoveStopAction("GLD", 336.5, "trail")], engine, broker, orders, state, T0)
    assert not _errors(state) and "exit_failed" not in orders["GLD"]
    runner._sync_fills(engine, broker, orders, state)
    assert "GLD" not in engine.open_trades
