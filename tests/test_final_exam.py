"""The one vault run: logs each lead before computing, refuses a second run, and only reads
sessions from the vault start."""

import pytest
from datetime import timedelta
from test_brooks_rules import _walk

from trading_agent.research import final_exam as fe
from trading_agent.research.vault import VaultLocked, read_log


def _vault_bars(n, seed):
    bars = _walk(n, seed)  # starts 2016-01-04; move into late 2024 / 2025
    shift = timedelta(days=(2024 - 2016) * 365 + 300)
    return [b.__class__(b.ts + shift, *[getattr(b, k) for k in ("symbol", "open", "high", "low", "close", "volume")]) for b in bars]


def test_one_run_only_and_vault_days_only(tmp_path):
    from trading_agent.storage import LocalFileStore
    files = LocalFileStore(tmp_path)
    bars = _vault_bars(160, 9)
    res = fe.run(bars, files, ["O2f_5|SPY"], runs=10)
    r = res[0]
    assert r["first_day"] >= "2025-01-01" and r["trades"] > 0
    assert set(r["checks"]) == {"made_money", "random"}
    log = read_log(files)
    assert [x["status"] for x in log] == ["started", "result"]
    with pytest.raises(VaultLocked):
        fe.run(bars, files, ["O2f_5|SPY"], runs=10)
    assert "One-time vault run" in fe.report(res, "2026-12-16")


def test_started_entry_blocks_a_rerun_after_a_crash(tmp_path):
    from trading_agent.storage import LocalFileStore
    from trading_agent.research.vault import log_runs
    files = LocalFileStore(tmp_path)
    log_runs(files, [{"candidate": "O2f_5|SPY", "status": "started"}])
    with pytest.raises(VaultLocked):
        fe.run(_vault_bars(40, 3), files, ["O2f_5|SPY"], runs=5)
