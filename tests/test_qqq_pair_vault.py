"""QQQ pair vault code: judges only the window, logs the id before any result, refuses a second run after a
result, and the dry-run module works on a seen year."""

import json
from datetime import date
from pathlib import Path

import pytest

from trading_agent.models import Bar
from trading_agent.research import qqq_pair_vault as qv
from trading_agent.research import qqq_pair_vaultcheck_test as qc
from trading_agent.research.chop_test import vol_shock_walk
from trading_agent.research.vault import VaultLocked, read_log
from trading_agent.storage import LocalFileStore

ROOT = Path(__file__).resolve().parents[1]


def _bars(start, n):
    b = vol_shock_walk(["QQQ", "SPY"], start, n, seed=9)
    return b


def test_window_and_verdict_fields():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    bars = _bars(date(2001, 1, 2), 220)
    days = sorted({b.ts.date().isoformat() for b in bars})
    r = qv.evaluate(bars, base, days[120], days[-1])
    assert r["window"][0] >= days[120] and r["verdict"] in ("held up", "unclear", "failed")
    assert all(y >= days[120][:4] for y in r["as_tested"]["by_year"])
    assert "Verdict" in qv.report(r, "x")


def test_logs_before_result_and_refuses_a_second_run(tmp_path, monkeypatch):
    files = LocalFileStore(str(tmp_path))
    seen = []
    monkeypatch.setattr(qv, "evaluate", lambda bars, base, s, e: seen.append(read_log(files)) or {
        "verdict": "failed", "as_tested": {"trades": 0, "net": 0.0, "random": {"beat": None}}})
    qv.run([], files, {})
    assert seen[0][-1] == {**seen[0][-1], "candidate": "QQP|QQQ", "status": "started"}
    with pytest.raises(VaultLocked):
        qv.run([], files, {})


def test_dry_run_module_on_a_seen_year(monkeypatch):
    base = json.loads((ROOT / "config" / "params.json").read_text())
    shifted = [Bar(b.ts.replace(year=b.ts.year + 22), b.symbol, b.open, b.high, b.low, b.close, b.volume)
               for b in _bars(date(2001, 10, 1), 140)]   # 2023-10 .. 2024
    shifted = [b for b in shifted if b.ts.date().isoformat() < "2025-01-01"]
    r = qc.run(shifted, base)
    assert "design_path_2024_net" in r and "dry run on 2024" in qc.report(r, "x") and qc.trial_lines(r, "x") == ""


def test_gap_split_runs_and_restores_the_engine():
    import trading_agent.engine as E
    import trading_agent.sizing as S
    from trading_agent.research import qqq_pair_gap_test as gp
    before = (E.Engine._news_block, E.MAX_COST_SHARE, S.ENTRY_SLIP_ATR, S.ENTRY_SLIP_MIN_USD)
    base = json.loads((ROOT / "config" / "params.json").read_text())
    r = gp.run(vol_shock_walk(["QQQ"], date(2001, 1, 2), 150, seed=9), base)
    assert len(r["live"]) == 6 and len(r["research"]) == 2
    assert (E.Engine._news_block, E.MAX_COST_SHARE, S.ENTRY_SLIP_ATR, S.ENTRY_SLIP_MIN_USD) == before
    assert "why the live version" in gp.report(r, "x") and gp.trial_lines(r, "x") == ""
