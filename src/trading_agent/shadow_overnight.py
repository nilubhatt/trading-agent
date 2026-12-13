"""Shadow test: hold high-conviction trends overnight (Nil, Dec 13 2026: "Test both").

Nil, refining it: "There cannot be just one strategy, but an overnight hold for anything, not only
LNG. We have to be very sure that it's news-driven, sentiment-driven." So any of the 8 ETFs may be
held overnight in the shadow, but only on a day the morning bias rates it high conviction
(``premarket.conviction``: morning direction and multi-day trend agree, an outside driver agrees,
and it is news-driven or a driver moved hard), and only in that direction.

Nil noticed UNG trends for a few days at a time. Two ways to trade that are being compared:

1. Intraday with the trend (real paper orders): the live engine only enters UNG/GLD in the direction
   of the multi-day trend and is flat by the close, as always (``bias.trend_filter``).
2. Hold overnight (this module): a SHADOW strategy that places NO orders. Each evening it simulates,
   on that day's real SIP bars, holding a UNG/GLD position for as long as the multi-day trend lasts.

Running it as a shadow keeps the two from interfering and keeps the flat-by-close hard rule intact
for every real order until Nil decides from the results. The evening email shows both side by side.

Shadow rules (its own limits, same spirit as the live ones):
- One position per ETF, entered at the close in the trend's direction (``trend.detect``), exited at
  the close when the trend ends or flips, or at the stop.
- Stop: 1.5 x the 10-day average daily range from entry, trailed at each close.
- Overnight gap risk counts against the $100 max risk: shares = $100 / (stop distance + a gap
  allowance), where the allowance is the 90th percentile overnight gap of the last 20 sessions.
  If the open gaps through the stop, the exit is at the open, and the loss is recorded as it is.
- Spread and sell fees are charged on every simulated fill. Short borrow costs are not modelled.
- Guardrails on its own $100k shadow account: no new entries on a day it is down 1% or more; it
  stops for good after a 10% drawdown from its high (like the live account's hard stops).
"""
from __future__ import annotations

import json
import math

from . import trend
from .universe import UNIVERSE, costs_for, sell_fees

SYMBOLS = UNIVERSE
RISK_USD = 100.0
STOP_RANGES = 1.5
MAX_NOTIONAL = 50_000.0
START_EQUITY = 100_000.0
DAILY_LOSS_PCT = 1.0
MAX_DRAWDOWN_PCT = 10.0
ROOT = "data/shadow/overnight"


def _avg_range(hist: list[dict], n: int = 10) -> float:
    rows = hist[-n:]
    return sum(r["high"] - r["low"] for r in rows) / len(rows) if rows else 0.0


def _gap_allowance(hist: list[dict], n: int = 20) -> float:
    gaps = sorted(abs(hist[i]["open"] - hist[i - 1]["close"]) for i in range(max(1, len(hist) - n), len(hist)))
    return gaps[min(len(gaps) - 1, int(0.9 * len(gaps)))] if gaps else 0.0


def new_state() -> dict:
    return {"equity": START_EQUITY, "high": START_EQUITY, "realized": 0.0, "positions": {},
            "stopped": False, "started": None}


def _close(state: dict, sym: str, price: float, day: str, why: str) -> dict:
    p = state["positions"].pop(sym)
    half = costs_for(sym).half_spread
    sign = 1 if p["side"] == "long" else -1
    fill = price - sign * half
    gross = sign * (fill - p["entry"]) * p["qty"]
    fees = sell_fees(fill if sign > 0 else p["entry"], p["qty"])
    net = round(gross - fees, 2)
    state["realized"] = round(state["realized"] + net, 2)
    return {"day": day, "symbol": sym, "side": p["side"], "entered": p["day"], "entry": p["entry"],
            "exit": round(fill, 4), "qty": p["qty"], "net_pnl": net, "why": why}


