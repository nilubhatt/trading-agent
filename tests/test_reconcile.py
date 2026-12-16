"""The reconciler (facts only) and the learning expert (lessons from those facts), kept apart."""

import json

from trading_agent.live import actions as action_ledger
from trading_agent.review import reconcile, roles
from trading_agent.review.packet import build_learner_packet
from trading_agent.review.validator import _execution_learning
from trading_agent.report.daily import learning_lines, reconciliation_lines


class Mem:
    def __init__(self):
        self.d = {}

    def read(self, p):
        return self.d.get(p)

    def write(self, p, text, msg=""):
        self.d[p] = text

    def append(self, p, text, msg=""):
        self.d[p] = (self.d.get(p) or "") + text

    def list(self, prefix):
        return sorted(k for k in self.d if k.startswith(prefix + "/"))


DAY = "2026-12-15"


def trade(sym, side, qty, entry, exit_, gross):
    return {"symbol": sym, "side": side, "qty": qty, "entry_price": entry, "exit_price": exit_, "gross_pnl": gross}


def fill(sym, side, qty, price, oid="o"):
    return {"symbol": sym, "side": side, "qty": str(qty), "price": str(price), "order_id": oid}


def test_clean_day():
    ledger = [{"ts": "t", "action": "submit_entry", "symbol": "SPY", "result_id": "a"},
              {"ts": "t", "action": "replace_stop", "order_id": "s1", "result_id": "s2"},
              {"ts": "t", "action": "close_position", "symbol": "SPY", "result_id": "c"}]
    orders = [{"id": "a", "symbol": "SPY"}, {"id": "s1", "symbol": "SPY", "replaced_by": "s2", "parent": "a"},
              {"id": "s2", "symbol": "SPY", "replaces": "s1"}, {"id": "c", "symbol": "SPY"}]
    fills = [fill("SPY", "buy", 10, 500.0, "a"), fill("SPY", "sell", 10, 501.0, "c")]
    rep = reconcile.reconcile(DAY, ledger, [trade("SPY", "long", 10, 500.0, 501.0, 10.0)], [], orders, fills, [],
                              {"equity": "100010", "last_equity": "100000"}, ["ok line"])
    assert rep["status"] == "clean", rep["items"]
    assert rep["per_symbol"]["SPY"]["broker_pnl"] == 10.0


def test_mondays_failures_are_all_listed():
    """Monday: refused stop moves, refused closes, shorts open after the close, unrecorded fills."""
    ledger = [{"ts": "t", "action": "replace_stop", "order_id": "old", "error": "422 order already replaced"},
              {"ts": "t", "action": "close_position", "symbol": "GLD", "error": "403 insufficient qty available"}]
    fills = [fill("GLD", "sell_short", 105, 337.136), fill("SPY", "buy", 10, 500), fill("SPY", "sell", 10, 497.32)]
    positions = [{"symbol": "GLD", "qty": "-105", "current_price": "335", "unrealized_pl": "224.28"}]
    rep = reconcile.reconcile(DAY, ledger, [trade("SPY", "long", 10, 500, 497.32, -26.8)], [], [], fills, positions,
                              None, ["ERROR could not move stop"])
    kinds = [i["kind"] for i in rep["items"]]
    assert rep["status"] == "mismatch"
    assert kinds.count("refused_action") == 2
    assert "unrecorded_fills" in kinds and "open_after_close" in kinds and "system_error" in kinds
    assert [i["id"] for i in rep["items"]] == [f"R{n}" for n in range(1, len(kinds) + 1)]


def test_leftover_closed_at_open_is_an_unmanaged_trade_not_a_mismatch():
    carry = [{"symbol": "XLE", "qty": -354, "previous": {"entry_price": 58.89}, "close_order": "c",
              "fill_price": 58.5, "pnl_before_costs": 138.06}]
    rep = reconcile.reconcile(DAY, [], [], carry, [], [fill("XLE", "buy", 354, 58.5, "c")], [],
                              {"equity": "1", "last_equity": "0"}, [])
    assert rep["status"] == "clean", rep["items"]
    assert rep["per_symbol"]["XLE"]["broker_pnl"] == 138.06
    assert any(i["kind"] == "unmanaged_position" for i in rep["items"])


