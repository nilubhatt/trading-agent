import json
from datetime import date, datetime, timedelta, timezone

import pytest

from trading_agent import params, signing, tradingview
from trading_agent.backtest.synthetic import generate
from trading_agent.live.runner import end_of_day, tick
from trading_agent.live.state import LocalStateStore
from trading_agent.storage import LocalFileStore
from trading_agent.universe import UNIVERSE

from test_review_and_runner import FakeBroker

SECRET = "tv-test-secret-0123456789"
TV_IP = tradingview.TRADINGVIEW_IPS[0]
NOON = datetime(2026, 6, 4, 16, 0, tzinfo=timezone.utc)  # 12:00 ET


def _event(body, ip=TV_IP, path="/tradingview", method="POST"):
    return {"requestContext": {"http": {"method": method, "path": path, "sourceIp": ip}},
            "body": body if isinstance(body, str) else json.dumps(body), "isBase64Encoded": False}


def _alert(**kw):
    return {"passphrase": SECRET, "symbol": "AMEX:SPY", "action": "buy", **kw}


def _call(files, body, **kw):
    now = kw.pop("now", NOON)
    allowed = kw.pop("allowed", tradingview.TRADINGVIEW_IPS)
    res = tradingview.handle_request(_event(body, **kw), files, SECRET, allowed, now=now)
    return res["statusCode"], json.loads(res["body"])


def test_webhook_checks_sender_secret_and_symbol_and_logs_everything(tmp_path):
    files = LocalFileStore(tmp_path)
    assert _call(files, _alert(passphrase="nope"))[0] == 401
    assert _call(files, _alert(), ip="203.0.113.9")[0] == 403
    assert _call(files, _alert(symbol="TSLA"))[0] == 400
    assert _call(files, _alert(action="buy_everything"))[0] == 400
    assert _call(files, "not json")[0] == 401
    assert _call(files, _alert(), path="/other")[0] == 404
    assert _call(files, _alert(extra=1))[0] == 400
    assert _call(files, _alert(id="a1"))[1]["status"] == "queued"
    assert _call(files, _alert(id="a1"))[1]["status"] == "duplicate"
    assert _call(files, _alert(), now=NOON.replace(hour=22))[1]["status"] == "rejected"  # 18:00 ET
    recs = tradingview.day_records(files, "2026-06-04")
    assert len(recs) == 10
    assert all("passphrase" not in r and SECRET not in json.dumps(r) for r in recs)
    assert [r["symbol"] for r in tradingview.queued(files, "2026-06-04")] == ["SPY"]


def test_webhook_refuses_everything_without_a_proper_secret(tmp_path):
    files = LocalFileStore(tmp_path)
    res = tradingview.handle_request(_event(_alert()), files, None, None, now=NOON)
    assert res["statusCode"] == 503


def test_review_cannot_switch_tradingview_on():
    assert not any(p.endswith("strategies.tradingview.enabled") for p in params.allowed_paths())
    with pytest.raises((KeyError, ValueError)):
        params.with_change(params.default_params(), "groups.equity_index.strategies.tradingview.enabled", True)
    p = params.enable_by_human(params.default_params(), "groups.equity_index.strategies.tradingview", True, "nil", "2026-06-01")
    assert "tradingview" in params.resolve(p, "SPY")["strategies"]
    assert "tradingview" not in params.resolve(p, "XLE")["strategies"]


def _session(tmp_path, p, alerts):
    """Run a day minute by minute; alerts: {minute_after_open: alert dict}."""
    files = LocalFileStore(tmp_path)
    signing.write_signed(files, p, "test", "tv test")
    bars = generate(UNIVERSE, date(2026, 6, 1), 4, bar_minutes=1, seed=11)
    open_utc = datetime(2026, 6, 4, 13, 30, tzinfo=timezone.utc)
    broker = FakeBroker(bars, open_utc + timedelta(minutes=1))
    store = LocalStateStore(tmp_path / ".state/runner.pkl")
    for m in range(1, 391):
        broker.now = open_utc + timedelta(minutes=m)
        if m in alerts:
            _call(files, alerts[m], now=broker.now)
        tick(broker, store, files)
    return files, broker, end_of_day(broker, store, files, prepare_review=False)


def _tv_on_orb_off():
    p = params.default_params()
    for g in ("equity_index", "sectors", "commodities"):
        p = params.enable_by_human(p, f"groups.{g}.strategies.orb_placeholder", False, "test", "2026-06-01")
    p = params.enable_by_human(p, "groups.equity_index.strategies.tradingview", True, "nil", "2026-06-01")
    # These tests are about routing alerts; the synthetic midday is quieter than the sit-out
    # filter allows, so a person turns the filter off here. test_sit_out.py covers the filter.
    for g in ("equity_index", "sectors", "commodities"):
        p["groups"][g]["sit_out"]["enabled"] = False
    return p


def test_alerts_trade_only_through_the_engine_and_risk_gate(tmp_path):
    alerts = {
        150: _alert(id="e1", note="test long"),                                  # 12:00 ET: trades
        151: _alert(symbol="XLE", id="e2"),                                      # not turned on for sectors
        152: _alert(symbol="QQQ", action="sell", stop=1.0, id="e3"),             # stop on the wrong side
        200: _alert(action="exit", id="e4"),                                     # closes the SPY trade
        380: _alert(symbol="IWM", id="e5"),                                      # 15:50 ET: too late
    }
    files, broker, res = _session(tmp_path, _tv_on_orb_off(), alerts)
    by_id = {r["id"]: r for r in tradingview.day_records(files, "2026-06-04")}
    assert by_id["e1"]["status"] == "sent", by_id["e1"]
    assert by_id["e2"]["status"] == "refused" and "not turned on" in by_id["e2"]["reason"]
    assert by_id["e3"]["status"] == "refused" and "wrong side" in by_id["e3"]["reason"]
    assert by_id["e4"]["status"] == "sent"
    assert by_id["e5"]["status"] == "refused"
    trades = json.loads(files.read("data/trades/2026-06-04.json"))
    assert len(trades) == 1 and trades[0]["strategy"] == "tradingview" and trades[0]["symbol"] == "SPY"
    assert trades[0]["initial_risk_usd"] <= 105  # sized by the engine, not by the alert
    assert "## TradingView alerts" in files.read("knowledge-base/journal/2026-06-04.md")


def test_alerts_do_nothing_until_a_person_turns_them_on(tmp_path):
    files, broker, res = _session(tmp_path, params.default_params(), {150: _alert(id="x1")})
    rec = tradingview.day_records(files, "2026-06-04")[0]
    assert rec["status"] == "refused"
    assert not any(t["strategy"] == "tradingview" for t in json.loads(files.read("data/trades/2026-06-04.json")))
