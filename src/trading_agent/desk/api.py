"""The trading desk's web server: one Lambda behind a Function URL.

It serves the desk's pages (``static/``) and a small JSON API. Everything except the sign-in
endpoints needs a desk session (``Authorization: Bearer <token>``). The API can only:

* read: the runner's saved state, Alpaca account / positions / open orders / quotes / bars, and
  today's desk orders, holds and pause switch;
* write: a desk order file (``signals/desk/``), the pause switch (``control/pause.json``) and the
  manual-override log, then nudge the live runner to look at the desk now.

It holds no trading call and no signing key. Orders are carried out only by the live runner, through
the risk gate and the hard guardrails, exactly like the agent's own trades.
"""

from __future__ import annotations

import base64
import json
import mimetypes
import os
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

from ..clock import ET, session_day
from ..review import discipline
from ..universe import UNIVERSE
from . import auth, live, orders

STATIC = Path(__file__).parent / "static"
MAX_BODY = 8_000
TIMEFRAMES = {  # chart timeframe -> how far back to load
    "1Min": timedelta(days=1), "5Min": timedelta(days=5), "15Min": timedelta(days=12),
    "1Hour": timedelta(days=40), "1Day": timedelta(days=400),
}
CSP = ("default-src 'self'; script-src 'self' https://accounts.google.com/gsi/client; "
       "frame-src https://accounts.google.com/gsi/; connect-src 'self' https://accounts.google.com/gsi/; "
       "style-src 'self' 'unsafe-inline' https://accounts.google.com/gsi/style; img-src 'self' data:; "
       "base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'")
