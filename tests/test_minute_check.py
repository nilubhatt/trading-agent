"""1-minute re-check (research/minute_check.py + brooks_more.manage_m1)."""

import pytest
from test_brooks_rules import _walk

from trading_agent.research import brooks_more as bm
from trading_agent.research import minute_check as mc
from trading_agent.research.days import EXIT_SLOT, build_days


class _D:
    def __init__(self, m1):
        self._tf = {"m1": m1}

    def open_at(self, t):
        return 100.0


def test_target_can_hit_later_in_the_fill_bar():
    d = _D({10: [(99.95, 99.98, 99.94, 99.97), (99.97, 100.02, 99.96, 100.01), (100.01, 100.32, 100.0, 100.3)]})
    assert bm.manage_m1(d, 10, 1, 100.0, 99.8, 100.3) == pytest.approx((10, 10, 100.01, 100.3))


def test_a_minute_touching_both_counts_as_the_stop_and_fill_minute_checks_only_the_stop():
    d = _D({10: [(100.0, 100.02, 99.99, 100.01)], 11: [(100.0, 100.4, 99.7, 100.0)]})
    assert bm.manage_m1(d, 10, 1, 100.0, 99.8, 100.3) == pytest.approx((10, 11, 100.01, 99.79))
    d = _D({10: [(100.0, 100.4, 99.7, 100.0)]})   # fills and stops in the same minute
    assert bm.manage_m1(d, 10, 1, 100.0, 99.8, 100.3) == pytest.approx((10, 10, 100.01, 99.79))


def test_short_side_and_missing_minutes():
    d = _D({10: [(100.0, 100.01, 99.98, 99.99), (99.99, 100.0, 99.69, 99.7)]})
    assert bm.manage_m1(d, 10, -1, 99.99, 100.2, 99.7) == pytest.approx((10, 10, 99.98, 99.7))
    assert bm.manage_m1(_D({10: [(100.0, 100.0, 100.0, 100.0)]}), 10, 1, 100.5, 100.0, 101.0) is None
    assert bm.manage_m1(_D({}), 10, 1, 100.0, 99.8, 100.3) is None
    d = _D({t: [(100.02, 100.05, 100.01, 100.03)] for t in range(10, EXIT_SLOT)})
    assert bm.manage_m1(d, 10, 1, 100.0, 99.8, 101.0) == pytest.approx((10, EXIT_SLOT, 100.02, 100.0))


def test_compare_runs_both_engines_and_switch_is_restored():
    by = build_days(_walk(40, 3))
    for d in by["SPY"][25:]:   # crude minutes: each 5-minute bar repeated as one minute
        d._tf["m1"] = {t: [(d.o[t], d.h[t], d.l[t], d.c[t])] for t in range(len(d.o)) if d.h[t] is not None}
    rows = mc.compare(by, ["Q60f_5|SPY"])
    assert not bm.MINUTE["on"]
    r = rows[0]
    assert r["days"] == 15 and r["five"]["n"] >= r["one"]["n"] >= 0
    assert "Q60f_5|SPY" in mc.report(rows, "2026-12-14")
