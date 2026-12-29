"""The overnight hold on paper (live/overnight.py): off until the guardrail exception exists and the settings switch it
on; the 15:55 buy, the sale at the open, the ledger and the review stops."""

import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from trading_agent import guardrails
from trading_agent import params as params_mod
from trading_agent.clock import ET
from trading_agent.models import Bar
from trading_agent.storage import LocalFileStore
from trading_agent.live import overnight as on
from trading_agent.live.broker import OrderStatus

DAY = "2026-12-28"


def et(h, m, day=DAY):
    return datetime.fromisoformat(f"{day}T{h:02d}:{m:02d}:00").replace(tzinfo=ET).astimezone(timezone.utc)


def _log(state, msg):
    state.setdefault("log", []).append(msg)


@pytest.fixture
def exception_on(monkeypatch):
    monkeypatch.setattr(guardrails, "OVERNIGHT_STRATEGY", "overnight_hold", raising=False)
    monkeypatch.setattr(guardrails, "OVERNIGHT_SYMBOLS", frozenset({"SPY", "QQQ", "IWM"}), raising=False)
    monkeypatch.setattr(guardrails, "OVERNIGHT_MAX_SHARE_PER_SYMBOL", 0.05, raising=False)   # $5,000 at the base
    monkeypatch.setattr(guardrails, "OVERNIGHT_MAX_SHARE_TOTAL", 0.15, raising=False)       # $15,000


def _params(*syms):
    p = params_mod.default_params()
    for s in syms:
        p = params_mod.enable_by_human(p, f"symbols.{s}.strategies.overnight_hold", True, "nil", "2026-12-24")
    return p


class Broker:
    def __init__(self, rising=True):
        self.pos: dict = {}
        self.orders: dict = {}
        self.sent: list = []
        self.cancelled: list = []
        self.rising = rising
        self.price = {"SPY": 600.0, "QQQ": 520.0, "IWM": 230.0}

    def bars(self, syms, start, end, timeframe="1Min", adjustment="raw"):
        assert timeframe == "1Day" and adjustment == "all"
        out = []
        for s in syms:
            for k in range(150):
                d = end - timedelta(days=150 - k)
                base = self.price[s]
                c = base * (0.8 + 0.2 * k / 150) if self.rising else base * (1.3 - 0.2 * k / 150)
                out.append(Bar(d, s, c, c, c, c, 1000))
        return out

    def latest_prices(self, syms):
        return {s: self.price[s] for s in syms}

    def positions(self):
        return {k: v for k, v in self.pos.items() if v}

    def submit_market(self, symbol, side, qty, client_id, time_in_force="day"):
        if any(o[3] == client_id for o in self.sent):
            raise RuntimeError("422 client_order_id must be unique")
        oid = f"o{len(self.sent) + 1}"
        self.sent.append((symbol, side, qty, client_id, time_in_force, oid))
        if time_in_force == "day":
            self.pos[symbol] = self.pos.get(symbol, 0) + (qty if side == "buy" else -qty)
            self.orders[oid] = OrderStatus(oid, "filled", qty, self.price[symbol], None)
        else:
            self.orders[oid] = OrderStatus(oid, "accepted", 0, None, None)
        return oid

    def order_id_by_client_id(self, cid):
        return next((o[5] for o in self.sent if o[3] == cid), None)

    def order(self, oid):
        return self.orders[oid]

    def cancel(self, oid):
        self.cancelled.append(oid)
        self.orders[oid].status = "canceled"


def _engine(params, early=None, halted=False):
    return SimpleNamespace(params=params, early_flatten=early, open_trades={}, pending={},
                           guard=SimpleNamespace(state=SimpleNamespace(halted=halted, day_halted=False)))


