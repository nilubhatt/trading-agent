"""Trading desk orders: checked by the desk, carried out only by the runner through the engine and
the risk gate, logged as manual overrides, and never able to get round a hard limit."""

import json
from datetime import date, datetime, timedelta, timezone

import pytest

from trading_agent import params, signing
from trading_agent.backtest.synthetic import generate
from trading_agent.desk import orders as desk
from trading_agent.live.runner import desk_tick, end_of_day, tick
from trading_agent.live.state import LocalStateStore
from trading_agent.models import ExitAction, MoveStopAction
from trading_agent.review import discipline
from trading_agent.storage import LocalFileStore
from trading_agent.universe import UNIVERSE

from test_review_and_runner import FakeBroker

DAY = "2026-06-04"
OPEN = datetime(2026, 6, 4, 13, 30, tzinfo=timezone.utc)  # 09:30 ET


class Broker(FakeBroker):
    def latest_prices(self, symbols):
        return {s: self._last(s) for s in symbols}


def _manual_on(groups=("equity_index",), orb=False):
    p = params.default_params()
    for g in ("equity_index", "sectors", "commodities"):
        if not orb:
            p = params.enable_by_human(p, f"groups.{g}.strategies.orb_placeholder", False, "test", "2026-06-01")
        p["groups"][g]["sit_out"]["enabled"] = False
    for g in groups:
        p = params.enable_by_human(p, f"groups.{g}.strategies.manual", True, "nil", "2026-06-01")
    return p


def _session(tmp_path, p, orders: dict, quick: bool = False, until: int = 390):
    """Run a day minute by minute. orders: {minute_after_open: [order dict, ...]}."""
    files = LocalFileStore(tmp_path)
    signing.write_signed(files, p, "test", "desk test")
    bars = generate(UNIVERSE, date(2026, 6, 1), 4, bar_minutes=1, seed=11)
    broker = Broker(bars, OPEN + timedelta(minutes=1))
    store = LocalStateStore(tmp_path / ".state/runner.pkl")
    for m in range(1, until + 1):
        broker.now = OPEN + timedelta(minutes=m)
        tick(broker, store, files)
        for o in orders.get(m, []):
            if o.get("kind") == "_pause":
                discipline.set_pause(files, o["on"], "nil", now=broker.now)
                continue
            desk.create(files, desk.parse(o), "nil", now=broker.now + timedelta(seconds=5))
            if quick:
                desk_tick(broker, store, files, now=broker.now + timedelta(seconds=8))
    res = end_of_day(broker, store, files, prepare_review=False) if until == 390 else None
    return files, broker, store, res


def _recs(files):
    return desk.day_records(files, DAY)


def test_parse_checks_every_field():
    ok = desk.parse({"kind": "enter", "symbol": "spy", "side": "buy", "stop": 1.0, "take_profit": "",
                     "max_qty": "10", "note": "x\x00y"})
    assert ok["symbol"] == "SPY" and ok["side"] == "long" and ok["trigger"] == "now" and ok["max_qty"] == 10
    assert "\x00" not in ok["note"]
    bad = [
        {"kind": "enter", "symbol": "TSLA", "side": "buy"},
        {"kind": "enter", "symbol": "SPY", "side": "sideways"},
        {"kind": "enter", "symbol": "SPY", "side": "buy", "trigger": "above"},
        {"kind": "enter", "symbol": "SPY", "side": "buy", "trigger": "above", "price": 100, "stop": 101},
        {"kind": "enter", "symbol": "SPY", "side": "sell", "trigger": "below", "price": 100, "take_profit": 101},
        {"kind": "enter", "symbol": "SPY", "side": "buy", "max_qty": 0},
        {"kind": "enter", "symbol": "SPY", "side": "buy", "max_qty": "lots"},
        {"kind": "enter", "symbol": "SPY", "side": "buy", "stop": -5},
        {"kind": "exit_when", "symbol": "SPY", "trigger": "now"},
        {"kind": "launch", "symbol": "SPY"},
        {"kind": "close", "symbol": "SPY", "qty": 5},
    ]
    for b in bad:
        with pytest.raises(ValueError):
            desk.parse(b)


