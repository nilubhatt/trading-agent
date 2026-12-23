"""Overnight hold vault code: judges only the window, logs the id before any result, refuses a second run after a
result; the prep module runs NOSELL and the 2024 dry run on design years."""

import json
from datetime import date
from pathlib import Path

import pytest

from trading_agent.models import Bar
from trading_agent.research import overnight_vault as ov
from trading_agent.research import overnight_vaultprep_test as op
from trading_agent.research.chop_test import vol_shock_walk
from trading_agent.research.vault import VaultLocked, read_log
from trading_agent.storage import LocalFileStore

ROOT = Path(__file__).resolve().parents[1]
SYMS = ["SPY", "QQQ", "IWM"]


def test_window_and_verdict_fields():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    bars = vol_shock_walk(SYMS, date(2001, 1, 2), 420, seed=9)
    days = sorted({b.ts.date().isoformat() for b in bars})
    r = ov.evaluate(bars, base, days[300], days[-1])
    assert r["window"][0] >= days[300] and r["verdict"] in ("held up", "unclear", "failed")
    assert set(r["versions"]) == set(ov.VERSIONS) and "Verdict for MAIN" in ov.report(r, "x")


def test_logs_before_result_and_refuses_a_second_run(tmp_path, monkeypatch):
    files = LocalFileStore(str(tmp_path))
    seen = []
    monkeypatch.setattr(ov, "evaluate", lambda bars, base, s, e: seen.append(read_log(files)) or {
        "verdict": "failed", "versions": {"base": {"trades": 0, "alone": {"net": 0.0}}}})
    ov.run([], files, {})
    assert seen[0][-1]["candidate"] == ov.LEAD and seen[0][-1]["status"] == "started"
    with pytest.raises(VaultLocked):
        ov.run([], files, {})


def test_prep_module_on_design_years():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    shifted = [Bar(b.ts.replace(year=b.ts.year + 21), b.symbol, b.open, b.high, b.low, b.close, b.volume)
               for b in vol_shock_walk(SYMS, date(2001, 1, 2), 900, seed=3)]
    shifted = [b for b in shifted if b.ts.date().isoformat() < "2025-01-01"]
    r = op.run(shifted, base)
    assert r["dry_run"]["match"] is True
    assert op.trial_lines(r, "x").count("\n") == 2 and "Dry run" in op.report(r, "x")
