"""Brooks round-2 setups (research/brooks_more.py): no look-ahead, sane trades, nothing on random walks."""

import random

from test_brooks_rules import _days, _scramble_after, _walk

from trading_agent.research import brooks_more as bm
from trading_agent.research import hypotheses as hy
from trading_agent.research import ladder
from trading_agent.research import scan as rs
from trading_agent.research.days import EXIT_SLOT


def test_round_two_rules_do_not_look_ahead_and_fire():
    rng = random.Random(5)
    days = _days(n=200, seed=13)[25:]
    assert {h.id for h in hy.BROOKS_MORE} == {f"{r}_5" for r in bm.RULES}
    fired = set()
    for h in hy.BROOKS_MORE:
        for d in days:
            sig = h.fn(d)
            if not sig:
                continue
            fired.add(h.id)
            if isinstance(sig, list):
                assert len(sig) == 1
                side, a, b, pa, pb = sig[0]
                assert side in (1, -1) and a <= b <= EXIT_SLOT and pa > 0 and pb > 0
                again = h.fn(_scramble_after(d, a + 1, rng))
                assert again and again[0][:2] == (side, a) and again[0][3] == pa, f"{h.id} {d.day} looked ahead"
            else:
                side, a, b = sig
                assert side in (1, -1) and 0 < a < b == EXIT_SLOT
                assert h.fn(_scramble_after(d, a, rng)) == sig, f"{h.id} {d.day} looked ahead"
    assert fired >= {"Q20s_5", "Q20f_5", "Q20h_5", "Q50s_5", "Q50f_5", "Q75s_5", "Q75r_5"}, fired


def test_round_two_family_groups_every_exit_of_a_rule():
    fam = ladder.family("Q20h_5")
    assert set(fam) == {"Q20s_5", "Q20f_5", "Q20h_5"}
    assert "B9af_60" in ladder.family("B9as_60") and not any(v.startswith("Q") for v in ladder.family("B9as_60"))


def test_round_two_rules_find_nothing_on_random_walks(tmp_path):
    from trading_agent.storage import LocalFileStore
    files = LocalFileStore(tmp_path)
    res = rs.scan(_walk(500, 23), files, ["SPY"], log=lambda *_: None, only="Q")
    assert res["results"] and all(r["variant"].startswith("Q") for r in res["results"])
    assert not any(r["candidate"] for r in res["results"])
