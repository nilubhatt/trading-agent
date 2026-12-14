"""Al Brooks's opening claims and rules (research/brooks_open.py): no look-ahead, sane numbers."""

import random
from datetime import date

from test_brooks_rules import _days, _scramble_after, _walk

from trading_agent.research import brooks_open as bo
from trading_agent.research import hypotheses as hy
from trading_agent.research import scan as rs
from trading_agent.research.days import EXIT_SLOT


def test_measure_gives_shares_between_0_and_1_and_a_report():
    days = _days(n=120, seed=11)
    m = bo.measure({"SPY": days})["SPY"]
    assert m["days"] > 50
    by = m["extreme_by_bar"]
    assert by[1] <= by[7] <= by[12] <= by[15] <= by[18] <= by[30] <= m["days"]
    for label, _, f in bo.CLAIMS:
        x = f(m)
        assert x is None or 0 <= x <= 1, label
    walk = bo.measure({"RW": bo.random_walk(300, 2)})["RW"]
    md = bo.report({"SPY": m}, "2026-12-14", walk)
    assert "Design years 2016-2024" in md and "by bar 18" in md and "Random walk" in md


def test_opening_rules_do_not_look_ahead_and_fire():
    rng = random.Random(4)
    days = _days(n=160, seed=9)[10:]
    fired = set()
    assert {h.id for h in hy.BROOKS_OPEN} == {f"{r}_5" for r in bo.RULES}
    for h in hy.BROOKS_OPEN:
        for d in days:
            sig = h.fn(d)
            if not sig:
                continue
            fired.add(h.id)
            if isinstance(sig, list):
                side, a, b, pa, pb = sig[0]
                assert side in (1, -1) and a <= b <= EXIT_SLOT and pa > 0 and pb > 0
                again = h.fn(_scramble_after(d, a + 1, rng))
                assert again and again[0][:2] == (side, a) and again[0][3] == pa, f"{h.id} {d.day} looked ahead"
            else:
                side, a, b = sig
                assert side in (1, -1) and 0 < a < b == EXIT_SLOT
                assert h.fn(_scramble_after(d, a, rng)) == sig, f"{h.id} {d.day} looked ahead"
    assert fired >= {"O1s_5", "O1f_5", "O2s_5", "O3s_5", "O3f_5", "O4s_5"}, fired


def test_opening_rules_find_nothing_on_random_walks(tmp_path):
    from trading_agent.storage import LocalFileStore
    files = LocalFileStore(tmp_path)
    res = rs.scan(_walk(500, 21), files, ["SPY"], log=lambda *_: None, only="O")
    assert res["results"] and all(r["variant"].startswith("O") for r in res["results"])
    assert not any(r["candidate"] for r in res["results"])
    assert max(abs(r["t"]) for r in res["results"]) < 4
