"""End-to-end run on past data: invariants, replay of sample sessions, performance write-up."""

import json
from dataclasses import replace
from datetime import date

from trading_agent import history as H
from trading_agent import history_run as R
from trading_agent import params as P
from trading_agent.backtest import synthetic
from trading_agent.backtest.simulator import run_backtest
from trading_agent.storage import LocalFileStore
from trading_agent.universe import UNIVERSE

from test_history import _Broker


def test_invariants_hold_on_a_normal_run_and_catch_violations():
    bars = synthetic.generate(list(UNIVERSE), date(2025, 11, 3), 30, seed=5)
    params = P.default_params()
    res = run_backtest(bars, params)
    assert res.trades and R.invariants(res, params) == []
    t = res.trades[0]
    bad = replace(t, initial_risk_usd=params["account"]["risk_per_trade_usd"] * 3)
    overnight = replace(t, exit_ts="2099-01-02T15:00:00+00:00")
    res.trades[:2] = [bad, overnight]
    found = " ".join(R.invariants(res, params))
    assert "risk" in found and "overnight" in found


def test_sample_sessions_replay_identically():
    bars = synthetic.generate(list(UNIVERSE), date(2025, 11, 3), 35, seed=6)
    out = R.replay_sample(bars, P.default_params(), n_days=3, warmup=20, seed=1)
    assert out["sessions"] == 3 and out["identical"] == 3 and out["mismatches"] == []


def test_run_waits_for_history_then_writes_results_once(tmp_path):
    files = LocalFileStore(tmp_path)
    syms = list(UNIVERSE)
    bars = synthetic.generate(syms, date(2025, 10, 1), 70, seed=7)
    broker = _Broker(bars)
    first = R.run(files, broker, today=date(2026, 1, 10), first_year=2025, budget_s=60,
                  random_runs=3, sample_days=2, backfill_budget_s=0.0)
    assert first["status"] == "loading history"
    done = R.run(files, broker, today=date(2026, 1, 10), first_year=2025, budget_s=120,
                 random_runs=3, sample_days=2)
    assert done["status"] == "written", done
    md = files.read(done["markdown"])
    assert "placeholder" in md and "Replay check" in md and "Random entries" in md and "Invariants" in md
    data = json.loads(files.read(done["json"]))
    assert data["invariants"] == [] and data["replay"]["identical"] == 2
    assert set(data["random_entry"]) == {"equity_index", "sectors", "commodities"}
    n = len(broker.calls)
    again = R.run(files, broker, today=date(2026, 1, 10), first_year=2025, budget_s=60, random_runs=3, sample_days=2)
    assert again["status"] == "already written"
    # once tonight's results are written, the rest of the run loads 1-minute bars for the scalp tests
    assert again["minute_bars"]["remaining"] == 0
    assert {c[0][0] for c in broker.calls[n:] if c[3] == "1Min"} == set(H.MINUTE_SYMBOLS)
    assert files.read(H.path("SPY", 2025, "1min")) and files.read(H.path("SPY", 2025))


def test_run_resumes_across_short_runs_and_says_where_it_is(tmp_path):
    """On AWS one run has 15 minutes, so the work is split into steps saved as it goes: each run
    picks up where the last stopped, and the progress file always says which step it is on."""
    files = LocalFileStore(tmp_path)
    syms = list(UNIVERSE)
    bars = synthetic.generate(syms, date(2025, 10, 1), 70, seed=7)
    broker = _Broker(bars)
    kw = dict(today=date(2026, 1, 10), first_year=2025, random_runs=4, sample_days=3)
    outs = [R.run(files, broker, budget_s=0.0, **kw) for _ in range(40)]
    statuses = [o["status"] for o in outs]
    assert "in progress" in statuses, statuses
    assert statuses[-1] in ("written", "already written"), statuses
    status = json.loads(files.read(R.STATUS_PATH))
    assert status["step"] == "finished"
    data = json.loads(files.read(R.RESULTS_DIR + "/history-2026-01-10.json"))
    assert data["replay"]["sessions"] == 3 and data["replay"]["identical"] == 3
    assert all(b["runs"] >= 4 for b in data["random_entry"].values())


def test_current_year_downloads_once_a_day(tmp_path):
    files = LocalFileStore(tmp_path)
    bars = synthetic.generate(["SPY"], date(2025, 12, 1), 40, seed=3)
    broker = _Broker(bars)
    H.backfill(broker, files, ["SPY"], 2025, 2026, today=date(2026, 1, 10))
    n = len(broker.calls)
    out = H.backfill(broker, files, ["SPY"], 2025, 2026, today=date(2026, 1, 10))
    assert len(broker.calls) == n and out["remaining"] == []
    H.backfill(broker, files, ["SPY"], 2025, 2026, today=date(2026, 1, 11))
    assert len(broker.calls) == n + 1


def test_each_year_is_also_run_as_a_fresh_account(tmp_path):
    """The 10% drawdown halt stops the whole-period run for good, as it would live, so each year is
    also replayed as a fresh $100,000 account; otherwise one bad early year hides all the rest."""
    files = LocalFileStore(tmp_path)
    syms = list(UNIVERSE)
    bars = synthetic.generate(syms, date(2025, 10, 1), 70, seed=7)
    broker = _Broker(bars)
    kw = dict(today=date(2026, 1, 10), first_year=2025, random_runs=3, sample_days=2, budget_s=600)
    out = R.run(files, broker, **kw)
    while out["status"] not in ("written",):
        out = R.run(files, broker, **kw)
    data = json.loads(files.read(out["json"]))
    fy = data["fresh_years"]
    assert set(fy) == {"2025", "2026"} and all("net" in v and "spy_buy_and_hold" in v for v in fy.values())
    assert "fresh $100,000 account" in files.read(out["markdown"])
    # an older results file without this part is redone, not kept
    assert R.run(files, broker, **kw)["status"] == "already written"
