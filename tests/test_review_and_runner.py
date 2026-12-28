import json
from datetime import date, datetime, timedelta, timezone

from trading_agent import params
from trading_agent.backtest import data
from trading_agent.backtest.synthetic import generate
from trading_agent.live.broker import Account, Clock, OrderStatus
from trading_agent.live.runner import end_of_day, tick
from trading_agent.live.state import LocalStateStore
from trading_agent.models import Side
from trading_agent import signing
from trading_agent.review import orchestrator, roles, validator
from trading_agent.storage import LocalFileStore
from trading_agent.universe import UNIVERSE


DAY = "2026-06-16"


def _trade(sym, day, i, pnl):
    return {"symbol": sym, "side": "long", "qty": 10, "entry_ts": f"{day}T15:{10 + i:02d}:00+00:00",
            "entry_price": 100.0, "exit_ts": f"{day}T15:{40 + i:02d}:00+00:00", "exit_price": 100.0 + pnl / 10,
            "strategy": "orb_placeholder", "entry_reason": "test", "exit_reason": "trailing stop",
            "gross_pnl": pnl + 1, "fees": 0.0, "spread_cost": 1.0, "net_pnl": pnl, "initial_risk_usd": 100.0,
            "tags": {}}


def _seed_live(files, n_days=6):
    """Enough live paper history that the discipline auditor lets a change go on to the test."""
    for k in range(n_days):
        d = f"2026-06-{8 + k:02d}"
        files.write(f"data/trades/{d}.json", json.dumps(
            [_trade(sym, d, i, 50.0 if (i + k) % 2 else -40.0) for sym in UNIVERSE for i in range(2)]))


def _repo(tmp_path, days=12, live=True):
    files = LocalFileStore(tmp_path)
    signing.write_signed(files, params.default_params(), "test", "defaults")
    data.save_days(generate(UNIVERSE, date(2026, 6, 1), days, bar_minutes=1, seed=5), tmp_path / "data/bars/1min")
    if live:
        _seed_live(files)
    files.write(f"data/trades/{DAY}.json", "[]")
    return files


def _analysis():
    return {"groups": [{"group": "commodities", "observations": "o", "concerns": "c"}],
            "account_observations": "a", "lessons": ["keep it simple"], "trade_reviews": []}


def _proposal(facts, path, value, scope, metric_key=None, value_override=None):
    key = metric_key or next(k for k in facts["metrics"] if k.startswith(f"bt.group.{scope}.") or scope == "account")
    v = facts["metrics"][key] if value_override is None else value_override
    return {"scope": scope, "path": path, "proposed_value_json": json.dumps(value), "hypothesis": "h",
            "expected_effect": "e", "evidence": {"metrics": [{"key": key, "value": v}], "trades": []}}


def _fake_agents(proposals, verdicts):
    def call(role, prompt, schema):
        if role == "analyst":
            return json.dumps(_analysis()), "fake analyst"
        if role == "strategist":
            assert "Analyst's notes" in prompt
            return json.dumps({"proposals": proposals, "notes": ""}), "fake strategist"
        assert "Analyst's notes" not in prompt  # the critic never sees the analyst
        return json.dumps({"critiques": [{"index": i, "verdict": v, "reasons": "r"}
                                         for i, v in enumerate(verdicts)]}), "fake critic"
    return call