def test_off_without_the_guardrail_exception(tmp_path, monkeypatch):
    for n in ("OVERNIGHT_STRATEGY", "OVERNIGHT_SYMBOLS", "OVERNIGHT_MAX_SHARE_PER_SYMBOL", "OVERNIGHT_MAX_SHARE_TOTAL"):
        monkeypatch.delattr(guardrails, n, raising=False)   # as on main until Nil says yes to the exact lines
    assert on.caps() is None
    files, b, state = LocalFileStore(tmp_path), Broker(), {}
    on.evening(b, state, _engine(_params("SPY")), files, DAY, et(15, 56), None, _log)
    assert b.sent == []


def test_off_without_the_signature(tmp_path, exception_on):
    files, b, state = LocalFileStore(tmp_path), Broker(), {}
    on.evening(b, state, _engine(params_mod.default_params()), files, DAY, et(15, 56), None, _log)
    assert b.sent == []


def test_buys_at_1555_on_an_up_trend_once(tmp_path, exception_on):
    files, b, state = LocalFileStore(tmp_path), Broker(), {}
    eng = _engine(_params("SPY", "QQQ"))
    on.evening(b, state, eng, files, DAY, et(15, 54), None, _log)
    assert b.sent == []
    on.evening(b, state, eng, files, DAY, et(15, 55), None, _log)
    on.evening(b, state, eng, files, DAY, et(15, 56), None, _log)
    assert [(s, side, q) for s, side, q, *_ in b.sent] == [("SPY", "buy", 8), ("QQQ", "buy", 9)]
    assert "IWM" not in state["overnight"]["handled"]   # not switched on for IWM


def test_no_buy_on_a_down_trend_a_half_day_a_halt_or_a_stop(tmp_path, exception_on):
    files = LocalFileStore(tmp_path)
    b = Broker(rising=False)
    on.evening(b, {}, _engine(_params("SPY")), files, DAY, et(15, 56), None, _log)
    assert b.sent == []
    b = Broker()
    st = {}
    on.evening(b, st, _engine(_params("SPY"), early="12:55"), files, DAY, et(15, 56), None, _log)
    assert b.sent == [] and st["overnight"]["handled"]["SPY"] == {"skipped": "half day"}
    on.evening(b, {}, _engine(_params("SPY"), halted=True), files, DAY, et(15, 56), None, _log)
    assert b.sent == []
    on.stop(files, "test")
    on.evening(b, {}, _engine(_params("SPY")), files, DAY, et(15, 56), None, _log)
    assert b.sent == []


def test_waits_for_the_day_trade_then_gives_up_at_1558(tmp_path, exception_on):
    files, b, state = LocalFileStore(tmp_path), Broker(), {}
    eng = _engine(_params("QQQ"))
    eng.open_trades["QQQ"] = object()
    on.evening(b, state, eng, files, DAY, et(15, 55), None, _log)
    assert b.sent == [] and "QQQ" not in state["overnight"]["handled"]
    on.evening(b, state, eng, files, DAY, et(15, 58), None, _log)
    assert b.sent == [] and "still open" in state["overnight"]["handled"]["QQQ"]["skipped"]


def test_total_cap(tmp_path, monkeypatch, exception_on):
    monkeypatch.setattr(guardrails, "OVERNIGHT_MAX_SHARE_TOTAL", 0.07, raising=False)   # $7,000 at the base
    files, b, state = LocalFileStore(tmp_path), Broker(), {}
    on.evening(b, state, _engine(_params("SPY", "QQQ")), files, DAY, et(15, 56), None, _log)
    spent = sum(q * b.price[s] for s, _, q, *_ in b.sent)
    assert spent <= 7_000.0


