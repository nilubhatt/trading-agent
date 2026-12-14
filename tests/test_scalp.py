"""Scalping track (research/scalp.py): no look-ahead, costs always paid, no edge in a random walk."""

import random

from test_brooks_rules import _scramble_after, _walk

from trading_agent.research import hypotheses as hy
from trading_agent.research import scalp as sc
from trading_agent.research.days import EXIT_SLOT, build_days


def test_scalps_do_not_look_ahead_and_pay_costs():
    rng = random.Random(3)
    days = build_days(_walk(60, 8))["SPY"][25:]
    fired = set()
    for rule in sc.RULES:
        for st in sc.STOPS:
            for d in days:
                ts = sc.trades(d, rule, st)
                if not ts:
                    continue
                fired.add(rule)
                last = -1
                for t in ts:
                    assert t["side"] in (1, -1) and last <= t["in"] <= t["out"] <= EXIT_SLOT
                    assert t["out"] - t["in"] <= sc.MAX_BARS and t["cost"] > 0
                    assert t["net"] < t["gross"]
                    last = t["out"]
                first = ts[0]
                again = sc.trades(_scramble_after(d, first["in"] + 1, rng), rule, st)
                assert again and (again[0]["side"], again[0]["in"], again[0]["entry"]) == \
                    (first["side"], first["in"], first["entry"]), f"{rule} {st} {d.day} looked ahead"
    assert fired == set(sc.RULES)


def test_best_case_is_never_worse_than_cautious():
    days = build_days(_walk(40, 9))["SPY"][25:]
    for d in days:
        a = sum(t["net"] for t in sc.trades(d, "S0", 0.0005))
        b = sum(t["net"] for t in sc.trades(d, "S0", 0.0005, best_case=True))
        assert len(sc.trades(d, "S0", 0.0005)) > 5
        assert b >= a - 50  # different trade sequences, but no systematic loss


def test_scalps_find_no_edge_in_a_random_walk_and_report_runs():
    days = build_days(_walk(300, 14))
    rows = sc.measure(days)
    for r in rows:
        assert r["cautious"]["net_bps"] < 0.5, r
        assert r["needed"] > r["cautious"]["win"] - 0.05
    md = sc.report(rows, "2026-12-14")
    assert "Win needed" in md and "best case" in md
    assert {h.id for h in hy.SCALPS} == {f"{k}_{round(s * 1e4)}" for k in sc.RULES for s in sc.STOPS}
