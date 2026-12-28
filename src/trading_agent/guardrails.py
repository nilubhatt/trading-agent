"""Hard risk limits.

These values were agreed with Nil and are **not** tunable. The nightly AI review can only
change values listed in ``params.allowed_paths()``; nothing here is in that list, and the
risk gate (``risk_gate.py``) checks every order against these values in plain code. A unit test pins these numbers so
an accidental edit fails CI.

Changing a guardrail is a human decision: edit this file in a reviewed commit.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import time

# Stop opening trades and flatten for the rest of the day once the day's loss
# (realized + open) reaches 1% of the account value at the start of the day.
DAILY_LOSS_LIMIT_PCT = 0.01

# The overnight hold's night (its shares from the prior close to their sale at the open) does not count toward the
# 1% day stop (Nil, Dec 24 2026: option 2). It still counts toward the total stop below.
DAY_STOP_COUNTS_OVERNIGHT_HOLD = False

# Stop trading entirely once the account falls 15% below its highest value (10% until Nil's option 2).
# Only a human can clear this (``trading-agent reset-halt``).
MAX_DRAWDOWN_PCT = 0.15

# Flat by the close: every position is closed by this time (US/Eastern), except the overnight hold below.
FLATTEN_BY_ET = time(15, 55)

# The one exception to flat by the close (Nil, Dec 24 2026): the overnight hold may keep SPY, QQQ and IWM from
# its 15:55 buy to the next session's open. Every other strategy, and anything above these caps, is still closed by
# FLATTEN_BY_ET. Caps as shares of the sizing value below (Nil, Dec 28 2026: "We should let it grow"; these lines
# approved: "Yes"): a third of it a fund, all of it in all (no borrowing). At $100,000: today's $33,333 and $100,000.
OVERNIGHT_STRATEGY = "overnight_hold"
OVERNIGHT_SYMBOLS = frozenset({"SPY", "QQQ", "IWM"})
OVERNIGHT_MAX_SHARE_PER_SYMBOL = 1 / 3
OVERNIGHT_MAX_SHARE_TOTAL = 1.0

# The sizing value: what sizes grow with (Nil, Dec 28 2026, these lines approved: "Yes"). It is SIZING_BASE_EQUITY
# unless a person has signed growth on for a strategy; then it is the account's value at the prior close, read once at the
# session start, never more than SIZING_EQUITY_MAX_JUMP above our own last recorded end-of-day value (the smaller
# one is used, with an alert), and SIZING_BASE_EQUITY when there is no usable reading.
SIZING_BASE_EQUITY = 100_000.0
SIZING_EQUITY_MAX_JUMP = 0.10

# Paper trading only. The live broker refuses any other endpoint.
ALPACA_PAPER_URL = "https://paper-api.alpaca.markets"

# Absolute caps enforced by the risk gate on every order, whatever the settings file says.
# They sit at or above the top of each tunable range, so a bad settings file or a buggy
# strategy still cannot exceed them.
HARD_MAX_RISK_PER_TRADE_USD = 150.0
# The one higher cap (Nil, Dec 24 2026: option 2): a strategy whose own risk share a person has signed above 1
# (only the QQQ pair has one), 0.2% of the sizing value a trade plus 5% for fills ($210 at $100,000). Every other
# trade keeps the $150 cap above.
HARD_MAX_RISK_SIGNED_SHARE_PCT = 0.0021
HARD_MAX_NOTIONAL_PER_TRADE = 100_000.0
# A strategy signed to grow may hold up to the whole sizing value in one trade ($100,000 at $100,000); every other
# trade keeps the $100,000 cap above.
HARD_MAX_NOTIONAL_SHARE_GROWING = 1.0
HARD_MAX_OPEN_POSITIONS = 6
HARD_MAX_TRADES_PER_DAY = 30

LOCKED_NAMES = frozenset(
    {"DAILY_LOSS_LIMIT_PCT", "MAX_DRAWDOWN_PCT", "FLATTEN_BY_ET", "ALPACA_PAPER_URL",
     "HARD_MAX_RISK_PER_TRADE_USD", "HARD_MAX_NOTIONAL_PER_TRADE", "HARD_MAX_OPEN_POSITIONS",
     "HARD_MAX_TRADES_PER_DAY", "OVERNIGHT_STRATEGY", "OVERNIGHT_SYMBOLS", "DAY_STOP_COUNTS_OVERNIGHT_HOLD",
     "OVERNIGHT_MAX_SHARE_PER_SYMBOL", "OVERNIGHT_MAX_SHARE_TOTAL"}
)
LOCKED_NAMES = LOCKED_NAMES | {"HARD_MAX_RISK_SIGNED_SHARE_PCT"}   # option 2: the QQQ pair's own cap
LOCKED_NAMES = LOCKED_NAMES | {"SIZING_BASE_EQUITY", "SIZING_EQUITY_MAX_JUMP", "HARD_MAX_NOTIONAL_SHARE_GROWING"}


@dataclass
class GuardState:
    """Persisted between runs (state store in live, in memory in backtests)."""

    high_water_mark: float
    day: str | None = None
    day_start_equity: float | None = None
    day_halted: bool = False
    day_halt_reason: str = ""
    halted: bool = False  # permanent until a human resets it
    night_usd: float = 0.0  # the overnight hold's night result today (left out of the day stop when so set)
    halt_reason: str = ""
    events: list = field(default_factory=list)


class RiskGuard:
    """Enforces the guardrails. Pure logic, no I/O."""

    def __init__(self, state: GuardState):
        self.state = state

    @classmethod
    def fresh(cls, equity: float) -> "RiskGuard":
        return cls(GuardState(high_water_mark=equity))

    # -- day lifecycle ---------------------------------------------------------------------
    def start_day(self, day: str, equity: float) -> None:
        if self.state.day == day:
            return
        self.state.day = day
        self.state.day_start_equity = equity
        self.state.day_halted = False
        self.state.day_halt_reason = ""
        self.state.night_usd = 0.0

    def set_night_result(self, usd: float) -> None:
        """The overnight hold's result for last night (its shares from the prior close to the sale at the open)."""
        self.state.night_usd = float(usd)

    # -- checks ----------------------------------------------------------------------------
    @property
    def daily_loss_limit_usd(self) -> float:
        assert self.state.day_start_equity is not None, "start_day() not called"
        return self.state.day_start_equity * DAILY_LOSS_LIMIT_PCT

    def day_pnl(self, equity: float) -> float:
        """The day's result for the 1% day stop: the account since the prior close, less the overnight hold's night
        when DAY_STOP_COUNTS_OVERNIGHT_HOLD is False."""
        assert self.state.day_start_equity is not None, "start_day() not called"
        night = 0.0 if DAY_STOP_COUNTS_OVERNIGHT_HOLD else float(getattr(self.state, "night_usd", 0.0) or 0.0)
        return equity - self.state.day_start_equity - night

    def update(self, equity: float, ts_label: str = "") -> bool:
        """Feed the latest account value. Returns True if trading must stop now (flatten)."""
        if equity > self.state.high_water_mark:
            self.state.high_water_mark = equity
        if not self.state.halted and equity <= self.state.high_water_mark * (1 - MAX_DRAWDOWN_PCT):
            self.state.halted = True
            self.state.halt_reason = (
                f"Account {equity:,.2f} is {MAX_DRAWDOWN_PCT:.0%} below its high "
                f"{self.state.high_water_mark:,.2f}. Trading stopped until a person resets it."
            )
            self.state.events.append({"ts": ts_label, "event": "max_drawdown_halt", "equity": equity})
        if (
            self.state.day_start_equity is not None
            and not self.state.day_halted
            and self.day_pnl(equity) <= -self.daily_loss_limit_usd
        ):
            self.state.day_halted = True
            self.state.day_halt_reason = (
                f"Day loss {self.day_pnl(equity):,.2f} reached the 1% limit "
                f"({self.daily_loss_limit_usd:,.2f}). No more trades today."
            )
            self.state.events.append({"ts": ts_label, "event": "daily_loss_halt", "equity": equity})
        return self.must_flatten

    @property
    def must_flatten(self) -> bool:
        return self.state.halted or self.state.day_halted

    def can_open(self, equity: float, open_risk_usd: float, new_risk_usd: float) -> tuple[bool, str]:
        """A new trade is allowed only if hitting every stop at once would stay inside the day limit."""
        if self.state.halted:
            return False, "halted (max drawdown)"
        if self.state.day_halted:
            return False, "halted for the day (daily loss)"
        worst_case = self.day_pnl(equity) - open_risk_usd - new_risk_usd
        if worst_case <= -self.daily_loss_limit_usd:
            return False, "worst case of open stops would breach the daily loss limit"
        return True, ""

    def reset_halt(self, equity: float, who: str) -> None:
        """Human-only. Clears the drawdown halt and restarts the high-water mark from today."""
        self.state.halted = False
        self.state.halt_reason = ""
        self.state.high_water_mark = equity
        self.state.events.append({"event": "halt_reset", "by": who, "equity": equity})
