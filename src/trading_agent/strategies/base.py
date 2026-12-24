"""The strategy interface.

A strategy only decides *when* and *which way* to trade and where the initial stop goes.
It never sizes positions, never touches the broker and cannot override the guardrails:
the engine does all of that. This keeps every strategy small, testable, and safe to add
straight from course notes.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

from ..models import Bar, OpenTrade, Signal
from ..params import ParamSpec


@dataclass
class BarContext:
    symbol: str
    bar: Bar
    day_bars: list[Bar]  # today's bars so far, including ``bar``
    atr: float
    vwap: float | None
    minutes_since_open: float
    entries_allowed: bool  # False after the no-new-entries time
    bias: dict | None = None  # morning market bias and multi-day trend for this symbol (input only)
    #: Completed regular sessions before today, oldest first: dicts with day, open, high, low, close.
    #: Built the same way in a backtest and live (engine.prior_days_from_bars), so strategies may use
    #: them for levels such as the prior day's high and low. Empty when there is no history yet.
    prior_days: list | tuple = ()

    @property
    def ts(self) -> datetime:
        return self.bar.ts


class Strategy(ABC):
    #: Unique id, used in params.json and the knowledge base folder name.
    name: str = ""
    #: One line in plain words. Shown in reports and review packets.
    summary: str = ""
    #: Where the idea comes from (course lesson, book chapter, research note).
    source: str = ""
    #: Parameters the nightly review may tune, with their allowed ranges.
    param_space: dict[str, ParamSpec] = {}
    enabled_by_default: bool = False
    #: True when only a named person may turn it on (the nightly review may still tune its
    #: settings). Used for strategies the validator cannot backtest, such as TradingView alerts.
    human_only: bool = False
    #: Market conditions this strategy is built for (Nil: "There is no one solution"). Several
    #: strategies can run on one ETF; each day the engine only takes signals from those whose regime
    #: matches: "trend" (a clear multi-day up or down leg), "range" (no clear leg) or "any".
    regimes: tuple[str, ...] = ("any",)
    #: True: the engine leaves this strategy's trades alone after entry (stop never moves; no breakeven,
    #: trail, giveback, profit lock, R target or fill-drift close); still flat by 15:55 and out when
    #: ``setup_valid`` says so. For strategies tested that way; turning one on is a human decision.
    hold_exits: bool = False
    #: Settings in ``param_space`` that only a named person may change (sign-params ``--set``); the nightly review
    #: may not propose them.
    human_only_params: frozenset = frozenset()
    #: Share of the symbol's risk budget this strategy's trades use. Can only make trades smaller (0-1].
    risk_mult: float = 1.0
    #: Earlier sessions of 5-minute bars the live runner feeds ``warm_up`` before the first bar of the
    #: day (live engines are built fresh each morning). 0 = none needed.
    warmup_sessions: int = 0

    def __init__(self, params: dict, symbol: str):
        self.p = {k: s.default for k, s in self.param_space.items()}
        self.p.update(params or {})
        self.symbol = symbol

    def start_day(self) -> None:
        """Called before the first bar of each session."""

    @abstractmethod
    def on_bar(self, ctx: BarContext) -> Signal | None:
        """Called on every bar of the session (so the strategy can keep its own state).

        Return a Signal only when ``ctx.entries_allowed`` is True; otherwise return None.
        ``entries_allowed`` is False while a trade is already open on this symbol, after the
        no-new-entries time, or when a limit has been reached.
        """

    def warm_up(self, bars) -> None:
        """Earlier sessions' regular-hours 5-minute bars, oldest first (live only; see warmup_sessions)."""

    def on_trade_opened(self, trade: OpenTrade) -> None:
        """Called when the broker confirms an entry from this strategy."""

    def setup_valid(self, trade: OpenTrade, ctx: BarContext) -> bool:
        """Return False to close an open trade because the setup no longer holds."""
        return True