SECURITY_HEADERS = {
    "Content-Security-Policy": CSP, "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
    "Strict-Transport-Security": "max-age=31536000", "Cross-Origin-Opener-Policy": "same-origin-allow-popups",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


class _Http(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


class TTLCache:
    def __init__(self):
        self.d: dict = {}

    def get(self, key, ttl: float, fn: Callable):
        hit = self.d.get(key)
        now = time.monotonic()
        if hit and now - hit[0] < ttl:
            return hit[1]
        val = fn()
        self.d[key] = (now, val)
        return val


class Desk:
    """``files``: the repo file store (S3 ``repo/``). ``runner``: has ``load()`` for the runner state.
    ``broker``: read-only Alpaca calls (or None). ``sessions``: auth.Sessions. ``config``: returns
    (client_id, allowed_emails). ``nudge``: asks the live runner to look at the desk now."""

    def __init__(self, *, files, runner, broker, sessions, keys, config: Callable[[], tuple[str, set]],
                 nudge: Callable[[], None] = lambda: None, user: str = "nil", clock=None):
        self.files, self.runner, self.broker = files, runner, broker
        self.sessions, self.keys, self.config, self.nudge = sessions, keys, config, nudge
        self.user = user
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self.cache = TTLCache()

    # ---- plumbing ------------------------------------------------------------------------------
    def handle(self, event: dict) -> dict:
        http = (event.get("requestContext") or {}).get("http") or {}
        method = (http.get("method") or event.get("httpMethod") or "GET").upper()
        path = event.get("rawPath") or event.get("path") or "/"
        query = event.get("queryStringParameters") or {}
        headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}
        try:
            if not path.startswith("/api/"):
                return self._static(method, path)
            body = self._body(event, method)
            if method == "GET" and path == "/api/config":
                return self._json(self._config())
            if path == "/api/session":
                if method == "POST":
                    return self._json(self._sign_in(body))
                if method == "DELETE":
                    tok = self._token(headers)
                    if tok:
                        self.sessions.end(tok)
                    return self._json({"ok": True})
            who = self._auth(headers)
            if method == "POST" and headers.get("x-desk") != "1":
                raise _Http(403, "missing desk header")
            return self._json(self._route(method, path, query, body, who))
        except _Http as e:
            return self._json({"error": str(e)}, e.status)
        except ValueError as e:
            return self._json({"error": str(e)}, 400)
        except Exception as e:  # never leak details
            print(f"desk error on {method} {path}: {type(e).__name__}: {e}")
            return self._json({"error": "something went wrong on the desk server"}, 500)

    @staticmethod
    def _body(event, method) -> dict:
        if method not in ("POST", "DELETE"):
            return {}
        raw = event.get("body") or ""
        if event.get("isBase64Encoded"):
            raw = base64.b64decode(raw).decode("utf-8", "replace")
        if len(raw) > MAX_BODY:
            raise _Http(413, "request too large")
        if not raw.strip():
            return {}
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            raise _Http(400, "request body is not JSON")
        if not isinstance(data, dict):
            raise _Http(400, "request body must be a JSON object")
        return data

    @staticmethod
    def _token(headers) -> str | None:
        h = headers.get("authorization") or ""
        return h[7:].strip() if h.lower().startswith("bearer ") else None

    def _auth(self, headers) -> str:
        s = self.sessions.check(self._token(headers))
        if s is None:
            raise _Http(401, "please sign in")
        return s.who

    @staticmethod
    def _json(data, status: int = 200) -> dict:
        return {"statusCode": status, "body": json.dumps(data, default=str),
                "headers": {"Content-Type": "application/json", "Cache-Control": "no-store", **SECURITY_HEADERS}}

    def _static(self, method, path) -> dict:
        if method not in ("GET", "HEAD"):
            raise _Http(405, "not allowed")
        name = {"/": "index.html", "/index.html": "index.html", "/sw.js": "sw.js",
                "/manifest.webmanifest": "manifest.webmanifest"}.get(path)
        if name is None and re.fullmatch(r"/static/[A-Za-z0-9_.-]+", path) and ".." not in path:
            name = path[len("/static/"):]
        f = STATIC / name if name else None
        if f is None or not f.is_file():
            return {"statusCode": 404, "body": "not found",
                    "headers": {"Content-Type": "text/plain", **SECURITY_HEADERS}}
        ctype = {"manifest.webmanifest": "application/manifest+json"}.get(name) or \
            mimetypes.guess_type(name)[0] or "application/octet-stream"
        data = f.read_bytes()
        text = ctype.startswith("text/") or ctype in ("application/javascript", "application/json",
                                                        "application/manifest+json", "image/svg+xml")
        cache = "no-cache" if name in ("index.html", "sw.js", "manifest.webmanifest") else "public, max-age=300"
        headers = {"Content-Type": ctype + ("; charset=utf-8" if text else ""), "Cache-Control": cache,
                   **SECURITY_HEADERS}
        if name == "sw.js":
            headers["Service-Worker-Allowed"] = "/"
        if text:
            return {"statusCode": 200, "body": data.decode(), "headers": headers}
        return {"statusCode": 200, "body": base64.b64encode(data).decode(), "isBase64Encoded": True,
                "headers": headers}

    # ---- sign-in -------------------------------------------------------------------------------
    def _config(self) -> dict:
        client_id, allowed = self.config()
        return {"client_id": client_id or "", "ready": bool(client_id and allowed), "paper": True}

    def _sign_in(self, body) -> dict:
        client_id, allowed = self.config()
        try:
            auth.verify_google_token(str(body.get("credential") or ""), client_id, allowed, self.keys)
        except auth.AuthError as e:
            raise _Http(403, str(e))
        token, s = self.sessions.create(self.user)
        return {"token": token, "who": s.who, "expires": s.expires}

    # ---- the API -------------------------------------------------------------------------------
    def _route(self, method, path, q, body, who):
        now = self.clock()
        day = session_day(now)
        if method == "GET":
            if path == "/api/live":
                return self.live_snapshot(now, day)
            if path == "/api/bars":
                return self.bars(q.get("symbol", ""), q.get("tf", "1Min"), now)
            if path == "/api/decisions":
                return {"decisions": live.decisions(self._state(), (q.get("symbol") or "").upper() or None,
                                                    _int(q.get("start"), 0), min(_int(q.get("limit"), 200), 500))}
            if path == "/api/trade":
                t = live.closed_trade(self._state(), _int(q.get("i"), -1))
                if t is None:
                    raise _Http(404, "no such trade today")
                return t
            if path == "/api/history":
                return self.history(q.get("day") or "")
            if path == "/api/reports":
                return {"days": self.report_days()}
            if path == "/api/report":
                return self.report(q.get("day") or "")
            if path == "/api/orders":
                return {"orders": self._orders(day)}
        if method == "POST":
            if path == "/api/orders":
                return self.place(body, now)
            m = re.fullmatch(r"/api/orders/([0-9]{6}-[0-9a-f]{6})/cancel", path)
            if m:
                try:
                    rec = orders.cancel(self.files, day, m.group(1), now)
                except KeyError as e:
                    raise _Http(404, str(e.args[0]))
                return {"order": _public(rec)}
            if path == "/api/hold":
                order = orders.parse({"kind": "hold", "symbol": body.get("symbol"), "on": body.get("on", True),
                                      "note": body.get("note")})
                return {"order": _public(orders.create(self.files, order, self.user, now))}
            if path == "/api/close":
                return self.place({"kind": "close", "symbol": body.get("symbol"), "note": body.get("note")}, now)
            if path == "/api/pause":
                paused = bool(body.get("paused"))
                reason = str(body.get("reason") or "")[:200]
                return {"pause": discipline.set_pause(self.files, paused, self.user, reason, now=now)}
        raise _Http(404, "no such endpoint")

    def _state(self):
        return self.runner.load()

    def _orders(self, day) -> list[dict]:
        return [_public(r) for r in orders.day_records(self.files, day)]

    def place(self, data: dict, now: datetime) -> dict:
        order = orders.parse(data)
        warn = ""
        agent = live.agent_view(self._state())
        if order["kind"] == "enter" and agent.get("ready"):
            if not agent["symbols"].get(order["symbol"], {}).get("desk_on"):
                warn = (f"Desk trading isn't switched on for {order['symbol']} yet, so the agent will refuse "
                        "this entry. Turning it on is a signed settings change on your laptop.")
            elif discipline.pause_state(self.files):
                warn = "New trades are paused, so this entry will be refused until you resume."
        rec = orders.create(self.files, order, self.user, now)
        try:
            self.nudge()
        except Exception as e:
            print(f"desk nudge failed: {type(e).__name__}")
        return {"order": _public(rec), "warning": warn}

    def history(self, day: str) -> dict:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
            raise _Http(400, "day must look like 2026-12-14")
        trades = json.loads(self.files.read(f"data/trades/{day}.json") or "[]")
        return {"day": day, "trades": trades, "orders": [_public(r) for r in orders.day_records(self.files, day)],
                "overrides": discipline.overrides(self.files, day)}

    def report_days(self, limit: int = 60) -> list[str]:
        """Days with an evening report (reports/<day>.md), newest first."""
        days = {m.group(1) for p in self.files.list("reports")
                if (m := re.fullmatch(r"reports/(\d{4}-\d{2}-\d{2})\.md", p))}
        return sorted(days, reverse=True)[:limit]

    def report(self, day: str) -> dict:
        """One evening report, the same text the email carries, so it doesn't depend on email."""
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
            raise _Http(400, "day must look like 2026-12-14")
        text = self.files.read(f"reports/{day}.md")
        if text is None:
            raise _Http(404, "no report for that day yet")
        sent = json.loads(self.files.read(f"reports/{day}.email.json") or "null")
        return {"day": day, "text": text, "email": sent}

    def bars(self, symbol: str, tf: str, now: datetime) -> dict:
        symbol = symbol.upper()
        if symbol not in UNIVERSE:
            raise _Http(400, "unknown symbol")
        if tf not in TIMEFRAMES:
            raise _Http(400, f"timeframe must be one of {', '.join(TIMEFRAMES)}")
        if self.broker is None:
            return {"symbol": symbol, "tf": tf, "bars": []}
        start = now - TIMEFRAMES[tf]
        if tf == "1Min":  # today's session from the pre-market, or the last session on a quiet day
            start = (now.astimezone(ET).replace(hour=4, minute=0, second=0, microsecond=0)
                     .astimezone(timezone.utc))
            if now < start + timedelta(minutes=5) or now.astimezone(ET).weekday() >= 5:
                start -= timedelta(days=3)
        ttl = 10 if tf in ("1Min", "5Min") else 60
        rows = self.cache.get(("bars", symbol, tf), ttl,
                              lambda: self.broker.bars([symbol], start, now, timeframe=tf))
        return {"symbol": symbol, "tf": tf, "bars": [
            {"t": int(b.ts.timestamp()), "o": b.open, "h": b.high, "l": b.low, "c": b.close, "v": b.volume}
            for b in rows]}

    def _market(self, key, ttl, fn, default):
        if self.broker is None:
            return default
        try:
            return self.cache.get(key, ttl, fn)
        except Exception as e:
            print(f"desk read {key} failed: {type(e).__name__}")
            return default

    def live_snapshot(self, now: datetime, day: str) -> dict:
        records = orders.day_records(self.files, day)
        held = {r["symbol"] for r in records if r["kind"] == "hold" and r["status"] == "active"}
        agent = live.agent_view(self._state(), held)
        b = self.broker
        account = self._market("account", 6, lambda: b.account_detail(), None)
        positions = self._market("positions", 6, lambda: b.positions_detail(), [])
        open_orders = self._market("open_orders", 15, lambda: b.open_orders(), [])
        quotes = self._market("snapshots", 2, lambda: live.quotes(b.snapshots(list(UNIVERSE))), {})
        clock = self._market("clock", 60, lambda: vars(b.clock()), None)
        return {
            "now": now.isoformat(), "day": day, "paper": True, "user": self.user,
            "clock": clock, "account": account, "positions": positions, "broker_orders": open_orders,
            "quotes": quotes, "agent": agent, "risk": live.risk_view(agent, account),
            "desk_orders": [_public(r) for r in records], "holds": sorted(held),
            "pause": discipline.pause_state(self.files),
        }


def _int(v, default: int) -> int:
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def _public(rec: dict) -> dict:
    return {k: v for k, v in rec.items() if k != "_path"}


# ---- AWS wiring -----------------------------------------------------------------------------------

class S3Runner:
    """The live runner's saved state, re-read only when its S3 ETag changes."""

    def __init__(self, bucket: str | None = None, key: str = "state/runner.pkl"):
        import boto3

        self.s3 = boto3.client("s3")
        self.bucket = bucket or os.environ["STATE_BUCKET"]
        self.key = key
        self._etag, self._state, self._checked = None, None, 0.0

    def load(self):
        if time.monotonic() - self._checked < 1.0:
            return self._state
        from ..live.state import _decode

        try:
            head = self.s3.head_object(Bucket=self.bucket, Key=self.key)
        except Exception:
            self._checked = time.monotonic()
            return self._state
        if head.get("ETag") != self._etag:
            obj = self.s3.get_object(Bucket=self.bucket, Key=self.key)
            self._state, self._etag = _decode(obj["Body"].read()), obj.get("ETag")
        self._checked = time.monotonic()
        return self._state


class S3Bytes:
    """Raw objects in the state bucket (for desk sessions)."""

    def __init__(self, bucket: str | None = None):
        import boto3

        self.s3 = boto3.client("s3")
        self.bucket = bucket or os.environ["STATE_BUCKET"]

    def get(self, key):
        try:
            return self.s3.get_object(Bucket=self.bucket, Key=key)["Body"].read()
        except self.s3.exceptions.NoSuchKey:
            return None

    def put(self, key, data):
        self.s3.put_object(Bucket=self.bucket, Key=key, Body=data, ServerSideEncryption="AES256")

    def delete(self, key):
        self.s3.delete_object(Bucket=self.bucket, Key=key)


class ReadOnlyBroker:
    """Only Alpaca's read calls reach the desk; anything else is an AttributeError."""

    READS = ("clock", "account_detail", "positions_detail", "open_orders", "snapshots", "bars")

    def __init__(self, broker):
        self._broker = broker

    def __getattr__(self, name):
        if name in ReadOnlyBroker.READS:
            return getattr(self._broker, name)
        raise AttributeError(f"the desk cannot use {name}")


def lambda_nudge(function_name: str | None) -> Callable[[], None]:
    def nudge():
        if not function_name:
            return
        import boto3

        boto3.client("lambda").invoke(FunctionName=function_name, InvocationType="Event",
                                      Payload=json.dumps({"source": "desk", "sent": datetime.now(timezone.utc).isoformat()}).encode())
    return nudge
