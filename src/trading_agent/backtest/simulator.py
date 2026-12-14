"""Historical replay with a simulated broker.

Fill rules (deliberately conservative)
--------------------------------------
* Signals are made on a bar's close; market orders fill at the *next* bar's open, buying at
  the ask (open + half spread) and selling at the bid (open - half spread). No look-ahead.
* Stops are checked against each bar's range *before* the engine sees that bar, using the
  stop that was live at the start of the bar. A gap through the stop fills at the open.
  Stop fills also pay ``stop_slippage_bps``.
* If both a stop and a favourable move happen inside one bar, the stop is assumed first.
* Anything still open at the last bar of a session is closed at that bar's close.
"""

from __future__ import annotations

from collections import defaultdict
import json
from dataclasses import dataclass, field
from datetime import datetime

from ..clock import session_day
from ..engine import Engine
from ..guardrails import RiskGuard
from ..models import Bar, ClosedTrade, EnterAction, ExitAction, MoveStopAction, Side
from ..risk_gate import RiskGate
from ..universe import costs_for


@dataclass
class BacktestResult:
    trades: list[ClosedTrade]
    daily: list[dict]  # one row per session: day, pnl, equity, spy_close, prices {sym: [first open, last close]}
    rejections: list[dict]  # signals the engine turned down, plus anything the risk gate refused
    guard_events: list[dict]
    start_equity: float
    params_version: int
    meta: dict = field(default_factory=dict)
    decisions: list[dict] = field(default_factory=list)  # one record per ETF per bar, when asked for
    day_notes: list[dict] = field(default_factory=list)  # per day: which ETFs the sit-out rule kept flat


class SimBroker:
    """Every action passes the same risk gate the live runner uses before it is queued."""

    def __init__(self, engine: Engine, gate: RiskGate):
        self.engine = engine
        self.gate = gate
        self.queued_entries: dict[str, EnterAction] = {}
        self.queued_exits: dict[str, str] = {}
        self.now: datetime | None = None

    def submit(self, actions) -> None:
        for a in actions:
            price = self.engine.last_price.get(a.symbol, 0.0)
            decision = self.gate.check(a, ts=self.now, price=price, engine=self.engine)
            if not decision.allowed:
                if isinstance(a, EnterAction):
                    self.engine.on_entry_cancelled(a.symbol)
                continue
            if isinstance(a, EnterAction):
                self.queued_entries[a.symbol] = a
            elif isinstance(a, ExitAction):
                if a.symbol in self.engine.open_trades:
                    self.queued_exits[a.symbol] = a.reason
                self.queued_entries.pop(a.symbol, None)
                self.engine.on_entry_cancelled(a.symbol)
            elif isinstance(a, MoveStopAction):
                pass  # the engine already holds the new stop; the sim reads it from there

    def on_bar_open(self, bar: Bar) -> None:
        """Fill queued market orders at this bar's open, then check the stop on this bar's range."""
        sym, half = bar.symbol, costs_for(bar.symbol).half_spread
        if sym in self.queued_exits:
            t = self.engine.open_trades[sym]
            price = bar.open - t.side.sign * half
            self.engine.on_exit_fill(sym, price, bar.ts, self.queued_exits.pop(sym))
        if sym in self.queued_entries:
            a = self.queued_entries.pop(sym)
            if sym in self.engine.pending:
                price = bar.open + a.side.sign * half
                self.engine.on_entry_fill(sym, price, a.qty, bar.ts)
        t = self.engine.open_trades.get(sym)
        if t is None:
            return
        slip = bar.open * costs_for(sym).stop_slippage_bps / 10_000
        if t.side is Side.LONG and bar.low <= t.stop_price:
            raw = min(t.stop_price, bar.open)
            self.engine.on_exit_fill(sym, raw - slip - half, bar.ts, self._stop_reason(t))
        elif t.side is Side.SHORT and bar.high >= t.stop_price:
            raw = max(t.stop_price, bar.open)
            self.engine.on_exit_fill(sym, raw + slip + half, bar.ts, self._stop_reason(t))

    @staticmethod
    def _stop_reason(t) -> str:
        return "trailing stop (gain locked)" if t.locked_in else "stop loss"

    def close_session(self, last_bars: dict[str, Bar]) -> None:
        for sym in list(self.engine.open_trades):
            t = self.engine.open_trades[sym]
            b = last_bars[sym]
            price = b.close - t.side.sign * costs_for(sym).half_spread
            self.engine.on_exit_fill(sym, price, b.ts, "session end")
        for sym in list(self.engine.pending):
            self.engine.on_entry_cancelled(sym)
        self.queued_entries.clear()
        self.queued_exits.clear()


