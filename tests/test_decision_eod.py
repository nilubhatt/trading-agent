"""After the close: decision log saved, replay check run and reported, rule changes held on a mismatch."""

import json
import pickle

from trading_agent import decision_loop as DL
from trading_agent import params as P
from trading_agent.backtest import synthetic
from trading_agent.backtest.simulator import SimSession
from trading_agent.storage import LocalFileStore
from trading_agent.universe import UNIVERSE
from datetime import date


def _session():
    bars = synthetic.generate(list(UNIVERSE), date(2026, 1, 5), 6, seed=7)
    return SimSession.run_day_with_journal(bars, P.default_params())


class _State(dict):
    pass


def test_end_of_day_writes_log_summary_and_a_passing_replay(tmp_path):
    files = LocalFileStore(tmp_path)
    snap, events, _ = _session()
    eng = pickle.loads(snap)
    eng.decisions = [{"t": "2026-01-12T15:00:00+00:00", "s": "SPY", "row": "default", "ok": True,
                      "sig": [], "act": [], "lag_s": 4.0, "rb": "x", "rbv": 0, "pv": 1, "fsv": 1, "fh": "h", "f": {}}]
    out = DL.end_of_day(files, "2026-01-12", eng, snap, events)
    assert out["replay"]["identical"] is True
    assert files.read("decisions/2026-01-12.jsonl").count("\n") == 1
    summary = json.loads(files.read("data/decision-log/2026-01-12.json"))
    assert summary["records"] == 1 and summary["rows"] == {"SPY": {"default": 1}}
    assert summary["lag_s"]["max"] == 4.0
    check = json.loads(files.read("data/replay-checks/2026-01-12.json"))
    assert check["identical"] and check["events"] == len(events)
    assert DL.replay_ok(files, "2026-01-12") is True
    lines = DL.report_lines(files, "2026-01-12")
    assert any("identical" in l for l in lines)


def test_a_mismatch_is_an_alert_and_holds_rule_changes(tmp_path):
    files = LocalFileStore(tmp_path)
    snap, events, _ = _session()
    eng = pickle.loads(snap)
    for s in eng.settings:
        eng.settings[s]["risk_per_trade_usd"] = 60
    out = DL.end_of_day(files, "2026-01-12", eng, pickle.dumps(eng), events)
    assert out["replay"]["identical"] is False and out["alert"].startswith("ALERT")
    assert DL.replay_ok(files, "2026-01-12") is False
    assert any("did not match" in l for l in DL.report_lines(files, "2026-01-12"))


def test_no_journal_is_reported_plainly_and_does_not_block(tmp_path):
    files = LocalFileStore(tmp_path)
    out = DL.end_of_day(files, "2026-01-12", None, None, None)
    assert out["replay"] is None
    assert DL.replay_ok(files, "2026-01-12") is True  # nothing to check (e.g. the day the loop shipped)
    assert any("no replay" in l for l in DL.report_lines(files, "2026-01-12"))


def test_validator_holds_every_change_when_the_replay_failed(tmp_path):
    from trading_agent.review import validator
    files = LocalFileStore(tmp_path)
    day = "2026-01-12"
    files.write(f"review/inbox/{day}/facts.json", json.dumps({"day": day, "trades": []}))
    files.write(f"review/inbox/{day}/proposals.json", json.dumps({"proposals": [
        {"scope": "group:equity_index", "path": "groups.equity_index.risk_per_trade_usd",
         "proposed_value_json": "90", "hypothesis": "smaller risk", "evidence": []}]}))
    files.write(f"data/replay-checks/{day}.json", json.dumps({"day": day, "identical": False, "events": 5,
                                                              "mismatches": [{"i": 1, "call": "on_bar"}]}))
    out = validator.validate_day(files, day)
    assert "replay" in out["status"] and all(r["status"] == "held" for r in out["results"])
    assert not out.get("accepted")
