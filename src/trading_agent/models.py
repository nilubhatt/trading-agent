"""Plain data types shared across the engine, backtester and live runner."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum


class Side(str, Enum):
    LONG = "long"
    SHORT = "short"

    @property
    def sign(self) -> int:
        return 1 if self is Side.LONG else -1


@dataclass(frozen=True)
class Bar:
    """One OHLCV bar. ``ts`` is the bar's *start* time, timezone-aware (UTC)."""

    ts: datetime
    symbol: str
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0


@dataclass(frozen=True)
class Signal:
    """A strategy's request to open a trade. The engine decides size and whether it is allowed."""

    symbol: str
    side: Side
    stop_price: float
    reason: str
    strategy: str
    #: Optional setup score from 0 (weak) to 1 (textbook). Signals below the sit-out setting
    #: ``min_setup_quality`` are not taken. None means the strategy doesn't score its setups.
    quality: float | None = None


# ---- Actions the engine asks a broker to carry out -------------------------------------------


@dataclass(frozen=True)
class EnterAction:
    symbol: str
    side: Side
    qty: int
    stop_price: float
    strategy: str
    reason: str


@dataclass(frozen=True)
class MoveStopAction:
    symbol: str
    stop_price: float
    reason: str


@dataclass(frozen=True)
class ExitAction:
    symbol: str
    reason: str


Action = EnterAction | MoveStopAction | ExitAction


@dataclass
class OpenTrade:
    """A position the engine is managing."""

    symbol: str
    side: Side
    qty: int
    entry_price: float  # actual fill price, spread included
    entry_ts: datetime
    stop_price: float
    initial_stop: float
    strategy: str
    reason: str
    peak_price: float  # best price seen since entry (high for longs, low for shorts)
    locked_in: bool = False
    entry_costs: float = 0.0  # fees paid on entry, in dollars
    gate_stop: float | None = None  # last stop the risk gate passed to the broker
    #: The data points behind the entry (bar, indicators, filters, morning bias, sizing), for the report.
    context: dict = field(default_factory=dict)
    #: Every stop move: when, from, to, the price and best price at the time.
    stop_moves: list = field(default_factory=list)
    #: Set when the engine decides to close the trade at the next bar (e.g. fill too close to the stop).
    close_reason: str | None = None

    def unrealized(self, price: float) -> float:
        return (price - self.entry_price) * self.qty * self.side.sign


@dataclass
class ClosedTrade:
    symbol: str
    side: str
    qty: int
    entry_ts: str
    entry_price: float
    exit_ts: str
    exit_price: float
    strategy: str
    entry_reason: str
    exit_reason: str
    gross_pnl: float  # before fees, but at bid/ask fill prices (spread already inside)
    fees: float
    spread_cost: float  # dollars lost to the spread, for reporting
    net_pnl: float
    initial_risk_usd: float
    tags: dict = field(default_factory=dict)
    #: Why it was entered, how its stop moved and why it closed, with the numbers (Nil: the report must
    #: show what data points drove what decisions).
    decision: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)
