"""Shadow lane: new rule rows run about two weeks without orders; promotion is never automatic;
a live row whose trades fall well below what testing promised is pulled back to shadow."""

import json
from datetime import date

from trading_agent import params as P
from trading_agent import rulebook, shadow
from trading_agent.backtest import synthetic
from trading_agent.storage import LocalFileStore
from trading_agent.universe import GROUPS


def _rb_with(params, row):
    rb = rulebook.default_rulebook(params)
    rb["version"] = 1
    rb["groups"]["sectors"]["rows"].insert(0, row)
    rulebook.validate(rb, params)
    return rb


def test_cusum_fires_on_a_real_losing_run_not_on_noise():
    assert not shadow.cusum([30, -80, 120, -90, 60, -70, 140, -100], mean=10, sd=100)["triggered"]
    assert shadow.cusum([-100] * 12, mean=20, sd=90)["triggered"]


def test_promotion_report_counts_sessions_and_never_promotes():
    params = P.default_params()
    row = {"id": "quiet-half", "status": "shadow", "when": [], "size_mult": 0.5, "added": "2025-12-01"}
    rb = _rb_with(params, row)
    bars = synthetic.generate(list(GROUPS["sectors"]), date(2025, 11, 3), 45, seed=3)
    st = shadow.promotion_status(rb, params, "sectors", "quiet-half", bars, since_day="2025-12-01")
    assert st["sessions"] >= 10 and "trades" in st and "needs your signature" in st["note"]
    assert st["eligible"] in (True, False)
    assert rb["groups"]["sectors"]["rows"][0]["status"] == "shadow"


def test_a_live_row_that_keeps_losing_is_pulled_back_to_shadow(tmp_path, monkeypatch):
    monkeypatch.setenv("PARAMS_SIGNING_KEY", "test-only-signing-key-0123456789")
    files = LocalFileStore(tmp_path)
    params = P.default_params()
    row = {"id": "trend-only", "status": "paper", "when": [], "promoted": "2026-01-05",
           "expected": {"mean": 25.0, "sd": 90.0, "trades": 300}}
    rb = _rb_with(params, row)
    rulebook.write_signed(files, rb, params, "nil", "promote trend-only")
    for i in range(6):
        trades = [{"symbol": "XLK", "net_pnl": -105.0, "entry_ts": f"2026-01-{6 + i:02d}T15:00:00+00:00"},
                  {"symbol": "XLF", "net_pnl": -98.0, "entry_ts": f"2026-01-{6 + i:02d}T16:00:00+00:00"}]
        files.write(f"data/trades/2026-01-{6 + i:02d}.json", json.dumps(trades), "t")
    out = shadow.check_live_rows(files, params, "2026-01-11")
    assert [d["row"] for d in out] == ["trend-only"]
    live, note = rulebook.read_verified(files, params)
    assert "ALERT" not in note
    r = live["groups"]["sectors"]["rows"][0]
    assert r["status"] == "shadow" and r["demoted"] == "2026-01-11" and live["version"] == 2
    assert shadow.check_live_rows(files, params, "2026-01-12") == []  # nothing left to demote