def test_full_review_pipeline_records_everything(tmp_path):
    files = _repo(tmp_path)
    facts = orchestrator.prepare(files, DAY)
    assert files.read(f"review/inbox/{DAY}/packet.md").count("## Group ") == 3
    assert any(k.startswith("bt.group.commodities.") for k in facts["metrics"])
    props = [_proposal(facts, "groups.commodities.exits.trail_atr_mult", 3.0, "commodities"),
             _proposal(facts, "groups.sectors.strategies.orb_placeholder.params.stop_atr_mult", 2.0, "sectors")]
    orchestrator.run_agents(files, DAY, _fake_agents(props, ["approve", "veto"]))
    out = validator.validate_day(files, DAY)
    r0, r1 = out["results"]
    assert (r0["stage"], r0["status"]) in (("test", "rejected"), ("long-history", "held"))
    assert r1["status"] == "rejected" and r1["stage"] == "critic"
    for step in ("prepare", "analyst", "strategist", "critic", "validator"):
        assert files.read(f"audit/{DAY}/{step}.json"), step
    assert files.read(f"review/outcomes/{DAY}.json")
    assert "keep it simple" in files.read("knowledge-base/lessons.md")
    assert "trail_atr_mult" in files.read("knowledge-base/changelog.md")
    live, note = signing.read_verified(files)
    assert live is not None, note
    want = 2.0  # no change goes live on 60 days alone: long history is not loaded in this test
    assert live["groups"]["commodities"]["exits"]["trail_atr_mult"] == want
    assert live["groups"]["equity_index"]["exits"]["trail_atr_mult"] == 2.0


def test_validator_rejects_bad_proposals_before_testing(tmp_path):
    files = _repo(tmp_path, days=3)
    facts = orchestrator.prepare(files, DAY)
    key = next(iter(facts["metrics"]))
    props = [
        {**_proposal(facts, "guardrails.MAX_DRAWDOWN_PCT", 0.5, "account", key)},                 # not tunable
        _proposal(facts, "groups.equity_index.exits.trail_atr_mult", 2.5, "sectors", key),           # wrong scope
        _proposal(facts, "groups.sectors.exits.trail_atr_mult", 2.5, "sectors", "bt.made.up", 1.0),  # invented metric
        _proposal(facts, "groups.commodities.exits.trail_atr_mult", 2.5, "commodities", key, 123456.0),  # wrong number
        _proposal(facts, "account.risk_per_trade_usd", 500, "account", key),                         # out of range
    ]
    orchestrator.run_agents(files, DAY, _fake_agents(props, ["approve"] * 5))
    out = validator.validate_day(files, DAY)
    stages = [(r["status"], r["stage"]) for r in out["results"]]
    assert stages == [("rejected", "rules"), ("rejected", "rules"), ("rejected", "evidence"),
                      ("rejected", "evidence"), ("rejected", "rules")]
    assert out["accepted"] == []


def test_agent_answers_must_match_their_schema():
    import pytest
    with pytest.raises(ValueError):
        roles.parse("critic", json.dumps({"critiques": [{"index": 0, "verdict": "maybe", "reasons": ""}]}))
    with pytest.raises(ValueError):
        roles.parse("strategist", json.dumps({"proposals": [], "notes": "", "place_order": True}))


def test_unsigned_or_tampered_settings_are_not_trusted(tmp_path):
    files = LocalFileStore(tmp_path)
    p = params.default_params()
    signing.write_signed(files, p, "test", "x")
    assert signing.read_verified(files)[0] is not None
    tampered = params.with_change(p, "account.risk_per_trade_usd", 150)
    files.write("config/params.json", params.dumps(tampered))  # an agent edits the file directly
    got, note = signing.read_verified(files)
    assert got is None and "signature" in note


class FakeBroker:
    """Fills market orders instantly at the latest close; enough to drive the runner."""

    # Earlier sessions for the sit-out filter's range history (5-minute bars only).
    HISTORY = generate(UNIVERSE, date(2026, 5, 22), 6, bar_minutes=5, seed=99)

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
        got = [b for b in self.all if b.symbol in symbols and start <= b.ts < end]
        if timeframe == "1Day":
            return []  # no daily history in this fake: no multi-day trend
        if timeframe == "5Min":
            got = [b for b in self.HISTORY if b.symbol in symbols and start <= b.ts < end] + data.resample(got, 5)
        return got


