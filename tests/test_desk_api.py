"""Trading desk web API: sign-in required, reads the runner state, writes only desk order files and
the pause switch, and can never trade by itself."""

import json
from datetime import datetime, timedelta, timezone

import pytest

from trading_agent.desk import api, auth
from trading_agent.desk import orders as desk
from trading_agent.models import Bar

from test_desk_auth import DictStore
from test_desk_orders import OPEN, _manual_on, _session

NOW = OPEN + timedelta(minutes=120)


class Reads:
    def __init__(self):
        self.calls = []

    def account_detail(self):
        self.calls.append("account")
        return {"equity": 100_050.0, "cash": 100_050.0, "buying_power": 400_000.0}

    def positions_detail(self):
        return [{"symbol": "SPY", "qty": 10}]

    def open_orders(self):
        return []

    def snapshots(self, symbols):
        return {s: {"latestTrade": {"p": 101.0, "t": NOW.isoformat()}, "prevDailyBar": {"c": 100.0},
                    "dailyBar": {"o": 100.5, "h": 102, "l": 99.5, "c": 101.0, "v": 5}} for s in symbols}

    def clock(self):
        return type("C", (), {"is_open": True})()

    def bars(self, symbols, start, end, timeframe="1Min"):
        self.calls.append(("bars", timeframe, start))
        return [Bar(OPEN + timedelta(minutes=i), symbols[0], 100, 101, 99, 100.5, 10) for i in range(3)]

    def submit_entry(self, *a, **k):  # must never be reachable through the desk
        raise AssertionError("the desk tried to trade")