def test_queued_close_from_yesterday_shows_as_unrecorded():
    rep = reconcile.reconcile(DAY, [], [], [], [], [fill("XLF", "buy", 523, 54.0, "yesterdays")], [], None, [])
    assert rep["status"] == "mismatch"
    assert rep["items"][0]["kind"] == "unrecorded_fills"


def test_pnl_and_foreign_orders():
    ledger = [{"ts": "t", "action": "submit_entry", "symbol": "QQQ", "result_id": "a"}]
    orders = [{"id": "a", "symbol": "QQQ"}, {"id": "manual", "symbol": "IWM", "side": "buy", "type": "market",
                                              "qty": "1", "status": "canceled"}]
    fills = [fill("QQQ", "buy", 10, 400), fill("QQQ", "sell", 10, 402)]
    rep = reconcile.reconcile(DAY, ledger, [trade("QQQ", "long", 10, 400, 402, 5.0)], [], orders, fills, [], None, [])
    kinds = {i["kind"] for i in rep["items"]}
    assert "pnl_mismatch" in kinds and "order_not_sent_by_system" in kinds


def test_action_recorder_records_success_and_error():
    class B:
        def submit_entry(self, symbol, side, qty, stop_price, client_id):
            return "id1"

        def cancel(self, order_id):
            raise RuntimeError("422 already replaced")

        def clock(self):
            return "clock"

    state = {}
    b = action_ledger.wrap(B(), state)
    assert b.submit_entry("SPY", "long", 5, 499.0, "cid") == "id1"
    try:
        b.cancel("x")
    except RuntimeError:
        pass
    assert b.clock() == "clock"
    assert action_ledger.wrap(b, state)._broker.__class__ is B  # no double wrapping
    a1, a2 = state["actions"]
    assert a1["action"] == "submit_entry" and a1["result_id"] == "id1" and a1["symbol"] == "SPY"
    assert a2["action"] == "cancel" and "422" in a2["error"]


def test_learner_sees_only_the_reconciliation_and_its_citations_are_checked():
    files = Mem()
    rep = reconcile.reconcile(DAY, [{"ts": "t", "action": "cancel", "order_id": "x", "error": "boom"}],
                              [], [], [], [], [], None, [])
    reconcile.save(files, DAY, rep)
    files.write(f"review/inbox/{DAY}/packet.md", "STRATEGY PACKET SECRET")
    files.write("knowledge-base/incidents/2026-12-14-stop-orders.md", "# Incident")
    packet = build_learner_packet(files, DAY)
    assert "R1" in packet and "Incident" in packet and "STRATEGY PACKET SECRET" not in packet
    prompt = roles.prompt_for("learner", packet)
    assert "LEARNING EXPERT" in prompt
    answer = {"lessons": [{"lesson": "Cancels can fail; check the result.", "cites": ["R1"]},
                          {"lesson": "Made up.", "cites": ["R9"]}],
              "fixes_needed": [{"problem": "No cites.", "cites": []}], "notes": ""}
    roles.parse("learner", json.dumps(answer))
    files.write(f"review/inbox/{DAY}/learning.json", json.dumps(answer))
    learned = _execution_learning(files, DAY)
    assert [l["cites"] for l in learned["lessons"]] == [["R1"]]
    assert learned["fixes_needed"] == [] and learned["dropped"] == 2
    assert any("R1" in l for l in learning_lines({"execution_learning": learned}))


def test_mismatch_holds_changes_and_shows_in_report():
    files = Mem()
    reconcile.save(files, DAY, reconcile.reconcile(DAY, [], [], [], [], [fill("XLF", "buy", 1, 1)], [], None, []))
    ok, why = reconcile.trustworthy(files, DAY)
    assert not ok and "match" in why
    lines = reconciliation_lines(files, DAY)
    assert lines[0].startswith("- Status: MISMATCH") and any("no strategy change" in l for l in lines)
    reconcile.write_failed(files, "2026-12-16", "boom")
    assert reconcile.trustworthy(files, "2026-12-16")[0] is False
    assert reconcile.trustworthy(files, "2026-12-17") == (True, "no reconciliation for this day")
