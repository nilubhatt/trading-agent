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
from dataclasses import dataclass, field
from datetime import datetime

from ..clock import session_day
from ..engine import Engine
from ..guardrails import RiskGuard
from ..models import Bar, ClosedTrade, EnterAction, ExitAction, MoveStopAction, Side
from ..universe import costs_for


@dataclass
class BacktestResult:
    trades: list[ClosedTrade]
    daily: list[dict]  # one row per session: day, pnl, equity, spy_close
    rejections: list[dict]
    guard_events: list[dict]
    start_equity: float
    params_version: int
    meta: dict = field(default_factory=dict)


class SimBroker:
    def __init__(self, engine: Engine):
        self.engine = engine
        self.queued_entries: dict[str, EnterAction] = {}
        self.queued_exits: dict[str, str] = {}

    def submit(self, actions) -> None:
        for a in actions:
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
                 bar_minutes: int = 5) -> BacktestResult:
    guard = RiskGuard.fresh(start_equity)
    engine = Engine(params, guard, bar_minutes=bar_minutes)
    broker = SimBroker(engine)

    by_ts: dict[datetime, list[Bar]] = defaultdict(list)
    for b in bars:
        if b.symbol in engine.strategies or b.symbol == "SPY":
            by_ts[b.ts].append(b)

    realized = 0.0
    daily: list[dict] = []
    current_day: str | None = None
    last_bars: dict[str, Bar] = {}
    day_trade_start = 0
    spy_close = None

    def close_day():
        nonlocal realized
        broker.close_session(last_bars)
        day_trades = engine.closed[day_trade_start:]
        pnl = sum(t.net_pnl for t in day_trades)
        realized += pnl
        daily.append({"day": current_day, "pnl": round(pnl, 2), "equity": round(start_equity + realized, 2),
                      "trades": len(day_trades), "spy_close": spy_close})

    for ts in sorted(by_ts):
        day = session_day(ts)
        if day != current_day:
            if current_day is not None:
                close_day()
            current_day = day
            day_trade_start = len(engine.closed)
            last_bars = {}
            engine.start_day(day, start_equity + realized)

        for b in by_ts[ts]:
            if b.symbol in engine.strategies:
                broker.on_bar_open(b)
            last_bars[b.symbol] = b
            if b.symbol == "SPY":
                spy_close = b.close

        day_realized = sum(t.net_pnl for t in engine.closed[day_trade_start:])
        unreal = sum(t.unrealized(last_bars[s].close) for s, t in engine.open_trades.items() if s in last_bars)
        equity = start_equity + realized + day_realized + unreal
        broker.submit(engine.check_guard(equity, ts))

        for b in by_ts[ts]:
            if b.symbol in engine.strategies:
                broker.submit(engine.on_bar(b, equity))

    if current_day is not None:
        close_day()

    return BacktestResult(
        trades=list(engine.closed), daily=daily, rejections=engine.rejections,
        guard_events=list(guard.state.events), start_equity=start_equity,
        params_version=int(params.get("version", 0)),
    )