def step(state: dict, sym: str, hist: list[dict], today: dict, day: str, entries_ok: bool = True,
         only: str | None = "any") -> list[dict]:
    """One session for one ETF. ``hist``: completed daily bars before today, oldest first;
    ``today``: today's regular-session bar {open, high, low, close}. Returns closed trades."""
    closed = []
    pos = state["positions"].get(sym)
    if pos:
        long_ = pos["side"] == "long"
        slip = costs_for(sym).stop_slippage_bps / 10_000 * pos["stop"]
        if (long_ and today["open"] <= pos["stop"]) or (not long_ and today["open"] >= pos["stop"]):
            closed.append(_close(state, sym, today["open"], day, "gapped through the stop overnight"))
        elif (long_ and today["low"] <= pos["stop"]) or (not long_ and today["high"] >= pos["stop"]):
            closed.append(_close(state, sym, pos["stop"] - (slip if long_ else -slip), day, "stop"))
    tr = trend.detect([h["close"] for h in hist] + [today["close"]])
    rng = _avg_range(hist + [today])
    pos = state["positions"].get(sym)
    if pos:
        want = "long" if tr["direction"] == "up" else "short" if tr["direction"] == "down" else None
        if want != pos["side"]:
            closed.append(_close(state, sym, today["close"], day, f"trend ended ({tr['why']})"))
        elif pos["side"] == "long":
            pos["stop"] = round(max(pos["stop"], today["close"] - STOP_RANGES * rng), 4)
        else:
            pos["stop"] = round(min(pos["stop"], today["close"] + STOP_RANGES * rng), 4)
    if (sym not in state["positions"] and not closed and entries_ok and not state["stopped"]
            and tr["direction"] in ("up", "down") and rng > 0 and only in ("any", tr["direction"])):
        side = "long" if tr["direction"] == "up" else "short"
        sign = 1 if side == "long" else -1
        per_share = STOP_RANGES * rng + _gap_allowance(hist + [today])
        entry = today["close"] + sign * costs_for(sym).half_spread
        qty = min(math.floor(RISK_USD / per_share), math.floor(MAX_NOTIONAL / entry))
        if qty >= 1:
            state["positions"][sym] = {"side": side, "qty": qty, "entry": round(entry, 4), "day": day,
                                       "stop": round(today["close"] - sign * STOP_RANGES * rng, 4),
                                       "risk_incl_gap": round(per_share * qty, 2)}
    return closed


def mark(state: dict, closes: dict[str, float]) -> float:
    unreal = 0.0
    for sym, p in state["positions"].items():
        sign = 1 if p["side"] == "long" else -1
        unreal += sign * (closes.get(sym, p["entry"]) - p["entry"]) * p["qty"]
    return round(START_EQUITY + state["realized"] + unreal, 2)


def run_day(state: dict, day: str, hist: dict[str, list[dict]], today: dict[str, dict],
            allowed: dict[str, str | None] | None = None) -> dict:
    """All shadow ETFs for one session, with the shadow guardrails. ``allowed``: per ETF, the
    high-conviction direction from this morning's bias (None = no entry). None for all = trend only."""
    state["started"] = state.get("started") or day
    before = state["equity"]
    closed = []
    # Exits first (stops and trend ends need no permission), then decide entries on the day's P&L.
    for sym in SYMBOLS:
        if sym in today:
            closed += step(state, sym, hist.get(sym, []), today[sym], day, entries_ok=False)
    closes = {s: b["close"] for s, b in today.items()}
    eq = mark(state, closes)
    entries_ok = (eq - before) / before * 100 > -DAILY_LOSS_PCT and not state["stopped"]
    if entries_ok:
        for sym in SYMBOLS:
            if sym in today and sym not in state["positions"] and not any(c["symbol"] == sym for c in closed):
                only = "any" if allowed is None else allowed.get(sym)
                if only is None:
                    continue
                step(state, sym, hist.get(sym, []), {**today[sym], "open": today[sym]["close"],
                                                     "high": today[sym]["close"], "low": today[sym]["close"]},
                     day, entries_ok=True, only=only)
    state["equity"] = mark(state, closes)
    state["high"] = max(state["high"], state["equity"])
    if (state["high"] - state["equity"]) / state["high"] * 100 >= MAX_DRAWDOWN_PCT and not state["stopped"]:
        for sym in list(state["positions"]):
            closed.append(_close(state, sym, closes[sym], day, "shadow 10% drawdown stop"))
        state["stopped"] = True
        state["equity"] = mark(state, closes)
    return {"day": day, "equity": state["equity"], "day_pnl": round(state["equity"] - before, 2),
            "closed": closed, "open": {s: dict(p) for s, p in state["positions"].items()},
            "entries_allowed": entries_ok, "stopped": state["stopped"]}


