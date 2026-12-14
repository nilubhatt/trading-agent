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
        for st, ex in [(x, e) for x in sc.STOPS for e in sc.EXITS]:
            for d in days:
                ts = sc.trades(d, rule, st, exit=ex)
                if not ts:
                    continue
                fired.add(rule)
                last = -1
                for t in ts:
                    assert t["side"] in (1, -1) and last <= t["in"] <= t["out"] <= EXIT_SLOT
                    assert (ex != "fixed" or t["out"] - t["in"] <= sc.MAX_BARS) and t["cost"] > 0
                    assert t["net"] < t["gross"]
                    last = t["out"]
                first = ts[0]
                again = sc.trades(_scramble_after(d, first["in"] + 1, rng), rule, st, exit=ex)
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
        if r["exit"] == "fixed":
            assert r["needed"] > r["cautious"]["win"] - 0.05
    md = sc.report(rows, "2026-12-14")
    assert "Win needed" in md and "best case" in md
    assert {h.id for h in hy.SCALPS} == {f"{k}_{round(s * 1e4)}{sc.SUFFIX[e]}" for k in sc.RULES
                                         for s in sc.STOPS for e in sc.EXITS}
    assert {r["exit"] for r in rows} == set(sc.EXITS)


def test_half_exit_books_half_at_the_target_and_never_loses_after_it():
    days = build_days(_walk(80, 5))["SPY"][25:]
    seen = 0
    for d in days:
        for t in sc.trades(d, "S0", 0.001, exit="half"):
            if t["how"].startswith("target+"):
                seen += 1
                # half at +0.1%, the rest at breakeven or better (less a stop's slippage)
                assert t["gross"] >= 0.5 * sc.TARGET * 1e4 - 2
    assert seen > 20
