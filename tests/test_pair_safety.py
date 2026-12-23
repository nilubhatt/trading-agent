"""QQQ pair safety fixes from the Dec 23 reviews: (1) a failed trading minute leaves an alert behind, (2) an entry is
never doubled when a minute sends it and then fails before saving, (3) the 3:55 close runs on the clock
(tests/test_early_close.py covers 3)."""

import pytest
from test_order_handling import AlpacaLike, T0

from trading_agent import params as params_mod
from trading_agent.engine import Engine
from trading_agent.guardrails import GuardState, RiskGuard
from trading_agent.live import runner
from trading_agent.models import EnterAction, Side
from trading_agent.risk_gate import RiskGate


class OnceOnlyBroker(AlpacaLike):
    """Like Alpaca: a client order id can be used once; the order can be found by it."""

    def __init__(self):
        super().__init__()
        self.by_cid: dict[str, str] = {}
        self.sent = 0

    def submit_entry(self, symbol, side, qty, stop_price, client_id):
        if client_id in self.by_cid:
            raise RuntimeError("422 {'message': 'client_order_id must be unique'}")
        self.sent += 1
        oid = super().submit_entry(symbol, side, qty, stop_price, client_id)
        self.by_cid[client_id] = oid
        return oid

    def order_id_by_client_id(self, client_id):
        return self.by_cid.get(client_id)


def _engine():
    params = params_mod.default_params()
    engine = Engine(params, RiskGuard(GuardState(high_water_mark=100_000.0)), bar_minutes=5)
    engine.start_day("2026-12-14", 100_000.0)
    engine.last_price["GLD"] = 337.13
    return engine, params


def test_an_entry_is_not_doubled_after_a_minute_that_failed_to_save():
    import copy
    engine, params = _engine()
    broker = OnceOnlyBroker()
    saved = {"gate": RiskGate(params), "log": [], "alerts": [], "day": "2026-12-14"}
    enter = EnterAction("GLD", Side.SHORT, 10, 338.13, "orb_placeholder", "test entry")
    # the minute sends the entry, then fails before saving: the next minute starts from the old state again
    first = copy.deepcopy(saved)
    engine.pending["GLD"] = enter
    runner._execute([enter], engine, broker, {}, first, T0)
    again = copy.deepcopy(saved)
    orders: dict = {}
    runner._execute([enter], engine, broker, orders, again, T0)
    assert broker.sent == 1, "Alpaca must see the entry once"
    assert orders["GLD"]["entry"] == broker.by_cid["ta-2026-12-14-GLD-1"]
    assert any("took it over" in m for m in again["log"])


def test_a_later_entry_gets_a_new_id():
    engine, params = _engine()
    broker = OnceOnlyBroker()
    state = {"gate": RiskGate(params), "log": [], "alerts": [], "day": "2026-12-14"}
    for _ in range(2):
        runner._execute([EnterAction("GLD", Side.SHORT, 10, 338.13, "orb_placeholder", "e")], engine, broker, {}, state, T0)
    assert broker.sent == 2 and set(broker.by_cid) == {"ta-2026-12-14-GLD-1", "ta-2026-12-14-GLD-2"}


class MemStore:
    def __init__(self, state):
        self.state = state

    def load(self):
        import copy
        return copy.deepcopy(self.state)

    def save(self, state):
        self.state = state


class FailingBroker(AlpacaLike):
    def account(self):
        raise ConnectionError("Alpaca timed out")


def test_a_failed_minute_leaves_an_alert_and_raises():
    store = MemStore({"day": "2026-12-14", "alerts": [], "log": []})
    with pytest.raises(ConnectionError):
        runner.tick(FailingBroker(), store, files=None)
    assert store.state["tick_errors"] == 1
    assert any("a trading minute failed (ConnectionError" in a for a in store.state["alerts"])
    with pytest.raises(ConnectionError):
        runner.tick(FailingBroker(), store, files=None)
    assert store.state["tick_errors"] == 2 and len(store.state["alerts"]) == 1   # one alert, counted
