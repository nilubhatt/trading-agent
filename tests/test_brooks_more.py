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
    assert fired >= {"Q20s_5", "Q20f_5", "Q20h_5", "Q20t_5", "Q70s_5", "Q71s_5", "Q50s_5", "Q50f_5", "Q75s_5", "Q75r_5",
                     "Q30s_5", "Q60s_5", "Q60f_5", "Q90s_5", "Q90f_5", "Q61s_5", "Q61f_5", "Q53s_5", "Q53f_5",
                     "Q65s_5", "Q65f_5"}, fired


def test_round_two_family_groups_every_exit_of_a_rule():
    fam = ladder.family("Q20h_5")
    assert set(fam) == {"Q20s_5", "Q20f_5", "Q20h_5", "Q20t_5"}
    assert "B9af_60" in ladder.family("B9as_60") and not any(v.startswith("Q") for v in ladder.family("B9as_60"))


def test_round_two_rules_find_nothing_on_random_walks(tmp_path):
    from trading_agent.storage import LocalFileStore
    files = LocalFileStore(tmp_path)
    res = rs.scan(_walk(500, 23), files, ["SPY"], log=lambda *_: None, only="Q")
    assert res["results"] and all(r["variant"].startswith("Q") for r in res["results"])
    assert not any(r["candidate"] for r in res["results"])


def test_trail_only_moves_the_stop_with_swings_confirmed_by_closed_bars():
    rng = random.Random(8)
    days = _days(n=200, seed=13)[25:]
    h = next(x for x in hy.BROOKS_MORE if x.id == "Q20t_5")
    checked = 0
    for d in days:
        sig = h.fn(d)
        if not sig:
            continue
        side, a, b, pa, pb = sig[0]
        if b >= EXIT_SLOT - 1:
            continue
        # scrambling everything after the exit bar can't change the exit
        again = h.fn(_scramble_after(d, b + 1, rng))
        assert again and again[0][2] == b and again[0][4] == pb, d.day
        checked += 1
    assert checked > 10


def test_equal_trades_give_no_t_value():
    from trading_agent.research.scan import _stats
    x = 14.80000000000001
    assert _stats([x, 14.8])["t"] == 0.0
    assert abs(_stats([10.0, 12.0, 11.0])["t"]) > 5


def test_full_form_exits_stay_inside_the_traded_range():
    """Reviewers' find (Dec 16): a fill already past its own protective stop was booked at the stop,
    a price the bar never traded (a sure win on random walks). Every entry and exit price must be one
    the market could have given, within a cent or two of the bar's range."""
    days = _days(n=400, seed=21)[25:]
    seen = 0
    for h in hy.BROOKS_MORE:
        if not h.id.startswith(("Q60f", "Q60r", "Q61f", "Q53f", "Q65f", "Q50f", "Q90f", "Q20f")):
            continue
        for d in days:
            for side, a, x, entry, px in h.fn(d) or []:
                seen += 1
                assert d.l[a] - 0.02 <= entry <= d.h[a] + 0.02, (h.id, d.day)
                if x < EXIT_SLOT:
                    assert d.l[x] - 0.02 <= px <= d.h[x] + 0.02, (h.id, d.day, side, entry, px)
    assert seen > 50
