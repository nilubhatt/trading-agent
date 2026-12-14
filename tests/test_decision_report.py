"""Nil (Dec 14 2026): the evening report must show which data points drove which decisions, and the
review's verdict on winning and losing trades."""
import json
from datetime import date

from trading_agent import params
from trading_agent.backtest.simulator import run_backtest
from trading_agent.backtest.synthetic import generate
from trading_agent.report import daily
from trading_agent.review import validator
from trading_agent.storage import LocalFileStore
from trading_agent.universe import UNIVERSE


def _result():
    return run_backtest(generate(UNIVERSE, date(2026, 3, 2), 20, seed=3), params.default_params())


def test_every_trade_records_the_data_behind_it():
    r = _result()
    assert r.trades
    for t in r.trades:
        e, x = t.decision["entry"], t.decision["exit"]
        assert e["signal"] and e["atr"] and e["bar"]["close"]
        assert e["sizing"]["qty"] == t.qty and e["sizing"]["risk_usd"] > 0
        assert e["sizing"]["spread_round_trip_usd"] > 0 and "movement" in e
        assert x["reason"] == t.exit_reason and x["initial_stop"] is not None
    assert any(t.decision["stop_moves"] for t in r.trades)
    assert all("inputs" in rej for rej in r.rejections if rej.get("strategy") and "risk gate" not in rej["why"])


def test_report_explains_each_decision_and_the_review(tmp_path):
    r = _result()
    day = r.trades[0].entry_ts[:10]
    todays = [t for t in r.trades if t.entry_ts[:10] == day]
    files = LocalFileStore(tmp_path)
    files.write(f"data/trades/{day}.json", json.dumps([t.to_dict() for t in todays]), "t")
    files.write(f"data/decisions/{day}.json", json.dumps({"signals_not_taken": r.rejections[:3]}), "d")
    files.write(f"data/movement/{day}.json", json.dumps(
        {"SPY": {"status": "active", "from": todays[0].entry_ts, "best_pace": 1.3, "need": 0.75, "checks": 40},
         "UNG": {"status": "sat out", "reason": "market too quiet: moving at 40% of a normal day's pace, needs 75%",
                 "best_pace": 0.4, "need": 0.75, "checks": 40}}), "m")
    analysis = {"trade_reviews": [
        {"trade": f"{day}#1", "result": "win", "what_drove_it": "breakout", "what_worked": "trail held",
         "what_went_wrong": "none", "lesson": "let it run"},
        {"trade": "1999-01-01#1", "result": "loss", "what_drove_it": "x", "what_worked": "x",
         "what_went_wrong": "x", "lesson": "made up"}],
        "lessons": ["keep it simple"]}
    validator._finish(files, day, {"status": "no proposals", "results": []}, analysis)
    outcome = json.loads(files.read(f"review/outcomes/{day}.json"))
    assert [x["trade"] for x in outcome["trade_reviews"]] == [f"{day}#1"]  # unknown trades dropped
    assert "let it run" in files.read(f"knowledge-base/trade-reviews/{day}.md")
    text = daily.build(files, day)["text"]
    for want in ("Why in:", "Data at entry:", "ATR", "morning bias", "Size and risk:", "spread about",
                 "Why out:", "Review (win)", "let it run", "Signals not taken", "Lesson kept: keep it simple",
                 "UNG sat out: market too quiet", "needed 75%", "SPY active from"):
        assert want in text, want


def test_trades_opened_before_this_change_still_close():
    from datetime import datetime, timezone
    from trading_agent.engine import Engine
    from trading_agent.guardrails import GuardState, RiskGuard
    from trading_agent.models import Side
    eng = Engine(params.default_params(), RiskGuard(GuardState(high_water_mark=100_000)))
    eng.start_day("2026-06-04", 100_000)
    ts = datetime(2026, 6, 4, 15, 0, tzinfo=timezone.utc)
    from trading_agent.models import OpenTrade
    t = OpenTrade(symbol="SPY", side=Side.LONG, qty=10, entry_price=600.0, entry_ts=ts,
                  stop_price=599.0, initial_stop=599.0, strategy="orb_placeholder", reason="r", peak_price=600.0)
    del t.context, t.stop_moves  # as in a trade pickled by the old code
    eng.open_trades["SPY"] = t
    eng.on_exit_fill("SPY", 601.0, ts, "test")
    assert eng.closed[-1].decision["exit"]["reason"] == "test"