def run_backtest(bars: list[Bar], params: dict, start_equity: float = 100_000.0,
                 bar_minutes: int = 5, symbols: list[str] | None = None, rulebook: dict | None = None,
                 record_decisions: bool = False, on_day_start=None) -> BacktestResult:
    """Replay ``bars`` through the engine. ``symbols`` limits trading to some instruments
    (the nightly review tests a change on its own group only); buy-and-hold prices are still
    recorded for every symbol in the data."""
    guard = RiskGuard.fresh(start_equity)
    engine = Engine(params, guard, bar_minutes=bar_minutes, symbols=symbols, rulebook=rulebook,
                    record_decisions=record_decisions)
    gate = RiskGate(params)
    broker = SimBroker(engine, gate)

    by_ts: dict[datetime, list[Bar]] = defaultdict(list)
    for b in bars:
        by_ts[b.ts].append(b)

    realized = 0.0
    daily: list[dict] = []
    current_day: str | None = None
    last_bars: dict[str, Bar] = {}
    day_trade_start = 0
    spy_close = None
    prices: dict[str, list[float]] = {}

    day_notes: list[dict] = []

    def close_day():
        nonlocal realized
        day_notes.append({"day": current_day, "sat_out": sorted(s for s, m in engine.movement_summary().items()
                                                                 if m["status"] == "sat out")})
        broker.close_session(last_bars)
        day_trades = engine.closed[day_trade_start:]
        pnl = sum(t.net_pnl for t in day_trades)
        realized += pnl
        daily.append({"day": current_day, "pnl": round(pnl, 2), "equity": round(start_equity + realized, 2),
                      "trades": len(day_trades), "spy_close": spy_close,
                      "prices": {k: [round(v[0], 4), round(v[1], 4)] for k, v in sorted(prices.items())}})

    for ts in sorted(by_ts):
        day = session_day(ts)
        if day != current_day:
            if current_day is not None:
                close_day()
            current_day = day
            day_trade_start = len(engine.closed)
            last_bars = {}
            prices = {}
            engine.start_day(day, start_equity + realized)
            if on_day_start is not None:
                on_day_start(engine, day)

        for b in by_ts[ts]:
            if b.symbol in engine.strategies:
                broker.on_bar_open(b)
            last_bars[b.symbol] = b
            prices.setdefault(b.symbol, [b.open, b.close])[1] = b.close
            if b.symbol == "SPY":
                spy_close = b.close

        day_realized = sum(t.net_pnl for t in engine.closed[day_trade_start:])
        unreal = sum(t.unrealized(last_bars[s].close) for s, t in engine.open_trades.items() if s in last_bars)
        equity = start_equity + realized + day_realized + unreal
        broker.now = ts + engine.bar  # actions are sent when the bar closes
        broker.submit(engine.check_guard(equity, ts))

        for b in by_ts[ts]:
            if b.symbol in engine.strategies:
                broker.submit(engine.on_bar(b, equity))

    if current_day is not None:
        close_day()

    return BacktestResult(
        trades=list(engine.closed), daily=daily,
        rejections=engine.rejections + [
            {"ts": r["ts"], "symbol": r["symbol"], "strategy": r.get("strategy", ""),
             "why": "risk gate: " + r["refused"]} for r in gate.log],
        guard_events=list(guard.state.events), start_equity=start_equity,
        params_version=int(params.get("version", 0)),
        meta={"symbols": engine.symbols, "blocked": engine.blocked},
        decisions=list(engine.decisions),
        day_notes=day_notes,
    )


class SimSession:
    """Runs past days the way the live runner runs one: the engine is copied right after the
    morning setup of the last day and every call into it is journaled, so the replay check can be
    tested end to end without a broker."""

    @staticmethod
    def run_day_with_journal(bars: list[Bar], params: dict, rulebook: dict | None = None,
                             start_equity: float = 100_000.0):
        import pickle
        last_day = max(session_day(b.ts) for b in bars)
        held: dict = {}

        def start(engine, day):
            if day == last_day:
                held["snap"] = pickle.dumps(engine)
                engine.journal = []
                held["engine"] = engine

        run_backtest(bars, params, start_equity=start_equity, rulebook=rulebook, on_day_start=start)
        events = held["engine"].journal
        n_actions = sum(len(json.loads(e["o"]) or []) for e in events if e["m"] in ("on_bar", "check_guard"))
        return held["snap"], events, n_actions
