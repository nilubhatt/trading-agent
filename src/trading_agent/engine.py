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

Every action then goes through the risk gate (``risk_gate.py``) at the broker boundary,
which re-checks the hard limits in plain code before anything reaches a broker.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from . import guardrails
from .clock import et_time, minutes_since_open, parse_hhmm, session_day
from .guardrails import RiskGuard
from .indicators import RollingATR, SessionVWAP
from .models import (
    Action, Bar, ClosedTrade, EnterAction, ExitAction, MoveStopAction, OpenTrade, Side, Signal,
)
from .sizing import risk_usd, shares_for_risk
from .strategies import BarContext, registry
from .params import resolve
from .trade_manager import update_stop
from .universe import UNIVERSE, costs_for, sell_fees


class Engine:
    """``params`` is the full schema-2 settings file. Each symbol gets its own resolved
    settings (``params.resolve``): its group's exits with any symbol override, and only the
    strategies that are enabled AND approved for it. ``symbols`` limits the engine to some
    instruments (used to backtest one group at a time)."""

    def __init__(self, params: dict, guard: RiskGuard, bar_minutes: int = 5,
                 symbols: list[str] | tuple[str, ...] | None = None):
        self.params = params
        self.account = params["account"]
        self.guard = guard
        self.bar = timedelta(minutes=bar_minutes)
        self.no_entries_after = parse_hhmm(self.account["no_new_entries_after"])

        wanted = set(symbols) if symbols is not None else set(UNIVERSE)
        self.settings: dict[str, dict] = {}
        self.strategies: dict[str, list] = {}
        self.blocked: dict[str, dict] = {}
        for sym in UNIVERSE:
            if sym not in wanted:
                continue
            r = resolve(params, sym)
            if r["blocked"]:
                self.blocked[sym] = r["blocked"]
            if not r["strategies"]:
                continue
            self.settings[sym] = r
            self.strategies[sym] = [registry.get(n)(p, sym) for n, p in r["strategies"].items()]
        self.symbols = sorted(self.strategies)

        period = int(self.account["atr_period"])
        self.atr = {s: RollingATR(period) for s in self.symbols}
        self.vwap = {s: SessionVWAP() for s in self.symbols}
        self.day_bars: dict[str, list[Bar]] = {s: [] for s in self.symbols}
        self.last_price: dict[str, float] = {}
        self.last_equity: float = guard.state.high_water_mark

        self.open_trades: dict[str, OpenTrade] = {}
        self.pending: dict[str, EnterAction] = {}
        self.closed: list[ClosedTrade] = []
        self.rejections: list[dict] = []
        self.day: str | None = None
        self.trades_today = 0

    def exits_for(self, symbol: str) -> dict:
        """Exit settings for one symbol, plus the account risk budget the trail rules use."""
        return {**self.settings[symbol]["exits"], "risk_per_trade_usd": self.settings[symbol]["risk_per_trade_usd"]}

    def risk_for(self, symbol: str) -> float:
        return self.settings[symbol]["risk_per_trade_usd"]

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
    def open_trade_risk_usd(self) -> float:
        """What open trades would lose if every stop were hit now (0 for trades past breakeven)."""
        total = 0.0
        for t in self.open_trades.values():
            loss_to_stop = (t.entry_price - t.stop_price) * t.qty * t.side.sign
            total += max(loss_to_stop, 0.0)
        return total

    def open_risk_usd(self) -> float:
        return self.open_trade_risk_usd() + sum(self.risk_for(s) for s in self.pending)

    def check_guard(self, equity: float, ts: datetime) -> list[Action]:
        """Call once per timestamp with the marked account value. Flattens everything on a breach."""
        self.last_equity = equity
        if self.guard.update(equity, ts.isoformat()):
            return self.flatten_all(self.guard.state.halt_reason or self.guard.state.day_halt_reason)
        return []

    def flatten_all(self, reason: str) -> list[Action]:
        self.pending.clear()
        return [ExitAction(sym, reason) for sym in list(self.open_trades)]

    # -- main entry point ------------------------------------------------------------------------
    def on_bar(self, bar: Bar, equity: float) -> list[Action]:
        sym = bar.symbol
        self.last_equity = equity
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
            and self.trades_today < self.account["max_trades_per_day"]
            and len(self.open_trades) + len(self.pending) < self.account["max_concurrent_positions"]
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
            action = self._size_signal(sig, bar.close, bar.ts, atr, equity)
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
        new_stop = update_stop(trade, bar.high, bar.low, ctx.atr, self.exits_for(trade.symbol), ctx.day_bars)
        if new_stop is not None:
            trade.stop_price = new_stop
            return [MoveStopAction(trade.symbol, new_stop, "breakeven / trail")]
        return []

    def _size_signal(self, sig, price: float, ts: datetime, atr: float, equity: float) -> EnterAction | None:
        est_entry = price + sig.side.sign * costs_for(sig.symbol).half_spread
        dist = abs(est_entry - sig.stop_price)
        wrong_side = (sig.stop_price >= est_entry) if sig.side is Side.LONG else (sig.stop_price <= est_entry)
        if wrong_side:
            return self._reject(sig, ts, "stop is on the wrong side of the entry")
        if dist < self.account["min_stop_atr"] * atr:
            return self._reject(sig, ts, f"stop {dist:.3f} tighter than {self.account['min_stop_atr']} ATR")
        qty = shares_for_risk(sig.symbol, est_entry, sig.stop_price,
                              self.risk_for(sig.symbol), self.account["max_notional_per_trade"])
        if qty <= 0:
            return self._reject(sig, ts, "size rounds to zero shares")
        new_risk = risk_usd(sig.symbol, est_entry, sig.stop_price, qty)
        ok, why = self.guard.can_open(equity, self.open_risk_usd(), new_risk)
        if not ok:
            return self._reject(sig, ts, why)
        return EnterAction(sig.symbol, sig.side, qty, sig.stop_price, sig.strategy, sig.reason)

    def _reject(self, sig, ts: datetime, why: str) -> None:
        self.rejections.append({"ts": ts.isoformat(), "symbol": sig.symbol, "strategy": sig.strategy, "why": why})
        return None

    # -- signals from outside (TradingView alerts) ----------------------------------------------
    def external_signal(self, symbol: str, side: Side | None, stop: float | None, strategy: str,
                        reason: str, ts: datetime, price: float | None, equity: float) -> tuple[Action | None, str]:
        """Turn an outside signal into an action, under the same rules as a coded strategy.

        ``side`` None means "close the position this strategy opened". Returns (action, why); the
        risk gate still checks the action before it reaches the broker.
        """
        strat = next((s for s in self.strategies.get(symbol, []) if s.name == strategy), None)
        if strat is None:
            why = self.blocked.get(symbol, {}).get(strategy) or f"'{strategy}' is not turned on for {symbol}"
            return None, why
        trade = self.open_trades.get(symbol)
        if side is None:
            if trade is None:
                return None, f"no open {symbol} position to close"
            if trade.strategy != strategy:
                return None, f"the open {symbol} position belongs to '{trade.strategy}'"
            return ExitAction(symbol, f"{strategy}: {reason}"), "exit"
        end_t = et_time(ts)
        checks = [
            (bool(price), f"no recent price for {symbol}"),
            (trade is None, f"a {symbol} position is already open"),
            (symbol not in self.pending, f"a {symbol} entry is already waiting"),
            (self.atr[symbol].ready, "not enough bars yet to measure volatility"),
            (end_t < self.no_entries_after, "past the no-new-entries time"),
            (end_t < guardrails.FLATTEN_BY_ET, "too close to the close"),
            (self.trades_today < self.account["max_trades_per_day"], "daily trade limit reached"),
            (len(self.open_trades) + len(self.pending) < self.account["max_concurrent_positions"],
             "open position limit reached"),
            (not self.guard.must_flatten, "trading is stopped by the guardrails"),
        ]
        for ok, why in checks:
            if not ok:
                return None, why
        atr = self.atr[symbol].value
        if stop is None:
            stop = price - side.sign * strat.p["stop_atr_mult"] * atr
        sig = Signal(symbol, side, round(stop, 4), f"{strategy}: {reason}", strategy)
        before = len(self.rejections)
        self.last_price[symbol] = price
        action = self._size_signal(sig, price, ts, atr, equity)
        if action is None:
            return None, self.rejections[before]["why"] if len(self.rejections) > before else "not sized"
        self.pending[symbol] = action
        return action, "sized"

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