@pytest.fixture(scope="module")
def ran(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("desk_api")
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("PARAMS_SIGNING_KEY", "test-only-signing-key-0123456789")
        files, broker, store, _ = _session(tmp, _manual_on(), {}, until=120)
    return files, store


def _desk(ran, nudges=None, config=("cid", {"nil@example.com"})):
    files, store = ran
    return api.Desk(files=files, runner=store, broker=api.ReadOnlyBroker(Reads()), sessions=auth.Sessions(DictStore()),
                    keys=None, config=lambda: config, nudge=(lambda: nudges.append(1)) if nudges is not None else (lambda: None),
                    clock=lambda: NOW)


def _ev(method, path, body=None, token=None, query=None, desk_header=True):
    h = {}
    if token:
        h["Authorization"] = f"Bearer {token}"
    if desk_header:
        h["X-Desk"] = "1"
    return {"rawPath": path, "requestContext": {"http": {"method": method}}, "headers": h,
            "queryStringParameters": query or {}, "body": json.dumps(body) if body is not None else None}


def _sign_in(d, monkeypatch):
    monkeypatch.setattr(auth, "verify_google_token", lambda tok, cid, allowed, keys, now=None: "nil@example.com")
    r = d.handle(_ev("POST", "/api/session", {"credential": "x.y.z"}))
    assert r["statusCode"] == 200
    return json.loads(r["body"])["token"]


def _j(r):
    return json.loads(r["body"])


def test_pages_are_served_with_strict_headers(ran):
    d = _desk(ran)
    r = d.handle(_ev("GET", "/"))
    assert r["statusCode"] == 200 and "<html" in r["body"].lower()
    assert "default-src 'self'" in r["headers"]["Content-Security-Policy"]
    assert "frame-ancestors 'none'" in r["headers"]["Content-Security-Policy"]
    for path in ("/static/../api.py", "/static/x/../../api.py", "/etc/passwd", "/static/nope.js"):
        assert d.handle(_ev("GET", path))["statusCode"] == 404
    assert d.handle(_ev("GET", "/manifest.webmanifest"))["statusCode"] == 200
    assert d.handle(_ev("GET", "/sw.js"))["statusCode"] == 200
    cfg = _j(d.handle(_ev("GET", "/api/config")))
    assert cfg == {"client_id": "cid", "ready": True, "paper": True}
    assert _j(_desk(ran, config=("", set())).handle(_ev("GET", "/api/config")))["ready"] is False


def test_everything_else_needs_a_session(ran, monkeypatch):
    d = _desk(ran)
    for m, p in (("GET", "/api/live"), ("GET", "/api/bars"), ("POST", "/api/orders"), ("POST", "/api/pause")):
        assert d.handle(_ev(m, p))["statusCode"] == 401
        assert d.handle(_ev(m, p, token="made-up-token-made-up-token"))["statusCode"] == 401
    assert d.handle(_ev("POST", "/api/session", {"credential": "bad"}))["statusCode"] == 403  # real check
    tok = _sign_in(d, monkeypatch)
    assert d.handle(_ev("POST", "/api/pause", {"paused": True}, token=tok, desk_header=False))["statusCode"] == 403
    assert d.handle(_ev("DELETE", "/api/session", token=tok))["statusCode"] == 200
    assert d.handle(_ev("GET", "/api/live", token=tok))["statusCode"] == 401


def test_live_snapshot_shows_the_agent_and_the_account(ran, monkeypatch):
    d = _desk(ran)
    tok = _sign_in(d, monkeypatch)
    live = _j(d.handle(_ev("GET", "/api/live", token=tok)))
    assert live["paper"] is True and live["account"]["equity"] == 100_050.0
    agent = live["agent"]
    assert agent["ready"] and agent["day"] == "2026-06-04"
    assert agent["symbols"]["SPY"]["desk_on"] and not agent["symbols"]["XLE"]["desk_on"]
    assert agent["guard"]["daily_limit_usd"] == pytest.approx(1000, rel=0.01)
    assert agent["limits"]["risk_per_trade_usd"] <= 150
    assert live["risk"]["daily_limit_usd"] > 0 and live["quotes"]["SPY"]["change_pct"] == 0.01
    assert isinstance(agent["decisions"], list)
    dec = _j(d.handle(_ev("GET", "/api/decisions", token=tok, query={"symbol": "spy", "limit": "5"})))
    assert len(dec["decisions"]) <= 5 and all(x["s"] == "SPY" for x in dec["decisions"])
    assert d.handle(_ev("GET", "/api/trade", token=tok, query={"i": "9999"}))["statusCode"] == 404


def test_orders_are_recorded_and_the_runner_is_nudged(ran, monkeypatch):
    nudges = []
    d = _desk(ran, nudges)
    tok = _sign_in(d, monkeypatch)
    r = _j(d.handle(_ev("POST", "/api/orders", {"kind": "enter", "symbol": "SPY", "side": "buy",
                                                "trigger": "above", "price": 500, "stop": 495}, token=tok)))
    assert r["order"]["status"] == "working" and r["order"]["who"] == "nil" and r["warning"] == ""
    assert nudges == [1]
    r2 = _j(d.handle(_ev("POST", "/api/orders", {"kind": "enter", "symbol": "XLE", "side": "sell"}, token=tok)))
    assert "isn't switched on for XLE" in r2["warning"]
    bad = d.handle(_ev("POST", "/api/orders", {"kind": "enter", "symbol": "TSLA", "side": "buy"}, token=tok))
    assert bad["statusCode"] == 400 and "not one of the ETFs" in _j(bad)["error"]
    extra = d.handle(_ev("POST", "/api/orders", {"kind": "close", "symbol": "SPY", "risk": 9999}, token=tok))
    assert extra["statusCode"] == 400
    oid = r["order"]["id"]
    c = _j(d.handle(_ev("POST", f"/api/orders/{oid}/cancel", token=tok)))
    assert c["order"]["status"] == "cancelled"
    assert d.handle(_ev("POST", f"/api/orders/{oid}/cancel", token=tok))["statusCode"] == 400
    assert d.handle(_ev("POST", "/api/orders/000000-abcdef/cancel", token=tok))["statusCode"] == 404
    h = _j(d.handle(_ev("POST", "/api/hold", {"symbol": "QQQ", "on": True}, token=tok)))
    assert h["order"]["status"] == "active"
    assert _j(d.handle(_ev("POST", "/api/close", {"symbol": "QQQ"}, token=tok)))["order"]["kind"] == "close"
    files, _ = ran
    kinds = sorted(x["kind"] for x in desk.day_records(files, "2026-06-04") if x["created"] >= NOW.isoformat())
    assert kinds == ["close", "enter", "enter", "hold"]
    live = _j(d.handle(_ev("GET", "/api/live", token=tok)))
    assert live["holds"] == ["QQQ"]
    p = _j(d.handle(_ev("POST", "/api/pause", {"paused": True, "reason": "lunch"}, token=tok)))
    assert p["pause"]["paused"] is True
    r3 = _j(d.handle(_ev("POST", "/api/orders", {"kind": "enter", "symbol": "SPY", "side": "buy"}, token=tok)))
    assert "paused" in r3["warning"]
    d.handle(_ev("POST", "/api/pause", {"paused": False}, token=tok))
    assert _j(d.handle(_ev("GET", "/api/live", token=tok)))["pause"] is None


def test_bars_and_body_limits(ran, monkeypatch):
    d = _desk(ran)
    tok = _sign_in(d, monkeypatch)
    b = _j(d.handle(_ev("GET", "/api/bars", token=tok, query={"symbol": "gld", "tf": "5Min"})))
    assert b["symbol"] == "GLD" and len(b["bars"]) == 3 and set(b["bars"][0]) == {"t", "o", "h", "l", "c", "v"}
    assert d.handle(_ev("GET", "/api/bars", token=tok, query={"symbol": "GLD", "tf": "2Min"}))["statusCode"] == 400
    assert d.handle(_ev("GET", "/api/bars", token=tok, query={"symbol": "BTC"}))["statusCode"] == 400
    big = _ev("POST", "/api/orders", token=tok)
    big["body"] = "x" * 9000
    assert d.handle(big)["statusCode"] == 413
    assert d.handle(_ev("GET", "/api/history", token=tok, query={"day": "../x"}))["statusCode"] == 400
    assert _j(d.handle(_ev("GET", "/api/history", token=tok, query={"day": "2026-06-04"})))["day"] == "2026-06-04"


def test_errors_do_not_leak(ran, monkeypatch):
    d = _desk(ran)
    tok = _sign_in(d, monkeypatch)

    def boom():
        raise RuntimeError("secret detail")
    d.runner = type("R", (), {"load": staticmethod(boom)})()
    r = d.handle(_ev("GET", "/api/live", token=tok))
    assert r["statusCode"] == 500 and "secret" not in r["body"]


def test_the_desk_broker_is_read_only():
    ro = api.ReadOnlyBroker(Reads())
    assert ro.account_detail()["equity"] > 0
    for name in ("submit_entry", "close_position", "cancel", "replace_stop", "_broker_anything"):
        with pytest.raises(AttributeError):
            getattr(ro, name)


def test_evening_reports_can_be_read_on_the_desk(ran, monkeypatch):
    """Nil, Dec 16: "Yep to trading desk" — each evening report is on the desk, not only in email."""
    files, _ = ran
    files.write("reports/2026-12-14.md", "# Report Dec 14\n- SPY long: -$27\n")
    files.write("reports/2026-12-15.md", "# Report Dec 15\n**Net:** -$10\n")
    files.write("reports/2026-12-15.email.json", json.dumps({"sent": True, "at": "2026-12-15T21:32:00+00:00"}))
    files.write("reports/notes.txt", "not a report")
    d = _desk(ran)
    assert d.handle(_ev("GET", "/api/reports"))["statusCode"] == 401  # needs a session
    tok = _sign_in(d, monkeypatch)
    days = _j(d.handle(_ev("GET", "/api/reports", token=tok)))["days"]
    assert days[:2] == ["2026-12-15", "2026-12-14"] and "notes" not in " ".join(days)
    r = _j(d.handle(_ev("GET", "/api/report", token=tok, query={"day": "2026-12-15"})))
    assert r["text"].startswith("# Report Dec 15") and r["email"]["sent"] is True
    assert _j(d.handle(_ev("GET", "/api/report", token=tok, query={"day": "2026-12-14"})))["email"] is None
    assert d.handle(_ev("GET", "/api/report", token=tok, query={"day": "../../x"}))["statusCode"] == 400
    assert d.handle(_ev("GET", "/api/report", token=tok, query={"day": "2020-01-01"}))["statusCode"] == 404
