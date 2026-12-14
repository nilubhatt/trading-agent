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


def test_one_minute_bars_settle_which_came_first_inside_a_5_minute_bar():
    from trading_agent.research.days import Day, SLOTS
    o, h, l, c, v = ([100.0] * SLOTS for _ in range(5))
    # slot 10 touches both a long's 0.1% target (100.11) and its 0.1% stop (99.9)
    h[10], l[10] = 100.2, 99.8
    d = Day("SPY", "2020-01-02", o, h, l, c, v)
    tgt, stp = 100.0 * 1.001, 100.0 * 0.999
    assert sc._leg_exit(d, 1, 100.0, 10, 20, stp, None, tgt, False)[2] == "stop"  # no minutes: cautious
    d._tf["m1"] = {10: [(100, 100.05, 99.95, 100), (100, 100.2, 100, 100.1), (100, 100, 99.8, 99.9)]}
    assert sc._leg_exit(d, 1, 100.0, 10, 20, stp, None, tgt, False)[2] == "target"
    d._tf["m1"] = {10: [(100, 100, 99.8, 99.9), (100, 100.2, 100, 100.1)]}
    assert sc._leg_exit(d, 1, 100.0, 10, 20, stp, None, tgt, False)[2] == "stop"
    d._tf["m1"] = {10: [(100, 100.2, 99.8, 100)]}  # one minute touches both: still the stop
    assert sc._leg_exit(d, 1, 100.0, 10, 20, stp, None, tgt, False)[2] == "stop"


def test_attach_minutes_groups_1_minute_bars_by_5_minute_slot():
    from datetime import datetime, timedelta
    from trading_agent.clock import ET
    from trading_agent.models import Bar
    by = build_days(_walk(30, 2))
    d = by["SPY"][3]
    t0 = datetime.fromisoformat(d.day + "T09:30:00").replace(tzinfo=ET)
    mins = [Bar(t0 + timedelta(minutes=k), "SPY", 1, 2, 0.5, 1.5, 10) for k in range(10)]
    assert sc.attach_minutes(by, mins) >= 1
    assert sc.minute_coverage(by) > 0
    m1 = d._tf["m1"]
    assert sum(len(x) for x in m1.values()) == 10 and all(len(x) <= 5 for x in m1.values())