def _run_session(tmp_path, files):
    bars = generate(UNIVERSE, date(2026, 6, 1), 4, bar_minutes=1, seed=11)
    day = "2026-06-04"
    open_utc = datetime(2026, 6, 4, 13, 30, tzinfo=timezone.utc)  # 09:30 ET in June
    broker = FakeBroker(bars, open_utc + timedelta(minutes=1))
    store = LocalStateStore(tmp_path / ".state/runner.pkl")
    for m in range(1, 391):
        broker.now = open_utc + timedelta(minutes=m)
        tick(broker, store, files)
    return broker, end_of_day(broker, store, files), day


def test_runner_trades_a_session_and_writes_the_journal(tmp_path):
    files = LocalFileStore(tmp_path)
    signing.write_signed(files, params.default_params(), "test", "defaults")
    broker, res, day = _run_session(tmp_path, files)
    assert res["status"] == "finalized"
    assert files.read(f"review/inbox/{day}/packet.md")
    assert files.read(f"knowledge-base/journal/{day}.md")
    assert files.read(f"data/bars/1min/{day}.csv")
    trades = json.loads(files.read(f"data/trades/{day}.json"))
    assert all(t["exit_ts"][:10] == day for t in trades)
    assert not broker.positions()


def test_runner_ignores_tampered_settings_and_alerts(tmp_path):
    files = LocalFileStore(tmp_path)
    signing.write_signed(files, params.default_params(), "test", "defaults")
    bad = params.with_change(params.default_params(), "groups.equity_index.strategies.orb_placeholder.params.stop_atr_mult", 0.5)
    files.write("config/params.json", params.dumps(bad))
    broker, res, day = _run_session(tmp_path, files)
    assert res["status"] == "finalized"
    assert "ALERT" in files.read(f"knowledge-base/journal/{day}.md")


def test_manual_pause_stops_new_trades_and_shows_in_the_journal(tmp_path):
    from trading_agent.review import discipline
    files = LocalFileStore(tmp_path)
    signing.write_signed(files, params.default_params(), "test", "defaults")
    discipline.set_pause(files, True, "nil", "test pause", now=datetime(2026, 6, 4, 13, 0, tzinfo=timezone.utc))
    broker, res, day = _run_session(tmp_path, files)
    assert res["status"] == "finalized"
    assert json.loads(files.read(f"data/trades/{day}.json")) == []
    journal = files.read(f"knowledge-base/journal/{day}.md")
    assert "## Discipline" in journal and "pause by nil" in journal
    assert json.loads(files.read(f"review/discipline/{day}.json"))["overrides"]["count"] == 1


def test_a_full_live_session_replays_identically_and_logs_every_bar(tmp_path):
    files = LocalFileStore(tmp_path)
    signing.write_signed(files, params.default_params(), "test", "defaults")
    broker, res, day = _run_session(tmp_path, files)
    check = json.loads(files.read(f"data/replay-checks/{day}.json"))
    assert check["identical"] is True, check["mismatches"][:3]
    assert check["events"] > 300
    summary = json.loads(files.read(f"data/decision-log/{day}.json"))
    assert summary["records"] >= 8 * 70 and summary["lag_s"] is not None
    assert files.read(f"decisions/{day}.jsonl").count("\n") == summary["records"]
    trades = json.loads(files.read(f"data/trades/{day}.json"))
    assert summary["actions"] >= len(trades)
    from trading_agent.report import daily
    text = daily.build(files, day)["text"]
    assert "Replay check: identical" in text