def test_night_round_trip_and_ledger(tmp_path, exception_on):
    files, b, state = LocalFileStore(tmp_path), Broker(), {}
    on.evening(b, state, _engine(_params("SPY")), files, DAY, et(15, 56), None, _log)
    bar = Bar(et(15, 55), "SPY", 599.5, 600, 599, 600, 1000)
    held = on.settle_evening(b, state, files, DAY, [bar], _log)
    assert held == {"SPY": 8}
    nxt = "2026-12-29"
    assert on.place_open_sales(b, files, DAY) == []          # never on the buy day
    assert on.place_open_sales(b, files, nxt) == ["SPY"]
    assert b.sent[-1][4] == "opg" and b.sent[-1][1] == "sell"
    st2 = {}
    left = on.morning(b, st2, files, nxt, et(9, 30, nxt), _log)
    assert left == {"SPY"}                                   # the auction sale is working
    oid = b.sent[-1][5]
    b.orders[oid] = OrderStatus(oid, "filled", 8, 602.0, None)
    b.pos["SPY"] = 0
    assert on.morning(b, st2, files, nxt, et(9, 31, nxt), _log) == set()
    fills = json.loads(files.read(on.FILLS))
    assert fills[0]["net_before_fees"] == pytest.approx(16.0)
    assert fills[0]["test_buy"] == 599.5


def test_auction_sale_not_filled_is_cancelled_then_sold_at_market(tmp_path, exception_on):
    files, b = LocalFileStore(tmp_path), Broker()
    on.write_holdings(files, {"IWM": {"buy_day": DAY, "qty": 21, "buy_fill": 230.0, "sold": False}})
    b.pos["IWM"] = 21
    nxt = "2026-12-29"
    on.place_open_sales(b, files, nxt)
    st = {}
    on.morning(b, st, files, nxt, et(9, 33, nxt), _log)
    assert b.cancelled and len(b.sent) == 1                 # no second sale while the first may still fill
    on.morning(b, st, files, nxt, et(9, 34, nxt), _log)
    assert b.sent[-1][1:5] == ("sell", 21, "ta-on-mkt-2026-12-29-IWM-1", "day")
    assert on.morning(b, st, files, nxt, et(9, 35, nxt), _log) == set()


def test_big_night_loss_stops_buys(tmp_path, exception_on):
    files, b = LocalFileStore(tmp_path), Broker()
    on.write_holdings(files, {"SPY": {"buy_day": DAY, "qty": 50, "buy_fill": 600.0, "sold": False,
                                      "sell_order": "s1"}})
    b.orders["s1"] = OrderStatus("s1", "filled", 50, 588.0, None)      # -2% of $30,000 held: no stop
    st = {}
    on.morning(b, st, files, "2026-12-29", et(9, 31, "2026-12-29"), _log)
    assert not files.read(on.STOP_FILE)
    on.write_holdings(files, {"QQQ": {"buy_day": "2026-12-29", "qty": 50, "buy_fill": 600.0, "sold": False,
                                      "sell_order": "s2"}})
    b.orders["s2"] = OrderStatus("s2", "filled", 50, 576.0, None)      # -4%: stop
    on.morning(b, st, files, "2026-12-30", et(9, 31, "2026-12-30"), _log)
    assert files.read(on.STOP_FILE) and any("lost $1,200" in a for a in st["alerts"])


def test_fill_check_alert(tmp_path):
    files = LocalFileStore(tmp_path)
    recs = [{"symbol": "SPY", "sell_day": "2026-12-29", "buy_fill": 600.2, "test_buy": 600.0, "sell_fill": 601.0,
             "test_sell": 601.0} for _ in range(10)]
    files.write(on.FILLS, json.dumps(recs))
    fc = on.fill_check(files, [], "2026-12-30")
    assert fc["alert"] and files.read(on.STOP_FILE)


def test_trend_rule_matches_the_research_definition():
    closes = [100.0 + 0.1 * k for k in range(130)]
    assert on.trend_ok(closes, 114.0) and not on.trend_ok(closes, 100.0) and not on.trend_ok(closes[:50], 200.0)


