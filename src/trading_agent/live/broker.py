"""Broker adapters for live (paper) trading.

``AlpacaPaperBroker`` talks to Alpaca's REST API with the standard library only. It is
locked to the paper endpoint: it refuses to start if pointed anywhere else, so a real-money
account cannot be traded by mistake (paper keys also do not work on the live endpoint).

Each entry is sent as a one-triggers-other order: a market order plus a protective stop
held *at the broker*. If our code stops running, every open position still has its stop.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Protocol

from ..guardrails import ALPACA_PAPER_URL
from ..models import Bar, Side

ALPACA_DATA_URL = "https://data.alpaca.markets"


@dataclass
class Clock:
    is_open: bool
    timestamp: datetime
    next_open: datetime
    next_close: datetime


@dataclass
class Account:
    equity: float
    last_equity: float  # equity at the previous close
    trading_blocked: bool


@dataclass
class OrderStatus:
    id: str
    status: str  # new, accepted, filled, partially_filled, canceled, rejected, expired, ...
    filled_qty: int
    filled_avg_price: float | None
    filled_at: datetime | None
    stop_leg_id: str | None = None
    replaced_by: str | None = None  # Alpaca gives a replaced order a new id; this is it


class Broker(Protocol):
    def clock(self) -> Clock: ...
    def account(self) -> Account: ...
    def positions(self) -> dict[str, int]: ...  # symbol -> signed qty
    def submit_entry(self, symbol: str, side: Side, qty: int, stop_price: float, client_id: str) -> str: ...

    def order_id_by_client_id(self, client_id: str) -> str | None: ...
    def submit_market(self, symbol: str, side: str, qty: int, client_id: str, time_in_force: str = "day") -> str: ...
    def order(self, order_id: str) -> OrderStatus: ...
    def replace_stop(self, stop_order_id: str, stop_price: float) -> str: ...  # returns the new id
    def open_order_ids(self, symbol: str) -> list[str]: ...
    def cancel(self, order_id: str) -> None: ...
    def close_position(self, symbol: str) -> str: ...
    def bars(self, symbols: list[str], start: datetime, end: datetime, timeframe: str = "1Min") -> list[Bar]: ...
    def news(self, symbols: list[str], start: datetime) -> list[dict]: ...
    def latest_prices(self, symbols: list[str]) -> dict[str, float]: ...


def _ts(s: str | None) -> datetime | None:
    if not s:
        return None
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


class AlpacaPaperBroker:
    def __init__(self, key_id: str | None = None, secret: str | None = None,
                 base_url: str = ALPACA_PAPER_URL, data_feed: str | None = None):
        if base_url.rstrip("/") != ALPACA_PAPER_URL:
            raise RuntimeError("Refusing to start: only Alpaca paper trading is allowed.")
        self.base = ALPACA_PAPER_URL
        self.key_id = key_id or os.environ["ALPACA_KEY_ID"]
        self.secret = secret or os.environ["ALPACA_SECRET_KEY"]
        # "sip" = full consolidated feed (needs Alpaca Algo Trader Plus); "iex" = free, IEX only.
        feed = (data_feed or os.environ.get("ALPACA_DATA_FEED") or "sip").strip().lower()
        if feed not in ("sip", "iex"):
            raise RuntimeError(f"Unknown Alpaca data feed {feed!r}; use 'sip' or 'iex'.")
        self.feed = feed

    # -- http ----------------------------------------------------------------------------------
    def _req(self, method: str, url: str, body: dict | None = None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method=method, headers={
            "APCA-API-KEY-ID": self.key_id,
            "APCA-API-SECRET-KEY": self.secret,
            "Content-Type": "application/json",
        })
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                raw = r.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"Alpaca {method} {url} -> {e.code}: {e.read()[:300]!r}") from e

    def _api(self, method: str, path: str, body: dict | None = None):
        return self._req(method, f"{self.base}{path}", body)

    # -- account -------------------------------------------------------------------------------
    def clock(self) -> Clock:
        c = self._api("GET", "/v2/clock")
        return Clock(c["is_open"], _ts(c["timestamp"]), _ts(c["next_open"]), _ts(c["next_close"]))

    def account(self) -> Account:
        a = self._api("GET", "/v2/account")
        return Account(float(a["equity"]), float(a["last_equity"]), bool(a.get("trading_blocked")))

    def positions(self) -> dict[str, int]:
        return {p["symbol"]: int(float(p["qty"])) for p in self._api("GET", "/v2/positions")}

    # -- orders --------------------------------------------------------------------------------
    def submit_entry(self, symbol: str, side: Side, qty: int, stop_price: float, client_id: str) -> str:
        o = self._api("POST", "/v2/orders", {
            "symbol": symbol, "qty": str(qty),
            "side": "buy" if side is Side.LONG else "sell",
            "type": "market", "time_in_force": "day",
            "order_class": "oto", "stop_loss": {"stop_price": f"{stop_price:.2f}"},
            "client_order_id": client_id,
        })
        return o["id"]

    def submit_market(self, symbol: str, side: str, qty: int, client_id: str, time_in_force: str = "day") -> str:
        """A plain market order with no stop: only the overnight hold uses it (its buy at 15:55, and its sale
        at the opening auction with time_in_force "opg")."""
        if side not in ("buy", "sell") or time_in_force not in ("day", "opg") or qty <= 0:
            raise ValueError(f"bad market order: {side} {qty} {symbol} ({time_in_force})")
        o = self._api("POST", "/v2/orders", {"symbol": symbol, "qty": str(qty), "side": side, "type": "market",
                                             "time_in_force": time_in_force, "client_order_id": client_id})
        return o["id"]

    def order(self, order_id: str) -> OrderStatus:
        o = self._api("GET", f"/v2/orders/{order_id}?nested=true")
        legs = o.get("legs") or []
        return OrderStatus(
            id=o["id"], status=o["status"], filled_qty=int(float(o.get("filled_qty") or 0)),
            filled_avg_price=float(o["filled_avg_price"]) if o.get("filled_avg_price") else None,
            filled_at=_ts(o.get("filled_at")),
            stop_leg_id=legs[0]["id"] if legs else None,
            replaced_by=o.get("replaced_by"),
        )

    def order_id_by_client_id(self, client_id: str) -> str | None:
        """The order sent earlier with this client id (Alpaca: GET /v2/orders:by_client_order_id), or None."""
        from urllib.parse import quote
        try:
            o = self._api("GET", f"/v2/orders:by_client_order_id?client_order_id={quote(client_id)}") or {}
        except Exception:  # noqa: BLE001  not found or not reachable
            return None
        return o.get("id")

    def replace_stop(self, stop_order_id: str, stop_price: float) -> str:
        """Move a stop. Alpaca replaces the order and gives the new one a new id, which is returned:
        the old id is dead from then on (amending or cancelling it fails)."""
        o = self._api("PATCH", f"/v2/orders/{stop_order_id}", {"stop_price": f"{stop_price:.2f}"}) or {}
        return o.get("id") or stop_order_id

    def open_order_ids(self, symbol: str) -> list[str]:
        """Ids of every open order for one symbol, stop legs included (they hold the shares)."""
        q = urllib.parse.urlencode({"status": "open", "symbols": symbol, "nested": "false", "limit": "100"})
        return [o["id"] for o in self._api("GET", f"/v2/orders?{q}") or [] if o.get("symbol") == symbol]

    def cancel(self, order_id: str) -> None:
        try:
            self._api("DELETE", f"/v2/orders/{order_id}")
        except RuntimeError as e:
            if "422" not in str(e):  # already filled or cancelled
                raise

    def close_position(self, symbol: str) -> str:
        o = self._api("DELETE", f"/v2/positions/{symbol}")
        return o["id"]

    # -- market data ---------------------------------------------------------------------------
    def bars(self, symbols: list[str], start: datetime, end: datetime, timeframe: str = "1Min",
             adjustment: str = "raw") -> list[Bar]:
        out: list[Bar] = []
        token = None
        while True:
            q = {"symbols": ",".join(symbols), "timeframe": timeframe, "start": start.isoformat(),
                 "end": end.isoformat(), "feed": self.feed, "limit": "10000", "adjustment": adjustment}
            if token:
                q["page_token"] = token
            r = self._req("GET", f"{ALPACA_DATA_URL}/v2/stocks/bars?{urllib.parse.urlencode(q)}")
            for sym, rows in (r.get("bars") or {}).items():
                for b in rows:
                    out.append(Bar(_ts(b["t"]), sym, b["o"], b["h"], b["l"], b["c"], b.get("v", 0)))
            token = r.get("next_page_token")
            if not token:
                break
        return sorted(out, key=lambda b: (b.ts, b.symbol))

    def news(self, symbols: list[str], start: datetime) -> list[dict]:
        """Recent headlines for these symbols (Alpaca news API). Third-party text: information only."""
        q = {"symbols": ",".join(symbols), "start": start.isoformat(), "limit": "50", "sort": "desc",
             "include_content": "false"}
        r = self._req("GET", f"{ALPACA_DATA_URL}/v1beta1/news?{urllib.parse.urlencode(q)}") or {}
        return [{"headline": str(n.get("headline", ""))[:300], "source": str(n.get("source", "")),
                 "symbols": [x for x in n.get("symbols", []) if isinstance(x, str)],
                 "created_at": n.get("created_at")} for n in r.get("news", [])]

    # -- read-only views for the trading desk ------------------------------------------------------
    def latest_prices(self, symbols: list[str]) -> dict[str, float]:
        """Last trade price per symbol (the desk's quick pass uses it to check trigger levels)."""
        q = {"symbols": ",".join(symbols), "feed": self.feed}
        r = self._req("GET", f"{ALPACA_DATA_URL}/v2/stocks/trades/latest?{urllib.parse.urlencode(q)}") or {}
        return {s: float(t["p"]) for s, t in (r.get("trades") or {}).items() if t.get("p")}

    def snapshots(self, symbols: list[str]) -> dict[str, dict]:
        """Latest trade, quote, minute bar, today's bar and yesterday's bar per symbol."""
        q = {"symbols": ",".join(symbols), "feed": self.feed}
        r = self._req("GET", f"{ALPACA_DATA_URL}/v2/stocks/snapshots?{urllib.parse.urlencode(q)}") or {}
        return r if isinstance(r, dict) else {}

    def account_detail(self) -> dict:
        a = self._api("GET", "/v2/account")
        keep = ("equity", "last_equity", "cash", "buying_power", "long_market_value", "short_market_value",
                "trading_blocked", "status")
        return {k: a.get(k) for k in keep}

    def positions_detail(self) -> list[dict]:
        keep = ("symbol", "qty", "side", "avg_entry_price", "current_price", "market_value",
                "unrealized_pl", "unrealized_plpc", "unrealized_intraday_pl", "change_today")
        return [{k: p.get(k) for k in keep} for p in self._api("GET", "/v2/positions") or []]

    def orders_for_day(self, day: str) -> list[dict]:
        """Every order Alpaca has for the session day (ET), oldest first, with their legs.
        Read-only; the reconciler compares these with what the system says it sent."""
        from ..clock import ET
        start = datetime.fromisoformat(f"{day}T00:00:00").replace(tzinfo=ET)
        keep = ("id", "client_order_id", "symbol", "side", "type", "order_class", "qty", "filled_qty",
                "filled_avg_price", "status", "stop_price", "limit_price", "submitted_at", "filled_at",
                "canceled_at", "replaced_at", "replaced_by", "replaces")
        out: list[dict] = []
        after = (start - timedelta(seconds=1)).isoformat()
        until = (start + timedelta(days=1)).isoformat()
        for _ in range(10):  # pages of 500
            q = urllib.parse.urlencode({"status": "all", "after": after, "until": until, "nested": "true",
                                        "direction": "asc", "limit": "500"})
            page = self._api("GET", f"/v2/orders?{q}") or []
            for o in page:
                out.append({k: o.get(k) for k in keep})
                for leg in o.get("legs") or []:
                    out.append({**{k: leg.get(k) for k in keep}, "parent": o.get("id")})
            if len(page) < 500:
                break
            after = page[-1].get("submitted_at") or until
        return out

    def fills_for_day(self, day: str) -> list[dict]:
        """Alpaca's own fill records for the day (account activities), oldest first. Read-only."""
        keep = ("id", "order_id", "symbol", "side", "qty", "price", "transaction_time", "type")
        out: list[dict] = []
        token = None
        for _ in range(20):
            q = {"date": day, "direction": "asc", "page_size": "100"}
            if token:
                q["page_token"] = token
            page = self._api("GET", f"/v2/account/activities/FILL?{urllib.parse.urlencode(q)}") or []
            out += [{k: a.get(k) for k in keep} for a in page]
            if len(page) < 100:
                break
            token = page[-1].get("id")
        return out

    def open_orders(self) -> list[dict]:
        keep = ("id", "client_order_id", "symbol", "side", "type", "qty", "filled_qty", "status",
                "stop_price", "limit_price", "submitted_at", "order_class")
        return [{k: o.get(k) for k in keep}
                for o in self._api("GET", "/v2/orders?status=open&nested=false&limit=100") or []]