def test_a_signed_rule_table_is_used_live_and_a_bad_one_falls_back_with_an_alert(tmp_path):
    from trading_agent import rulebook as R
    files = LocalFileStore(tmp_path)
    prm = params.default_params()
    signing.write_signed(files, prm, "test", "defaults")
    rb = R.default_rulebook(prm)
    rb["version"] = 1
    for g in rb["groups"]:
        rb["groups"][g]["rows"] = []  # no matching row: no new entries anywhere
    R.write_signed(files, rb, prm, "nil", "test: no entries")
    broker, res, day = _run_session(tmp_path, files)
    assert json.loads(files.read(f"data/trades/{day}.json")) == []
    assert json.loads(files.read(f"data/replay-checks/{day}.json"))["identical"] is True

    files2 = LocalFileStore(tmp_path / "b")
    signing.write_signed(files2, prm, "test", "defaults")
    R.write_signed(files2, rb, prm, "nil", "test")
    files2.write(R.RULEBOOK_PATH, files2.read(R.RULEBOOK_PATH).replace('"version": 1', '"version": 2'))
    _run_session(tmp_path / "b", files2)
    assert "rulebook signature" in files2.read(f"knowledge-base/journal/{day}.md")


def _accepting_props(files):
    facts = orchestrator.prepare(files, DAY)
    return facts, [_proposal(facts, "groups.commodities.exits.trail_atr_mult", 3.0, "commodities")]


def test_a_change_needs_the_long_history_check_too(tmp_path, monkeypatch):
    from trading_agent.review import experiment as E
    calls = []

    def ok(files, base, cand, group, symbols, label, budget):
        calls.append((group, tuple(symbols)))
        return {"passed": True, "reasons": [], "steps": {}, "first_day": "2016-01-04", "last_day": "2026-12-11"}

    def bad(files, base, cand, group, symbols, label, budget):
        return {"passed": False, "reasons": ["random-entry benchmark: beat 40% of random runs (needs 95%)"]}

    monkeypatch.setattr(validator, "run_experiment",
                        lambda *a, **k: E.ExperimentResult(True, "beat baseline", ["UNG", "GLD"], {}, {}, [], 40))
    for check, want in ((None, ("held", "long-history")), (bad, ("rejected", "long-history")), (ok, ("accepted", "test"))):
        files = _repo(tmp_path / str(want), days=3)
        facts, props = _accepting_props(files)
        orchestrator.run_agents(files, DAY, _fake_agents(props, ["approve"]))
        out = validator.validate_day(files, DAY, long_check=check)
        r = out["results"][0]
        assert (r["status"], r["stage"]) == want, r
        live, _ = signing.read_verified(files)
        assert live["groups"]["commodities"]["exits"]["trail_atr_mult"] == (3.0 if check is ok else 2.0)
    assert calls == [("commodities", ("UNG", "GLD"))]


def test_runner_records_its_end_of_day_value_and_reads_the_sizing_value_next_morning(tmp_path):
    """Sizes that grow (Dec 28 2026): our own end-of-day record is kept, and the next morning's sizing value is
    checked against it. Without growth signed on, nothing in sizing changes and no alert is raised."""
    files = LocalFileStore(tmp_path)
    signing.write_signed(files, params.default_params(), "test", "defaults")
    broker, res, day = _run_session(tmp_path, files)
    store = LocalStateStore(tmp_path / ".state/runner.pkl")
    st = store.load()
    assert st["eod_equity"] == broker.equity
    assert st["sizing_equity"] == 100_000.0
    assert not any("sizes" in str(a) for a in st.get("alerts", []))


def test_runner_with_growth_signed_on_starts_at_the_base_and_keeps_a_bounded_record(tmp_path):
    files = LocalFileStore(tmp_path)
    p = params.enable_by_human(params.default_params(), "symbols.QQQ.strategies.qqq_pair", True, "nil", "2026-12-28")
    p = params.set_by_human(p, "symbols.QQQ.strategies.qqq_pair.params.grow_with_account", 1)
    signing.write_signed(files, p, "test", "growth on")
    broker, res, day = _run_session(tmp_path, files)
    st = LocalStateStore(tmp_path / ".state/runner.pkl").load()
    assert res["status"] == "finalized"
    assert st["sizing_equity"] == 100_000.0                       # no record yet: a reading can't grow sizes
    assert any("sizes grow with the account" in x for x in st.get("log", []))
    assert st["eod_equity"] == min(broker.equity, 100_000.0 * 1.1)
