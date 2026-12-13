import json
from datetime import datetime, timedelta, timezone

from trading_agent import params
from trading_agent.backtest import data
from trading_agent.models import Bar
from trading_agent.report import daily
from trading_agent.review import discipline
from trading_agent.storage import LocalFileStore

DAY = "2026-06-16"


def _trade(sym, day, hhmm_in, hhmm_out, pnl, qty=10, side="long", risk=100.0, exit_price=None):
    return {"symbol": sym, "side": side, "qty": qty, "entry_ts": f"{day}T{hhmm_in}:00+00:00",
            "entry_price": 100.0, "exit_ts": f"{day}T{hhmm_out}:00+00:00",
            "exit_price": exit_price if exit_price is not None else 100.0 + pnl / qty,
            "strategy": "orb_placeholder", "entry_reason": "t", "exit_reason": "trailing stop",
            "gross_pnl": pnl + 1, "fees": 0.0, "spread_cost": 1.0, "net_pnl": pnl, "initial_risk_usd": risk, "tags": {}}


def _write(files, day, trades):
    files.write(f"data/trades/{day}.json", json.dumps(trades))


def _history(files, n=5, trades_per_day=2, pnl=20.0):
    days = [f"2026-06-{8 + i:02d}" for i in range(n)]
    for d in days:
        _write(files, d, [_trade("SPY", d, "15:00", "15:30", pnl) for _ in range(trades_per_day)])
    return days


def _bars(day, sym, start_utc="14:30", n=120, rng=0.10, spike_at=None, after_high=None):
    t0 = datetime.fromisoformat(f"{day}T{start_utc}:00+00:00")
    out = []
    for i in range(n):
        ts = t0 + timedelta(minutes=i)
        hi, lo = 100 + rng / 2, 100 - rng / 2
        if spike_at is not None and i == spike_at:
            hi, lo = 101.0, 99.0
        if after_high is not None and i >= after_high[0]:
            hi = after_high[1]
        out.append(Bar(ts, sym, 100.0, hi, lo, 100.0, 1000))
    return out


def test_revenge_sizing_flags_bigger_trades_after_a_losing_day(tmp_path):
    files = LocalFileStore(tmp_path)
    days = _history(files, n=5)
    _write(files, days[-1], [_trade("SPY", days[-1], "15:00", "15:30", -150.0)])  # losing day before
    _write(files, DAY, [_trade("SPY", DAY, "15:00", "15:30", 10.0, risk=180.0) for _ in range(5)])
    a = discipline.audit_day(files, DAY)
    assert a["revenge_sizing"]["flag"]
    assert "revenge_sizing" in a["flags"]


def test_no_revenge_flag_without_history(tmp_path):
    files = LocalFileStore(tmp_path)
    _write(files, DAY, [_trade("SPY", DAY, "15:00", "15:30", 10.0, risk=500.0)])
    a = discipline.audit_day(files, DAY)
    assert not a["revenge_sizing"]["flag"]
    assert "not enough history" in a["revenge_sizing"]["status"]


def test_strong_morning_then_many_afternoon_trades_is_flagged(tmp_path):
    files = LocalFileStore(tmp_path)
    # history: normal days with 1 afternoon trade (18:00 UTC = 1-2 PM ET in June)
    for i in range(5):
        d = f"2026-06-{8 + i:02d}"
        _write(files, d, [_trade("SPY", d, "14:00", "14:30", 20.0), _trade("SPY", d, "18:00", "18:30", 5.0)])
    am = [_trade("SPY", DAY, "14:00", "14:30", 150.0), _trade("QQQ", DAY, "14:10", "14:40", 120.0)]
    pm = [_trade("SPY", DAY, f"{17 + i}:00", f"{17 + i}:30", -30.0) for i in range(4)]
    _write(files, DAY, am + pm)
    m = discipline.audit_day(files, DAY)["strong_morning"]
    assert m["strong_morning"] and m["flag"]
    assert m["afternoon_trades"] == 4 and m["afternoon_net"] == -120.0


def test_spike_entries_are_counted_separately(tmp_path):
    files = LocalFileStore(tmp_path)
    files.write(f"data/bars/1min/{DAY}.csv", data.bars_to_csv(_bars(DAY, "XLE", spike_at=40)))
    # entry at 15:11 -> last completed bar is 15:10 = index 40 (the spike)
    _write(files, DAY, [_trade("XLE", DAY, "15:11", "15:40", -60.0), _trade("XLE", DAY, "15:50", "16:00", 30.0)])
    s = discipline.audit_day(files, DAY)["spike_entries"]
    assert s["today"]["spike_entries"] == 1 and s["today"]["spike_net"] == -60.0
    assert s["window"]["normal_trades"] == 1


def test_cutting_winners_measures_the_run_after_exit(tmp_path):
    files = LocalFileStore(tmp_path)
    files.write(f"data/bars/1min/{DAY}.csv", data.bars_to_csv(_bars(DAY, "QQQ", after_high=(70, 103.0))))
    # winner exits at 100.5 at 15:20; later the high reaches 103 -> $25 more on 10 shares
    _write(files, DAY, [_trade("QQQ", DAY, "15:00", "15:20", 4.0, exit_price=100.5)])
    w = discipline.audit_day(files, DAY)["cutting_winners"]
    assert w["winners"] == 1 and w["further_run_after_exit"] == 25.0 and w["flag"]


