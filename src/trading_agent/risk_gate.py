"""The risk gate: plain-code checks every order must pass before it reaches the broker.

No AI is involved here and nothing an AI writes can change it: the limits are constants in
``guardrails.py`` and in the deployed code, and the settings it reads are range-checked and
signed by the deterministic validator. Both the backtester and the live runner send every
order through this gate, so a backtest shows exactly what the gate allows.

What it refuses
---------------
* a symbol outside the ETF universe, or a strategy that is not enabled and approved for it
* a new trade while the day's loss stop or the drawdown halt is active, or if the worst-case
  loss of open trades plus this one could breach the 1% daily limit
* risk above the settings' per-trade risk (with a small rounding allowance) or above
  ``HARD_MAX_RISK_PER_TRADE_USD`` (a signed share above 1: ``HARD_MAX_RISK_SIGNED_SHARE_PCT`` of the sizing value);
  notional above the settings or ``HARD_MAX_NOTIONAL_PER_TRADE`` (growing: ``HARD_MAX_NOTIONAL_SHARE_GROWING``)
* a missing stop, or a stop on the wrong side of the price
* new trades after the no-new-entries time or at/after the flatten time
* more open positions or trades in a day than the settings or the hard caps allow
* a stop move that loosens the stop

Exits (closing a position) are always allowed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from . import guardrails
from .clock import et_time, parse_hhmm
from .models import EnterAction, ExitAction, MoveStopAction, Side
from .params import resolve
from .sizing import risk_usd
from .universe import UNIVERSE, costs_for

RISK_ROUNDING_ALLOWANCE = 1.05  # sizing rounds down, but fills can move a little


def signed_share(engine, symbol: str, strategy: str) -> float:
    """A strategy's own share of the risk budget when a person signed it above 1 (only the QQQ pair has a share);
    1.0 for everything else."""
    if engine is None:
        return 1.0
    strat = next((s for s in getattr(engine, "strategies", {}).get(symbol, []) if s.name == strategy), None)
    if strat is None or "risk_share" not in getattr(strat, "param_space", {}):
        return 1.0
    return max(1.0, float(strat.p.get("risk_share", 1.0) or 1.0))


@dataclass
class GateDecision:
    allowed: bool
    reason: str = ""


@dataclass
class RiskGate:
    params: dict
    log: list[dict] = field(default_factory=list)

    def _refuse(self, action, why: str, ts: datetime | None) -> GateDecision:
        self.log.append({"ts": ts.isoformat() if ts else None, "symbol": action.symbol,
                         "strategy": getattr(action, "strategy", ""),
                         "action": type(action).__name__, "refused": why})
        return GateDecision(False, why)

    def check(self, action, *, ts: datetime, price: float, engine) -> GateDecision:
        if isinstance(action, ExitAction):
            return GateDecision(True)
        if isinstance(action, MoveStopAction):
            return self._check_stop_move(action, ts, engine)
        if isinstance(action, EnterAction):
            return self._check_entry(action, ts, price, engine)
        return self._refuse(action, f"unknown action {type(action).__name__}", ts)

    def _check_stop_move(self, a: MoveStopAction, ts, engine) -> GateDecision:
        t = engine.open_trades.get(a.symbol)
        if t is None:
            return self._refuse(a, "no open trade to move a stop on", ts)
        prev = t.gate_stop if t.gate_stop is not None else t.initial_stop
        loosens = a.stop_price < prev if t.side is Side.LONG else a.stop_price > prev
        if loosens:
            return self._refuse(a, f"stop move {prev} -> {a.stop_price} would loosen the stop", ts)
        t.gate_stop = a.stop_price
        return GateDecision(True)

    def _check_entry(self, a: EnterAction, ts, price: float, engine) -> GateDecision:
        acct = self.params["account"]
        if a.symbol not in UNIVERSE:
            return self._refuse(a, f"{a.symbol} is not in the ETF universe", ts)
        settings = resolve(self.params, a.symbol)
        if a.strategy not in settings["strategies"]:
            return self._refuse(a, f"strategy {a.strategy} is not enabled and approved for {a.symbol}", ts)
        if a.qty <= 0:
            return self._refuse(a, "quantity must be positive", ts)
        end_t = et_time(ts)
        if end_t >= guardrails.FLATTEN_BY_ET or end_t >= parse_hhmm(acct["no_new_entries_after"]):
            return self._refuse(a, f"no new trades at {end_t.strftime('%H:%M')} ET", ts)
        est_entry = price + a.side.sign * costs_for(a.symbol).half_spread
        if a.stop_price is None or a.stop_price <= 0:
            return self._refuse(a, "every entry needs a stop", ts)
        wrong = a.stop_price >= est_entry if a.side is Side.LONG else a.stop_price <= est_entry
        if wrong:
            return self._refuse(a, "stop is on the wrong side of the price", ts)
        risk = risk_usd(a.symbol, est_entry, a.stop_price, a.qty)
        share = signed_share(engine, a.symbol, a.strategy)
        g = engine.growth(a.symbol, a.strategy) if hasattr(engine, "growth") else 1.0
        value = engine.sizing_value(a.symbol, a.strategy) if hasattr(engine, "sizing_value") else guardrails.SIZING_BASE_EQUITY
        hard = guardrails.HARD_MAX_RISK_SIGNED_SHARE_PCT * value if share > 1.0 else guardrails.HARD_MAX_RISK_PER_TRADE_USD
        cap = min(settings["risk_per_trade_usd"] * share * g * RISK_ROUNDING_ALLOWANCE, hard)
        if risk > cap:
            return self._refuse(a, f"risk ${risk:.2f} is above the ${cap:.2f} cap", ts)
        notional = est_entry * a.qty
        if g != 1.0 or (hasattr(engine, "grows") and engine.grows(a.symbol, a.strategy)):
            ncap = min(acct["max_notional_per_trade"] * g, guardrails.HARD_MAX_NOTIONAL_SHARE_GROWING * value)
        else:
            ncap = min(acct["max_notional_per_trade"], guardrails.HARD_MAX_NOTIONAL_PER_TRADE)
        if notional > ncap * RISK_ROUNDING_ALLOWANCE:
            return self._refuse(a, f"position ${notional:,.0f} is above the ${ncap:,.0f} cap", ts)
        open_n = len(engine.open_trades) + len([s for s in engine.pending if s != a.symbol])
        if open_n >= min(acct["max_concurrent_positions"], guardrails.HARD_MAX_OPEN_POSITIONS):
            return self._refuse(a, "too many open positions", ts)
        if engine.trades_today >= min(acct["max_trades_per_day"], guardrails.HARD_MAX_TRADES_PER_DAY):
            return self._refuse(a, "daily trade count reached", ts)
        if engine.guard.must_flatten:
            return self._refuse(a, "a guardrail has stopped trading", ts)
        equity = engine.last_equity
        other_pending = sum(resolve(self.params, s)["risk_per_trade_usd"]
                            * signed_share(engine, s, getattr(engine.pending[s], "strategy", ""))
                            * (engine.growth(s, getattr(engine.pending[s], "strategy", "")) if hasattr(engine, "growth") else 1.0)
                            for s in engine.pending if s != a.symbol)
        open_risk = engine.open_trade_risk_usd() + other_pending
        ok, why = engine.guard.can_open(equity, open_risk, risk)
        if not ok:
            return self._refuse(a, why, ts)
        return GateDecision(True)