def test_runner_sells_overnight_shares_at_the_open_without_a_leftover_alert(tmp_path):
    from datetime import date

    from test_review_and_runner import FakeBroker

    from trading_agent import signing
    from trading_agent.backtest.synthetic import generate
    from trading_agent.live.runner import end_of_day, tick
    from trading_agent.live.state import LocalStateStore
    from trading_agent.universe import UNIVERSE

    class B(FakeBroker):
        def submit_market(self, symbol, side, qty, client_id, time_in_force="day"):
            oid = self._id()
            self.pos[symbol] = self.pos.get(symbol, 0) + (qty if side == "buy" else -qty)
            self.orders[oid] = OrderStatus(oid, "filled", qty, self._last(symbol), self.now)
            return oid

        def order_id_by_client_id(self, cid):
            return None

    files = LocalFileStore(tmp_path)
    signing.write_signed(files, params_mod.default_params(), "test", "defaults")
    on.write_holdings(files, {"SPY": {"buy_day": "2026-06-03", "qty": 5, "buy_fill": 400.0, "sold": False}})
    bars = generate(UNIVERSE, date(2026, 6, 1), 4, bar_minutes=1, seed=11)
    open_utc = datetime(2026, 6, 4, 13, 30, tzinfo=timezone.utc)
    broker = B(bars, open_utc + timedelta(minutes=1))
    broker.pos["SPY"] = 5
    store = LocalStateStore(tmp_path / ".state/runner.pkl")
    for m in range(1, 391):
        broker.now = open_utc + timedelta(minutes=m)
        tick(broker, store, files)
    end_of_day(broker, store, files)
    journal = files.read("knowledge-base/journal/2026-06-04.md")
    assert broker.positions().get("SPY", 0) == 0 or "SPY" in json.dumps(on.read_holdings(files))
    assert "left open from an earlier session" not in journal
    assert on.read_holdings(files)["SPY"]["sold"] is True
    assert json.loads(files.read(on.FILLS))[0]["symbol"] == "SPY"


def test_rejected_market_sale_is_sent_again_and_unreadable_sale_waits(tmp_path):
    files, b = LocalFileStore(tmp_path), Broker()
    nxt = "2026-12-29"
    on.write_holdings(files, {"SPY": {"buy_day": DAY, "qty": 8, "buy_fill": 600.0, "sold": False}})
    b.pos["SPY"] = 8
    st = {}
    on.morning(b, st, files, nxt, et(9, 33, nxt), _log)           # no auction sale: market sale at once
    first = b.sent[-1][5]
    b.pos["SPY"] = 8                                               # pretend it did not fill...
    b.orders[first].status = "rejected"
    b.orders[first].filled_qty = 0
    on.morning(b, st, files, nxt, et(9, 34, nxt), _log)
    assert len(b.sent) == 2 and b.sent[-1][1] == "sell"           # ...so it is sent again
    real = b.order
    b.order = lambda oid: (_ for _ in ()).throw(RuntimeError("timeout"))
    on.morning(b, st, files, nxt, et(9, 35, nxt), _log)
    assert len(b.sent) == 2                                        # never a blind second sale
    b.order = real


def test_auction_sale_never_sells_more_than_held(tmp_path):
    files, b = LocalFileStore(tmp_path), Broker()
    on.write_holdings(files, {"QQQ": {"buy_day": DAY, "qty": 9, "buy_fill": 520.0, "sold": False}})
    assert on.place_open_sales(b, files, "2026-12-29") == [] and b.sent == []
    b.pos["QQQ"] = 4
    on.write_holdings(files, {"QQQ": {"buy_day": DAY, "qty": 9, "buy_fill": 520.0, "sold": False}})
    on.place_open_sales(b, files, "2026-12-29")
    assert b.sent[-1][2] == 4


def test_unsold_holding_at_the_close_raises_an_alert(tmp_path):
    files = LocalFileStore(tmp_path)
    on.write_holdings(files, {"IWM": {"buy_day": DAY, "qty": 21, "buy_fill": 230.0, "sold": False}})
    st = {}
    held = on.settle_evening(Broker(), st, files, "2026-12-29", [], _log)
    assert held == {"IWM": 21} and any("NOT sold" in a for a in st["alerts"])