# -- live (evening) ---------------------------------------------------------------------------------
def daily_bar(day_bars, sym: str) -> dict | None:
    rows = sorted((b for b in day_bars if b.symbol == sym), key=lambda b: b.ts)
    if not rows:
        return None
    return {"open": rows[0].open, "high": max(b.high for b in rows), "low": min(b.low for b in rows),
            "close": rows[-1].close}


def update(files, day: str, hist_bars, day_bars) -> dict:
    """End of day: advance the shadow by today's session. ``hist_bars``: daily bars before today."""
    state = json.loads(files.read(f"{ROOT}/state.json") or "null") or new_state()
    if state.get("last_day") == day:
        return json.loads(files.read(f"{ROOT}/days/{day}.json") or "{}")
    hist: dict[str, list[dict]] = {}
    for b in sorted(hist_bars, key=lambda b: b.ts):
        hist.setdefault(b.symbol, []).append({"open": b.open, "high": b.high, "low": b.low, "close": b.close})
    today = {s: d for s in SYMBOLS if (d := daily_bar(day_bars, s))}
    from . import premarket
    morning = (premarket.load(files, day) or {}).get("symbols", {})
    allowed = {s: (r.get("conviction") or {}).get("direction") if (r.get("conviction") or {}).get("high") else None
               for s, r in morning.items()}
    summary = run_day(state, day, hist, today, allowed)
    summary["high_conviction"] = {s: d for s, d in allowed.items() if d}
    state["last_day"] = day
    files.write(f"{ROOT}/state.json", json.dumps(state, indent=1), f"Overnight shadow state {day}")
    files.write(f"{ROOT}/days/{day}.json", json.dumps(summary, indent=1), f"Overnight shadow {day}")
    return summary


def backtest(daily: dict[str, list[dict]]) -> dict:
    """Run the shadow rules over history (``daily``: per-ETF daily bars, oldest first, aligned by index).
    There is no stored morning bias for the past, so this tests the trend-only version (no conviction gate)."""
    state, trades = new_state(), []
    n = min(len(v) for v in daily.values())
    for i in range(12, n):
        out = run_day(state, f"day{i}", {s: v[:i] for s, v in daily.items()}, {s: v[i] for s, v in daily.items()})
        trades += out["closed"]
    return {"equity": state["equity"], "trades": len(trades), "net_pnl": round(state["equity"] - START_EQUITY, 2),
            "worst_trade": min((t["net_pnl"] for t in trades), default=0.0), "stopped": state["stopped"]}


def report_lines(files, day: str) -> list[str]:
    """Side by side: real intraday-with-trend paper trades vs the overnight shadow, since the shadow began."""
    s = json.loads(files.read(f"{ROOT}/days/{day}.json") or "null")
    state = json.loads(files.read(f"{ROOT}/state.json") or "null")
    if not s or not state:
        return ["- Not started yet (it starts with the first evening after this version is deployed)."]
    real_today = real_total = 0.0
    for p in files.list("data/trades"):
        d = p.split("/")[-1][:-5]
        if not p.endswith(".json") or d < state["started"] or d > day:
            continue
        pnl = sum(t.get("net_pnl", 0) for t in json.loads(files.read(p) or "[]") if t.get("symbol") in SYMBOLS)
        real_total += pnl
        real_today += pnl if d == day else 0
    shadow_total = round(state["equity"] - START_EQUITY, 2)
    hc = s.get("high_conviction") or {}
    L = [f"- Intraday (real paper orders, flat by the close; UNG and GLD only with the trend): ${real_today:,.2f} today, "
         f"${real_total:,.2f} since {state['started']}.",
         f"- Hold overnight (shadow, no orders): ${s['day_pnl']:,.2f} today, ${shadow_total:,.2f} since "
         f"{state['started']} (open positions marked at today's close)."]
    L.append("  - High conviction today: " + (", ".join(f"{k} {v}" for k, v in sorted(hc.items())) or "none, so no new overnight holds") + ".")
    for t in s["closed"]:
        L.append(f"  - Shadow closed {t['side']} {t['symbol']} from {t['entered']}: ${t['net_pnl']:,.2f} ({t['why']}).")
    for sym, p in s["open"].items():
        L.append(f"  - Shadow holding {p['side']} {p['qty']} {sym} since {p['day']}, stop {p['stop']} "
                 f"(risk incl. overnight gap ${p['risk_incl_gap']:,.2f}).")
    if s.get("stopped"):
        L.append("  - The shadow hit its 10% drawdown stop and has stopped.")
    return L
