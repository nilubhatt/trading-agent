"""TradingView webhook: receive alerts safely and queue them for the live runner.

TradingView sends an alert as an HTTPS POST whose body is the alert's message. It cannot add
headers, so the shared secret travels in the JSON as ``passphrase``. The webhook only checks and
records; it never talks to the broker. The minute runner picks queued alerts up and passes each
through ``Engine.external_signal`` and the risk gate, exactly like a coded strategy's signal.

Message format (the JSON to paste into the TradingView alert):

    {"passphrase": "<your secret>", "symbol": "{{ticker}}", "action": "buy",
     "stop": 598.50, "id": "{{timenow}}", "note": "breakout"}

* ``symbol``: one of the ETFs we trade; an exchange prefix such as ``AMEX:SPY`` is accepted.
* ``action``: ``buy`` (open long), ``sell`` (open short), ``exit`` (close the position that
  TradingView alerts opened). Also accepted: long, short, close, flat.
* ``stop`` (optional): initial stop price. Without it the stop is 1.5 ATR away (tunable).
* ``id`` (optional): repeats of the same id are ignored. ``note`` (optional): up to 200 chars.
* Any quantity in the alert is ignored: the engine sizes every trade for the ETF's risk budget.

Every request, accepted or not, is written to ``signals/tradingview/<day>/`` (never the
passphrase), and the runner adds what happened to each queued alert.
"""

from __future__ import annotations

import hmac
import json
import re
import uuid
from datetime import datetime, timedelta, timezone

from .clock import et_time, session_day
from .universe import UNIVERSE

STRATEGY = "tradingview"
MAX_BODY_BYTES = 4096
MAX_AGE = timedelta(minutes=3)  # an alert older than this when the runner sees it is dropped
# Addresses TradingView sends webhooks from (TradingView's help page, "About webhooks").
TRADINGVIEW_IPS = ("52.89.214.238", "34.212.75.30", "54.218.53.128", "52.32.178.7")
ACTIONS = {"buy": "long", "long": "long", "sell": "short", "short": "short",
           "exit": "exit", "close": "exit", "flat": "exit"}
_ID = re.compile(r"^[A-Za-z0-9 _:.\-T+]{1,64}$")


def folder(day: str) -> str:
    return f"signals/tradingview/{day}"


def parse_alert(body: str) -> dict:
    """Check the shape of an alert. Raises ValueError with a plain reason."""
    try:
        data = json.loads(body)
    except (TypeError, ValueError):
        raise ValueError("message is not JSON")
    if not isinstance(data, dict):
        raise ValueError("message must be a JSON object")
    extra = set(data) - {"passphrase", "symbol", "ticker", "action", "stop", "id", "note", "qty", "price"}
    if extra:
        raise ValueError(f"unknown fields {sorted(extra)}")
    raw = str(data.get("symbol") or data.get("ticker") or "").strip().upper()
    symbol = raw.split(":")[-1]
    if symbol not in UNIVERSE:
        raise ValueError(f"'{raw}' is not one of the ETFs we trade ({', '.join(UNIVERSE)})")
    action = ACTIONS.get(str(data.get("action", "")).strip().lower())
    if action is None:
        raise ValueError("action must be buy, sell or exit")
    stop = data.get("stop")
    if stop not in (None, ""):
        try:
            stop = float(stop)
        except (TypeError, ValueError):
            raise ValueError("stop must be a number")
        if not stop > 0:
            raise ValueError("stop must be above zero")
    else:
        stop = None
    aid = str(data.get("id", "")).strip()
    if aid and not _ID.match(aid):
        raise ValueError("id may hold only letters, digits and - _ : . + and be up to 64 long")
    note = str(data.get("note", ""))[:200]
    return {"symbol": symbol, "action": action, "stop": stop, "id": aid, "note": note}


def handle_request(event: dict, files, secret: str | None, allowed_ips: tuple[str, ...] | None,
                   now: datetime | None = None) -> dict:
    """Lambda function URL event -> HTTP response. Records every request."""
    now = now or datetime.now(timezone.utc)
    day = session_day(now)
    http = (event.get("requestContext") or {}).get("http") or {}
    ip = http.get("sourceIp", "")
    rid = f"{now.strftime('%H%M%S%f')}-{uuid.uuid4().hex[:6]}"
    record = {"received": now.isoformat(), "ip": ip, "status": "rejected"}

    def done(code: int, status: str, reason: str = "") -> dict:
        record.update(status=status, reason=reason)
        files.write(f"{folder(day)}/{rid}.json", json.dumps(record, indent=1) + "\n", f"TradingView alert {rid}")
        return {"statusCode": code, "headers": {"content-type": "application/json"},
                "body": json.dumps({"status": status, "reason": reason})}

    if not secret or len(secret) < 16:
        return done(503, "rejected", "webhook secret is not set up")
    if http.get("method", "POST") != "POST":
        return done(405, "rejected", "POST only")
    if http.get("path", "/tradingview") != "/tradingview":
        return done(404, "rejected", "unknown path")
    if allowed_ips and ip not in allowed_ips:
        return done(403, "rejected", "not from a TradingView address")
    body = event.get("body") or ""
    if event.get("isBase64Encoded"):
        import base64
        try:
            body = base64.b64decode(body).decode("utf-8")
        except Exception:
            return done(400, "rejected", "unreadable body")
    if len(body.encode("utf-8")) > MAX_BODY_BYTES:
        return done(413, "rejected", "message too long")
    try:
        given = json.loads(body).get("passphrase", "") if body.strip().startswith("{") else ""
    except ValueError:
        given = ""
    if not hmac.compare_digest(str(given).encode(), secret.encode()):
        return done(401, "rejected", "wrong or missing passphrase")
    try:
        alert = parse_alert(body)
    except ValueError as e:
        return done(400, "rejected", str(e))
    record.update(alert)
    if alert["id"] and any(r.get("id") == alert["id"] and r.get("status") != "rejected"
                           for r in day_records(files, day)):
        return done(200, "duplicate", "same id already received today")
    t = et_time(now)
    if datetime.fromisoformat(day).weekday() >= 5 or (t.hour, t.minute) < (9, 30) or t.hour >= 16:
        return done(200, "rejected", "outside market hours")
    return done(200, "queued")


def day_records(files, day: str) -> list[dict]:
    out = []
    for path in files.list(folder(day)):
        if path.endswith(".json"):
            text = files.read(path)
            if text:
                out.append({**json.loads(text), "_path": path})
    return sorted(out, key=lambda r: r["_path"])


def queued(files, day: str) -> list[dict]:
    return [r for r in day_records(files, day) if r.get("status") == "queued"]


def mark(files, record: dict, status: str, reason: str, now: datetime | None = None) -> None:
    path = record["_path"]
    out = {k: v for k, v in record.items() if k != "_path"}
    out.update(status=status, reason=reason, handled=(now or datetime.now(timezone.utc)).isoformat())
    files.write(path, json.dumps(out, indent=1) + "\n", f"TradingView alert {status}")


def summary(files, day: str) -> list[str]:
    """One line per alert for the journal."""
    lines = []
    for r in day_records(files, day):
        what = f"{r.get('action', '?')} {r.get('symbol', '?')}" if r.get("symbol") else "(unreadable)"
        lines.append(f"{r['received'][11:16]} UTC {what}: {r.get('status')}"
                     + (f" ({r.get('reason')})" if r.get("reason") else ""))
    return lines