def test_the_desk_cannot_turn_its_own_orders_on():
    assert not any(".strategies.manual." in x and x.endswith("enabled") for x in params.allowed_paths())
    with pytest.raises((KeyError, ValueError)):
        params.with_change(params.default_params(), "groups.equity_index.strategies.manual.enabled", True)
    assert "manual" not in params.resolve(params.default_params(), "SPY")["strategies"]


def test_orders_do_nothing_until_nil_signs_manual_on(tmp_path):
    p = _manual_on(groups=())
    files, *_ = _session(tmp_path, p, {150: [{"kind": "enter", "symbol": "SPY", "side": "buy"}]})
    rec = _recs(files)[0]
    assert rec["status"] == "refused" and "not turned on" in rec["reason"]


def test_desk_orders_trade_only_through_the_engine_and_risk_gate(tmp_path):
    orders = {
        150: [{"kind": "enter", "symbol": "SPY", "side": "buy", "note": "my long"},            # trades
              {"kind": "enter", "symbol": "XLE", "side": "buy"},                               # sectors not on
              {"kind": "enter", "symbol": "QQQ", "side": "sell", "stop": 1.0}],                # wrong side
        200: [{"kind": "close", "symbol": "SPY"}],                                             # closes it
        210: [{"kind": "enter", "symbol": "IWM", "side": "buy", "max_qty": 3}],                 # capped size
        380: [{"kind": "enter", "symbol": "QQQ", "side": "buy"}],                               # 15:50 ET: too late
    }
    files, broker, store, res = _session(tmp_path, _manual_on(), orders)
    r = {(x["symbol"], x["created"][11:16]): x for x in _recs(files)}
    spy = r[("SPY", "16:00")]
    assert spy["status"] == "sent" and spy["qty"] > 3, spy
    assert r[("XLE", "16:00")]["status"] == "refused" and "not turned on" in r[("XLE", "16:00")]["reason"]
    assert r[("QQQ", "16:00")]["status"] == "refused" and "wrong side" in r[("QQQ", "16:00")]["reason"]
    assert r[("SPY", "16:50")]["status"] == "sent"
    assert r[("IWM", "17:00")]["status"] == "sent" and r[("IWM", "17:00")]["qty"] == 3
    assert r[("QQQ", "19:50")]["status"] == "refused"
    trades = json.loads(files.read(f"data/trades/{DAY}.json"))
    assert {t["symbol"] for t in trades} == {"SPY", "IWM"}
    assert all(t["strategy"] == "manual" and t["initial_risk_usd"] <= 105 for t in trades)
    assert [t for t in trades if t["symbol"] == "IWM"][0]["qty"] == 3
    spy_t = [t for t in trades if t["symbol"] == "SPY"][0]
    assert spy_t["exit_reason"].startswith("desk:")
    kinds = [o["kind"] for o in discipline.overrides(files, DAY)]
    assert kinds.count("manual-trade") == 2 and kinds.count("manual-close") == 1
    journal = files.read(f"knowledge-base/journal/{DAY}.md")
    assert "## Trading desk orders (Nil, by hand)" in journal
    replay = json.loads(files.read(f"data/replay-checks/{DAY}.json"))
    assert replay["identical"], replay


def test_triggers_take_profit_and_the_quick_pass(tmp_path):
    bars = generate(UNIVERSE, date(2026, 6, 1), 4, bar_minutes=1, seed=11)
    at = lambda m: [b for b in bars if b.symbol == "SPY" and b.ts < OPEN + timedelta(minutes=m)][-1].close
    px = at(150)
    orders = {
        150: [{"kind": "enter", "symbol": "SPY", "side": "buy", "trigger": "above", "price": round(px + 500, 2)},
              {"kind": "enter", "symbol": "QQQ", "side": "buy", "take_profit": None},
              {"kind": "enter", "symbol": "IWM", "side": "buy", "trigger": "below", "price": round(px * 10, 2)}],
    }
    files, broker, store, _ = _session(tmp_path, _manual_on(), orders, quick=True, until=152)
    st = {x["symbol"]: x for x in _recs(files) if x["kind"] == "enter"}
    assert st["SPY"]["status"] == "working"                           # level never traded
    assert st["QQQ"]["status"] == "sent"                              # quick pass sent it at once
    assert st["IWM"]["status"] in ("sent", "refused")                 # below a level far above: triggered
    assert st["QQQ"]["history"][-1]["at"][11:19] == "16:00:08"


