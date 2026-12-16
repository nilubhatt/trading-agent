"""Full checks for stage-1 leads (research/ladder.py): runs on design years, refuses the vault,
and a rule on a random walk does not pass."""

import pytest
from test_brooks_rules import _walk

from trading_agent.research import ladder as rl


def test_family_groups_forms_and_timeframes():
    f = rl.family("B9as_60")
    assert {"B9as_5", "B9as_15", "B9as_60", "B9af_5", "B9af_60"} <= set(f)
    assert not any(v.startswith("B9b") for v in f)
    assert set(rl.family("O2f_5")) == {"O2s_5", "O2f_5"}
    assert len(rl.family("S3_10t")) == 9 and all(v.startswith("S3_") for v in rl.family("S3_10t"))


def test_ladder_on_a_random_walk_fails_and_reports(tmp_path):
    from trading_agent.storage import LocalFileStore
    files = LocalFileStore(tmp_path)
    bars = _walk(260, 31)
    res = rl.check(bars, files, ["B4s_60|SPY", "O2f_5|SPY"], runs=40)
    assert len(res) == 2
    for r in res:
        assert r["trades"] > 20 and set(r["checks"]) == {"walk_forward", "random", "deflated_sharpe", "pbo", "no_edge_on_random_walk"}
        assert not r["passed"]
        assert r["expected_50_trades"] is None or len(r["expected_50_trades"]["win_rate"]) == 3
    md = rl.report(res, "2026-12-14")
    assert "B4s_60|SPY" in md and "Beat random" in md


def test_ladder_refuses_vault_days(tmp_path):
    from datetime import timedelta
    from trading_agent.storage import LocalFileStore
    bars = _walk(30, 2)
    late = [b.__class__(b.ts + timedelta(days=3650), *[getattr(b, k) for k in ("symbol", "open", "high", "low", "close", "volume")]) for b in bars]
    with pytest.raises(Exception):
        rl.check(late, LocalFileStore(tmp_path), ["B4s_60|SPY"], runs=5)


def test_wide_pbo_spans_every_tried_version_on_every_etf(tmp_path):
    """Nil Dec 16 "Compare all versions": with "|wide", PBO compares every version of the rule that
    the trial log shows was tried, on every ETF loaded, not only the lead's forms on its own ETF."""
    import json
    from trading_agent.research.scan import TRIALS
    from trading_agent.storage import LocalFileStore
    files = LocalFileStore(tmp_path)
    spy = _walk(120, 5)
    qqq = [b.__class__(b.ts, "QQQ", *[getattr(b, k) for k in ("open", "high", "low", "close", "volume")]) for b in _walk(120, 6)]
    tried = ["O2s_5|SPY", "O2f_5|SPY", "O2s_5|QQQ", "O2f_5|QQQ"]
    files.write(TRIALS, "\n".join(json.dumps({"key": k, "stage": 1, "n": 50}) for k in tried) + "\n", "trials")
    narrow, wide = rl.check(spy + qqq, files, ["O2f_5|SPY", "O2f_5|SPY|wide"], runs=5)
    assert set(narrow["family"]) == {"O2s_5", "O2f_5"}
    assert set(wide["family"]) == set(tried)
    assert wide["trades"] == narrow["trades"] and wide["pbo"] is not None


def test_random_walk_gate_flags_a_cheat_and_clears_the_fixed_climax_rule():
    from types import SimpleNamespace

    from trading_agent.research import hypotheses as hy
    from trading_agent.research.days import EXIT_SLOT
    from trading_agent.research.ladder import RANDOM_WALK_T_MAX, random_walk_t

    def cheat(d):   # peeks at the close: must look like an edge, and the gate must catch it
        side = 1 if d.c[EXIT_SLOT - 1] > d.o[1] else -1
        return side, 1, EXIT_SLOT
    t, _ = random_walk_t(SimpleNamespace(fn=cheat), "SPY", n_days=300)
    assert t >= RANDOM_WALK_T_MAX
    q60 = next(x for v, x, skip in hy.variants() if v == "Q60f_5" and not skip)
    t, _ = random_walk_t(q60, "SPY", n_days=600)
    assert t < RANDOM_WALK_T_MAX, t
