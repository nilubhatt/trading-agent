import json
from datetime import date, datetime, timedelta, timezone

from trading_agent import params
from trading_agent.backtest import data
from trading_agent.backtest.synthetic import generate
from trading_agent.live.broker import Account, Clock, OrderStatus
from trading_agent.live.runner import end_of_day, tick
from trading_agent.live.state import LocalStateStore
from trading_agent.models import Side
from trading_agent.review import loop
from trading_agent.review.reviewers.channel import ChannelReviewer
from trading_agent.storage import LocalFileStore
from trading_agent.universe import UNIVERSE


def _repo(tmp_path, days=12):
    files = LocalFileStore(tmp_path)
    files.write("config/params.json", params.dumps(params.default_params()))
    data.save_days(generate(UNIVERSE, date(2026, 6, 1), days, bar_minutes=1, seed=5), tmp_path / "data/bars/1min")
    return files


def _proposal(path, value, action="change"):
    return json.dumps({"action": action, "observations": "test", "hypothesis": "h", "path": path,
                       "proposed_value_json": json.dumps(value), "expected_effect": "e", "lessons": ["keep it simple"]})


def test_channel_review_waits_then_runs(tmp_path):
    files = _repo(tmp_path)
    day = "2026-06-16"
    loop.prepare(files, day)
    assert "Tunable parameters" in files.read(f"review/inbox/{day}/packet.md")
    assert loop.run_review(files, day, ChannelReviewer(files))["status"] == "waiting for reviewer"

    files.write(f"review/inbox/{day}/proposal.json", _proposal("strategies.orb_placeholder.params.stop_atr_mult", 2.0))
    out = loop.run_review(files, day, ChannelReviewer(files))
    assert out["status"] in ("accepted", "rejected")
    assert files.read(f"review/outcomes/{day}.json")
    assert "keep it simple" in files.read("knowledge-base/lessons.md")
    assert "stop_atr_mult" in files.read("knowledge-base/changelog.md")
    stored = json.loads(files.read("config/params.json"))
    if out["status"] == "accepted":
        assert stored["strategies"]["orb_placeholder"]["params"]["stop_atr_mult"] == 2.0
    else:
        assert stored["strategies"]["orb_placeholder"]["params"]["stop_atr_mult"] == 1.5


def test_review_cannot_touch_guardrails(tmp_path):
    files = _repo(tmp_path, days=2)
    day = "2026-06-02"
    files.write(f"review/inbox/{day}/packet.md", "x")
    files.write(f"review/inbox/{day}/proposal.json", _proposal("guardrails.MAX_DRAWDOWN_PCT", 0.5))
    out = loop.run_review(files, day, ChannelReviewer(files))
    assert out["status"] == "rejected" and "not allowed" in out["decision"]


class FakeBroker:
    """Fills market orders instantly at the latest close; enough to drive the runner."""

    def __init__(self, bars, now):
        self.all = bars
        self.now = now
        self.equity = 100_000.0
        self.orders = {}
        self.pos = {}
        self.n = 0

    def _last(self, sym):
        return [b for b in self.all if b.symbol == sym and b.ts < self.now][-1].close

    def clock(self):
        return Clock(True, self.now, self.now, self.now)

    def account(self):
        return Account(self.equity, 100_000.0, False)

    def positions(self):
        return {k: v for k, v in self.pos.items() if v}

    def _id(self):
        self.n += 1
        return f"o{self.n}"

    def submit_entry(self, symbol, side, qty, stop_price, client_id):
        oid, sid = self._id(), self._id()
        px = self._last(symbol)
        self.pos[symbol] = qty * (1 if side is Side.LONG else -1)
        self.orders[oid] = OrderStatus(oid, "filled", qty, px, self.now, stop_leg_id=sid)
        self.orders[sid] = OrderStatus(sid, "new", 0, None, None)
        return oid

    def order(self, oid):
        return self.orders[oid]

    def replace_stop(self, sid, price):
        pass

    def cancel(self, oid):
        self.orders[oid].status = "canceled"

    def close_position(self, symbol):
        oid = self._id()
        q = abs(self.pos.get(symbol, 0))
        self.pos[symbol] = 0
        self.orders[oid] = OrderStatus(oid, "filled", q, self._last(symbol), self.now)
        return oid

    def bars(self, symbols, start, end, timeframe="1Min"):
        return [b for b in self.all if b.symbol in symbols and start <= b.ts < end]


def test_runner_trades_a_session_and_writes_the_journal(tmp_path):
    files = LocalFileStore(tmp_path)
    files.write("config/params.json", params.dumps(params.default_params()))
    bars = generate(UNIVERSE, date(2026, 6, 1), 4, bar_minutes=1, seed=11)
    day = "2026-06-04"
    open_utc = datetime(2026, 6, 4, 13, 30, tzinfo=timezone.utc)  # 09:30 ET in June
    broker = FakeBroker(bars, open_utc + timedelta(minutes=1))
    store = LocalStateStore(tmp_path / ".state/runner.pkl")
    for m in range(1, 391):
        broker.now = open_utc + timedelta(minutes=m)
        tick(broker, store, files)
    res = end_of_day(broker, store, files)
    assert res["status"] == "finalized"
    assert files.read(f"knowledge-base/journal/{day}.md")
    assert files.read(f"data/bars/1min/{day}.csv")
    trades = json.loads(files.read(f"data/trades/{day}.json"))
    assert all(t["exit_ts"][:10] == day for t in trades)
    assert not broker.positions()