def test_take_profit_closes_only_its_own_trade(tmp_path):
    p = _manual_on()
    bars = generate(UNIVERSE, date(2026, 6, 1), 4, bar_minutes=1, seed=11)
    px = [b for b in bars if b.symbol == "SPY" and b.ts < OPEN + timedelta(minutes=150)][-1].close
    orders = {150: [{"kind": "enter", "symbol": "SPY", "side": "buy", "take_profit": round(px * 1.0005, 2)}]}
    files, *_ = _session(tmp_path, p, orders)
    recs = _recs(files)
    tp = [x for x in recs if x["kind"] == "exit_when"]
    assert len(tp) == 1 and tp[0]["parent"] == recs[0]["id"]
    assert tp[0]["status"] in ("sent", "done", "expired")
    trades = json.loads(files.read(f"data/trades/{DAY}.json"))
    if tp[0]["status"] == "sent":
        assert trades[0]["exit_reason"].startswith("desk:")


def test_pause_refuses_new_desk_entries_but_not_closes(tmp_path):
    orders = {
        140: [{"kind": "enter", "symbol": "SPY", "side": "buy"}],
        145: [{"kind": "_pause", "on": True}],
        150: [{"kind": "enter", "symbol": "QQQ", "side": "buy"}, {"kind": "close", "symbol": "SPY"}],
    }
    files, *_ = _session(tmp_path, _manual_on(), orders)
    st = {(x["symbol"], x["kind"]): x for x in _recs(files)}
    assert st[("QQQ", "enter")]["status"] == "refused" and "pause" in st[("QQQ", "enter")]["reason"]
    assert st[("SPY", "close")]["status"] == "sent"


def test_hold_drops_only_strategy_exits():
    acts = [ExitAction("SPY", "setup no longer valid"), ExitAction("SPY", "flat by the close"),
            ExitAction("QQQ", "profit target"), ExitAction("SPY", "profit target"),
            MoveStopAction("SPY", 10.0, "trail"),
            ExitAction("SPY", "Day loss -1,000.00 reached the 1% limit (1,000.00). No more trades today.")]
    keep, dropped = desk.drop_held_exits(acts, {"SPY"})
    assert [a.reason for a in dropped] == ["setup no longer valid", "profit target"]
    assert len(keep) == 4 and any(a.symbol == "QQQ" for a in keep)


def test_hold_switch_and_cancel_and_day_end(tmp_path):
    files = LocalFileStore(tmp_path)
    now = OPEN + timedelta(minutes=30)
    desk.create(files, desk.parse({"kind": "hold", "symbol": "SPY"}), "nil", now)
    assert desk.holds(files, DAY) == {"SPY"}
    desk.create(files, desk.parse({"kind": "hold", "symbol": "SPY", "on": False}), "nil", now)
    assert desk.holds(files, DAY) == set()
    w = desk.create(files, desk.parse({"kind": "enter", "symbol": "QQQ", "side": "buy", "trigger": "above",
                                       "price": 999}), "nil", now)
    desk.cancel(files, DAY, w["id"], now)
    with pytest.raises(ValueError):
        desk.cancel(files, DAY, w["id"], now)
    with pytest.raises(KeyError):
        desk.cancel(files, DAY, "../../x", now)
    w2 = desk.create(files, desk.parse({"kind": "exit_when", "symbol": "IWM", "trigger": "below", "price": 1}),
                     "nil", now)
    lines = desk.expire_day(files, DAY)
    assert desk.get(files, DAY, w2["id"])["status"] == "expired"
    assert len(lines) == 4


def test_now_orders_go_stale():
    class E:
        open_trades, pending, last_price = {}, {}, {}
    rec = {"kind": "enter", "symbol": "SPY", "trigger": "now", "created": OPEN.isoformat()}
    assert desk.touched(rec, [], None)


def test_desk_package_never_talks_to_the_broker_to_trade():
    import pathlib
    import trading_agent.desk as pkg
    for f in pathlib.Path(pkg.__file__).parent.rglob("*.py"):
        text = f.read_text()
        for word in ("submit_entry", "close_position", "replace_stop", ".cancel(", "/v2/orders\", {",
                     "sign_params", "write_signed", "reset_halt", "PARAMS_SIGNING_KEY"):
            assert word not in text.replace("desk.cancel(", "").replace("desk_orders.cancel(", "").replace("orders.cancel(", ""), (f.name, word)
