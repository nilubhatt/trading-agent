"""The decision core, shared by the backtester and the live runner.

The engine sees completed bars and the account value, and returns *actions* (enter, move
stop, exit). It never talks to a broker. Brokers report fills back through
``on_entry_fill`` / ``on_exit_fill``. Because the same object runs in both places, a
backtest exercises exactly the code that trades live.

Order of checks on each bar
---------------------------
1. Indicators update (ATR, VWAP, today's bars).
2. Open trade on this symbol: flatten if it is the close; exit if the strategy says the
   setup is gone; otherwise move the stop if the breakeven / trail rule says so.
3. No open trade: ask the symbol's strategies for a signal; size it to the risk budget;
   reject it if the stop is too tight, a limit is hit, or the guardrails say no.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from . import guardrails
from .clock import et_time, minutes_since_open, parse_hhmm, session_day
from .guardrails import RiskGuard
from .indicators import RollingATR, SessionVWAP
from .models import (
    Action, Bar, ClosedTrade, EnterAction, ExitAction, MoveStopAction, OpenTrade, Side,
)
from .sizing import risk_usd, shares_for_risk
from .strategies import BarContext, registry
from .trade_manager import update_stop
from .universe import costs_for, sell_fees


class Engine:
    def __init__(self, params: dict, guard: RiskGuard, bar_minutes: int = 5):
        self.params = params
        self.risk = params["risk"]
        self.guard = guard
        self.bar = timedelta(minutes=bar_minutes)
        self.no_entries_after = parse_hhmm(self.risk["no_new_entries_after"])

        self.strategies: dict[str, list] = {}
        for name, cfg in params["strategies"].items():
            if not cfg.get("enabled"):
                continue
            cls = registry.get(name)
            for sym in cfg["symbols"]:
                self.strategies.setdefault(sym, []).append(cls(cfg["params"], sym))
        self.symbols = sorted(self.strategies)

        period = int(self.risk["atr_period"])
        self.atr = {s: RollingATR(period) for s in self.symbols}
        self.vwap = {s: SessionVWAP() for s in self.symbols}
        self.day_bars: dict[str, list[Bar]] = {s: [] for s in self.symbols}
        self.last_price: dict[str, float] = {}

        self.open_trades: dict[str, OpenTrade] = {}
        self.pending: dict[str, EnterAction] = {}
        self.closed: list[ClosedTrade] = []
        self.rejections: list[dict] = []
        self.day: str | None = None
        self.trades_today = 0

    # -- day lifecycle -------------------------------------------------------------------------
    def start_day(self, day: str, equity: float) -> None:
        self.day = day
        self.trades_today = 0
        self.guard.start_day(day, equity)
        for s in self.symbols:
            self.day_bars[s] = []
            self.vwap[s].reset()
            for strat in self.strategies[s]:
                strat.start_day()

    # -- risk helpers --------------------------------------------------------------------------
    def open_risk_usd(self) -> float:
        total = 0.0
        for t in self.open_trades.values():
            loss_to_stop = (t.entry_price - t.stop_price) * t.qty * t.side.sign
            total += max(loss_to_stop, 0.0)
        for a in self.pending.values():
            total += self.risk["risk_per_trade_usd"]
        return total

    def check_guard(self, equity: float, ts: datetime) -> list[Action]:
        """Call once per timestamp with the marked account value. Flattens everything on a breach."""
        if self.guard.update(equity, ts.isoformat()):
            return self.flatten_all(self.guard.state.halt_reason or self.guard.state.day_halt_reason)
        return []

    def flatten_all(self, reason: str) -> list[Action]:
        self.pending.clear()
        return [ExitAction(sym, reason) for sym in list(self.open_trades)]

    # -- main entry point ------------------------------------------------------------------------
    def on_bar(self, bar: Bar, equity: float) -> list[Action]:
        sym = bar.symbol
        if sym not in self.strategies:
            return []
        if self.day != session_day(bar.ts):
            raise RuntimeError("start_day() must be called before the first bar of a session")

        self.atr[sym].update(bar.high, bar.low, bar.close)
        self.vwap[sym].update(bar.high, bar.low, bar.close, bar.volume)
        self.day_bars[sym].append(bar)
        self.last_price[sym] = bar.close

        bar_end = bar.ts + self.bar
        end_t = et_time(bar_end)
        atr = self.atr[sym].value
        trade = self.open_trades.get(sym)

        entries_allowed = (
            trade is None
            and sym not in self.pending
            and self.atr[sym].ready
            and end_t < self.no_entries_after
            and end_t < guardrails.FLATTEN_BY_ET
            and self.trades_today < self.risk["max_trades_per_day"]
            and len(self.open_trades) + len(self.pending) < self.risk["max_concurrent_positions"]
            and not self.guard.must_flatten
        )
        ctx = BarContext(
            symbol=sym, bar=bar, day_bars=self.day_bars[sym], atr=atr,
            vwap=self.vwap[sym].value, minutes_since_open=minutes_since_open(bar.ts),
            entries_allowed=entries_allowed,
        )

        signals = [s.on_bar(ctx) for s in self.strategies[sym]]

        if trade is not None:
            return self._manage_open_trade(trade, bar, ctx, end_t)
        if not entries_allowed:
            return []
        for sig in signals:
            if sig is None:
                continue
            action = self._size_signal(sig, bar, atr, equity)
            if action is not None:
                self.pending[sym] = action
                return [action]
        return []

    def _manage_open_trade(self, trade: OpenTrade, bar: Bar, ctx: BarContext, end_t) -> list[Action]:
        if end_t >= guardrails.FLATTEN_BY_ET:
            return [ExitAction(trade.symbol, "flat by the close")]
        strat = self._strategy(trade)
        if strat is not None and not strat.setup_valid(trade, ctx):
            return [ExitAction(trade.symbol, "setup no longer valid")]
        new_stop = update_stop(trade, bar.high, bar.low, ctx.atr, self.risk, ctx.day_bars)
        if new_stop is not None:
            trade.stop_price = new_stop
            return [MoveStopAction(trade.symbol, new_stop, "breakeven / trail")]
        return []

    def _size_signal(self, sig, bar: Bar, atr: float, equity: float) -> EnterAction | None:
        est_entry = bar.close + sig.side.sign * costs_for(sig.symbol).half_spread
        dist = abs(est_entry - sig.stop_price)
        wrong_side = (sig.stop_price >= est_entry) if sig.side is Side.LONG else (sig.stop_price <= est_entry)
        if wrong_side:
            return self._reject(sig, bar, "stop is on the wrong side of the entry")
        if dist < self.risk["min_stop_atr"] * atr:
            return self._reject(sig, bar, f"stop {dist:.3f} tighter than {self.risk['min_stop_atr']} ATR")
        qty = shares_for_risk(sig.symbol, est_entry, sig.stop_price,
                              self.risk["risk_per_trade_usd"], self.risk["max_notional_per_trade"])
        if qty <= 0:
            return self._reject(sig, bar, "size rounds to zero shares")
        new_risk = risk_usd(sig.symbol, est_entry, sig.stop_price, qty)
        ok, why = self.guard.can_open(equity, self.open_risk_usd(), new_risk)
        if not ok:
            return self._reject(sig, bar, why)
        return EnterAction(sig.symbol, sig.side, qty, sig.stop_price, sig.strategy, sig.reason)

    def _reject(self, sig, bar, why: str) -> None:
        self.rejections.append({"ts": bar.ts.isoformat(), "symbol": sig.symbol, "strategy": sig.strategy, "why": why})
        return None

    def _strategy(self, trade: OpenTrade):
        for s in self.strategies.get(trade.symbol, []):
            if s.name == trade.strategy:
                return s
        return None

    # -- broker callbacks ----------------------------------------------------------------------
    def on_entry_fill(self, symbol: str, price: float, qty: int, ts: datetime) -> OpenTrade:
        action = self.pending.pop(symbol)
        side = action.side
        fees = sell_fees(price, qty) if side is Side.SHORT else 0.0
        trade = OpenTrade(
            symbol=symbol, side=side, qty=qty, entry_price=price, entry_ts=ts,
            stop_price=action.stop_price, initial_stop=action.stop_price,
            strategy=action.strategy, reason=action.reason, peak_price=price, entry_costs=fees,
        )
        self.open_trades[symbol] = trade
        self.trades_today += 1
        strat = self._strategy(trade)
        if strat is not None:
            strat.on_trade_opened(trade)
        return trade

    def on_entry_cancelled(self, symbol: str) -> None:
        self.pending.pop(symbol, None)

    def on_exit_fill(self, symbol: str, price: float, ts: datetime, reason: str) -> ClosedTrade:
        t = self.open_trades.pop(symbol)
        exit_fees = sell_fees(price, t.qty) if t.side is Side.LONG else 0.0
        gross = (price - t.entry_price) * t.qty * t.side.sign
        fees = t.entry_costs + exit_fees
        half = costs_for(symbol).half_spread
        initial_risk = risk_usd(symbol, t.entry_price, t.initial_stop, t.qty)
        closed = ClosedTrade(
            symbol=symbol, side=t.side.value, qty=t.qty,
            entry_ts=t.entry_ts.isoformat(), entry_price=round(t.entry_price, 4),
            exit_ts=ts.isoformat(), exit_price=round(price, 4),
            strategy=t.strategy, entry_reason=t.reason, exit_reason=reason,
            gross_pnl=round(gross, 2), fees=round(fees, 2),
            spread_cost=round(2 * half * t.qty, 2), net_pnl=round(gross - fees, 2),
            initial_risk_usd=round(initial_risk, 2), tags={"locked_in": t.locked_in},
        )
        self.closed.append(closed)
        return closed