def test_night_result_from_the_prior_close(tmp_path):
    files, b = LocalFileStore(tmp_path), Broker()
    nxt = "2026-12-29"

    def bars(syms, start, end, timeframe="1Min", adjustment="raw"):
        assert timeframe == "1Day" and adjustment == "raw"   # the official, unadjusted close
        return [Bar(et(16, 0, DAY) - timedelta(hours=16), s, 0, 0, 0, 601.0) for s in syms]
    b.bars = bars
    on.write_holdings(files, {"SPY": {"buy_day": DAY, "qty": 10, "buy_fill": 600.0, "sold": False}})
    b.pos["SPY"] = 10
    on.place_open_sales(b, files, nxt)
    assert on.read_holdings(files)["SPY"]["prior_close"] == 601.0
    assert on.night_result(b, files, nxt, et(9, 25, nxt)) == 0.0       # before the open: not marked yet
    b.price["SPY"] = 590.0
    assert on.night_result(b, files, nxt, et(9, 31, nxt)) == -110.0    # still held: marked at the open price
    b.price["SPY"] = 560.0
    assert on.night_result(b, files, nxt, et(10, 30, nxt)) == -110.0   # frozen: later moves count as the day's
    h = on.read_holdings(files)
    h["SPY"].update({"sold": True, "sell_day": nxt, "sell_fill": 595.0})
    on.write_holdings(files, h)
    assert on.night_result(b, files, nxt) == -60.0
    assert on.night_result(b, files, "2026-12-30") is None    # an earlier night is not today's


def test_second_night_refreshes_the_prior_close(tmp_path):
    files, b = LocalFileStore(tmp_path), Broker()
    closes = {"2026-12-29": 601.0, "2026-12-30": 580.0}

    def bars(syms, start, end, timeframe="1Min", adjustment="raw"):
        day = (end.astimezone(ET).date()).isoformat()
        return [Bar(end - timedelta(hours=20), s, 0, 0, 0, closes[day]) for s in syms]
    b.bars = bars
    on.write_holdings(files, {"SPY": {"buy_day": DAY, "qty": 10, "buy_fill": 600.0, "sold": False}})
    on.night_result(b, files, "2026-12-29", et(9, 31, "2026-12-29"))
    on.night_result(b, files, "2026-12-30", et(9, 31, "2026-12-30"))
    assert on.read_holdings(files)["SPY"]["prior_close"] == 580.0


def test_trend_levels_log_the_numbers_trend_ok_compares():
    closes = [100.0 + i * 0.1 for i in range(130)]
    lv = on.trend_levels(closes, 115.0)
    assert set(lv) == {"price", "sma100", "sma100_20_sessions_before"}
    assert on.trend_ok(closes, 115.0) == (lv["price"] > lv["sma100"] and lv["sma100"] > lv["sma100_20_sessions_before"])
    falling = list(reversed(closes))
    lf = on.trend_levels(falling, 90.0)
    assert on.trend_ok(falling, 90.0) == (lf["price"] > lf["sma100"] and lf["sma100"] > lf["sma100_20_sessions_before"])
    assert on.trend_levels(closes[:50], 115.0) == {}


def test_a_skip_for_no_up_trend_logs_and_records_the_levels(tmp_path, exception_on):
    files, b, state, lines = LocalFileStore(tmp_path), Broker(rising=False), {}, []
    on.evening(b, state, _engine(_params("SPY")), files, DAY, et(15, 56), None, lambda st, m: lines.append(m))
    assert b.sent == []
    got = state["overnight"]["handled"]["SPY"]
    assert got["skipped"] == "no up-trend" and set(got["trend"]) == {"price", "sma100", "sma100_20_sessions_before"}
    assert any("SPY trend check: price" in m for m in lines)