def test_pause_and_overrides_are_logged_and_compared(tmp_path):
    files = LocalFileStore(tmp_path)
    now = datetime(2026, 6, 16, 16, 0, tzinfo=timezone.utc)
    discipline.set_pause(files, True, "nil", "nervous about CPI", now=now)
    assert discipline.pause_state(files)["who"] == "nil"
    discipline.set_pause(files, False, "nil", now=now + timedelta(minutes=30))
    assert discipline.pause_state(files) is None
    files.write(f"data/bars/1min/{DAY}.csv", data.bars_to_csv(_bars(DAY, "SPY")))
    _write(files, DAY, [])
    a = discipline.audit_day(files, DAY, params.default_params())
    o = a["overrides"]
    assert [x["kind"] for x in o["actions"]] == ["pause", "resume"]
    assert "system_replay_net" in o and o["actual_net"] == 0
    assert "overrides" in a["flags"]


def test_a_broken_pause_file_does_not_pause(tmp_path):
    files = LocalFileStore(tmp_path)
    files.write(discipline.PAUSE_PATH, "{not json")
    assert discipline.pause_state(files) is None


def _facts(n_trades, sym="GLD"):
    return {"trades": {f"2026-06-1{i % 6}#{i}": {"symbol": sym} for i in range(n_trades)}, "metrics": {}}


def _prop(path, value, scope, trades=None, keys=("bt.group.commodities.net_pnl",)):
    return {"path": path, "scope": scope, "proposed_value_json": json.dumps(value),
            "evidence": {"metrics": [{"key": k, "value": 0} for k in keys], "trades": trades or []}}


def _outcome(files, day, path, old, new):
    files.write(f"review/outcomes/{day}.json", json.dumps(
        {"day": day, "results": [{"path": path, "status": "accepted", "old": old, "new": new}]}))


def test_gate_holds_changes_with_thin_live_evidence(tmp_path):
    files = LocalFileStore(tmp_path)
    _history(files, n=6)
    why = discipline.gate(files, DAY, _prop("groups.commodities.exits.trail_atr_mult", 3.0, "commodities"),
                          _facts(5), params.default_params())
    assert why and "5 of 20 live trades" in why


def test_gate_lets_a_well_supported_change_through(tmp_path):
    files = LocalFileStore(tmp_path)
    _history(files, n=6)
    assert discipline.gate(files, DAY, _prop("groups.commodities.exits.trail_atr_mult", 3.0, "commodities"),
                           _facts(25), params.default_params()) is None


def test_gate_enforces_a_cooldown_per_scope(tmp_path):
    files = LocalFileStore(tmp_path)
    days = _history(files, n=6)
    _outcome(files, days[-2], "groups.commodities.exits.trail_atr_mult", 2.5, 2.8)
    why = discipline.gate(files, DAY, _prop("groups.commodities.exits.trail_atr_mult", 3.0, "commodities"),
                          _facts(25), params.default_params())
    assert why and "sessions since last commodities change" in why
    # a different group is not on cooldown
    assert discipline.gate(files, DAY, _prop("groups.sectors.exits.trail_atr_mult", 3.0, "sectors",
                                             keys=("bt.group.sectors.net_pnl",)),
                           _facts(25, "XLK"), params.default_params()) is None


def test_gate_holds_evidence_from_today_only(tmp_path):
    files = LocalFileStore(tmp_path)
    _history(files, n=6)
    p = _prop("groups.commodities.exits.trail_atr_mult", 3.0, "commodities",
              trades=[f"{DAY}#1", f"{DAY}#2"], keys=("live.1d.group.commodities.net_pnl",))
    why = discipline.gate(files, DAY, p, _facts(25), params.default_params())
    assert why and "all from today" in why


def test_gate_holds_a_third_same_direction_change(tmp_path):
    files = LocalFileStore(tmp_path)
    days = [f"2026-05-{d:02d}" for d in range(4, 30)] + [f"2026-06-{d:02d}" for d in range(1, 16)]
    for d in days:
        _write(files, d, [])
    path = "groups.commodities.exits.trail_atr_mult"
    _outcome(files, "2026-05-10", path, 2.0, 2.2)
    _outcome(files, "2026-05-20", path, 2.2, 2.4)
    p = params.with_change(params.default_params(), path, 2.4)
    why = discipline.gate(files, DAY, _prop(path, 2.6, "commodities"), _facts(25), p)
    assert why and "3 changes in a row" in why
    # going the other way is not drift
    assert discipline.gate(files, DAY, _prop(path, 2.3, "commodities"), _facts(25), p) is None


def test_report_has_a_discipline_section(tmp_path):
    files = LocalFileStore(tmp_path)
    _write(files, DAY, [_trade("SPY", DAY, "15:00", "15:30", 40.0)])
    discipline.audit_day(files, DAY)
    files.write(f"review/outcomes/{DAY}.json", json.dumps({"day": DAY, "results": [], "status": "x",
                "discipline_holds": [{"path": "p.q", "proposed": "1", "reason": "only 3 of 20 live trades behind it"}]}))
    text = daily.build(files, DAY)["text"]
    assert "Discipline:" in text and "Held back: p.q" in text and "Manual actions today: none." in text


def test_the_gate_never_changes_settings_or_guardrails(tmp_path):
    files = LocalFileStore(tmp_path)
    p = params.default_params()
    before = json.dumps(p, sort_keys=True)
    discipline.gate(files, DAY, _prop("groups.commodities.exits.trail_atr_mult", 3.0, "commodities"), _facts(0), p)
    assert json.dumps(p, sort_keys=True) == before
