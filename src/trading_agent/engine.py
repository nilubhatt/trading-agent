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
3. No open trade: check the market is moving enough to trade this ETF (``sit_out.py``, Nil's
   rule that we don't need to trade every day); ask the symbol's strategies for a signal; size
   it to the risk budget; reject it if the stop is too tight, a limit is hit, or the guardrails
   say no.

Every action then goes through the risk gate (``risk_gate.py``) at the broker boundary,
which re-checks the hard limits in plain code before anything reaches a broker.
"""

from __future__ import annotations

import functools
import json
from dataclasses import asdict, is_dataclass, replace
from datetime import datetime, time, timedelta
from enum import Enum

from . import features as features_mod
from . import guardrails
from . import rulebook as rulebook_mod
from .clock import et_time, minutes_since_open, parse_hhmm, session_day
from .guardrails import RiskGuard
from .indicators import RollingATR, SessionVWAP
from .models import (
    Action, Bar, ClosedTrade, EnterAction, ExitAction, MoveStopAction, OpenTrade, Side, Signal,
)
from .sizing import entry_slip_per_share, risk_usd, shares_for_risk
from .universe import round_trip_cost_per_share
from . import chop, sit_out
from .strategies import BarContext, registry
from .params import resolve
from .trade_manager import update_stop
from .universe import UNIVERSE, costs_for, group_of, sell_fees

# -- Lessons Nil signed off on Dec 16 (live from Dec 17). Fixed in code: the nightly review
# cannot loosen them. See knowledge-base/rules/lessons-dec-16.md.
# 1. REMOVED Dec 22 2026 at Nil's request: the "one index bet per direction" limit was not his
#    rule (I wrote it from a Dec 16 lesson after his sign-off). SPY, QQQ and IWM may each hold a
#    trade the same way at once. An empty tuple keeps _cluster_block as a no-op; the 1% daily
#    stop and the rest of the risk gate are unchanged.
INDEX_CLUSTER: tuple[str, ...] = ()
# 3. A fill that already used this share of the stop room (price moved toward the stop before
#    the fill) leaves a stop too tight to survive noise: the trade is closed at the next bar.
MAX_FILL_DRIFT = 0.40
# 4. Skip a trade whose round-trip costs (spread, stop slippage, fees) would eat more than this
#    share of its risk budget.
MAX_COST_SHARE = 0.10
# 5. No new entries in an ETF from this long before a scheduled release that moves it to this
#    long after.
NEWS_BEFORE_MIN = 30
NEWS_AFTER_MIN = 10

PRIOR_DAYS_KEPT = 10  # sessions of daily open/high/low/close kept for strategies (live seeds ~14)


def daily_ohlc(bars) -> dict:
    """One session's regular-hours bars (oldest first) -> its day, open, high, low and close."""
    return {"day": session_day(bars[0].ts), "open": bars[0].open, "high": max(b.high for b in bars),
            "low": min(b.low for b in bars), "close": bars[-1].close}


def prior_days_from_bars(bars, before_day: str) -> dict[str, list[dict]]:
    """5-minute bars -> completed regular sessions per symbol before ``before_day``, oldest first.
    The live runner uses this so its prior-day levels match what a backtest builds."""
    start, end = parse_hhmm("09:30"), parse_hhmm("16:00")
    by: dict[str, dict[str, list]] = {}
    for b in sorted(bars, key=lambda b: b.ts):
        if not (start <= et_time(b.ts) < end):
            continue
        d = session_day(b.ts)
        if d < before_day:
            by.setdefault(b.symbol, {}).setdefault(d, []).append(b)
    return {s: [daily_ohlc(v) for _, v in sorted(days.items())][-PRIOR_DAYS_KEPT:] for s, days in by.items()}


def _plain(o):
    if is_dataclass(o) and not isinstance(o, type):
        return asdict(o)
    if isinstance(o, Enum):
        return o.value
    if isinstance(o, datetime):
        return o.isoformat()
    return str(o)


def normalize(out) -> str:
    """A stable text form of an engine call's result, for the replay check."""
    return json.dumps(out, default=_plain, sort_keys=True)


def _journaled(fn):
    """Record the call's inputs and result when the engine's journal is on (live sessions), so the
    replay check can feed the same inputs to the start-of-day engine and compare every result.
    Nested calls (one journaled method calling another) are recorded once, at the outside."""
    name = fn.__name__

    @functools.wraps(fn)
    def wrapper(self, *args, **kwargs):
        j = getattr(self, "journal", None)
        if j is None or getattr(self, "_depth", 0):
            return fn(self, *args, **kwargs)
        self._depth = 1
        try:
            out = fn(self, *args, **kwargs)
        finally:
            self._depth = 0
        j.append({"m": name, "a": args, "k": kwargs, "o": normalize(out)})
        return out

    return wrapper


class Engine:
    """``params`` is the full schema-2 settings file. Each symbol gets its own resolved
    settings (``params.resolve``): its group's exits with any symbol override, and only the
    strategies that are enabled AND approved for it. ``symbols`` limits the engine to some
    instruments (used to backtest one group at a time)."""

    def __init__(self, params: dict, guard: RiskGuard, bar_minutes: int = 5,
                 symbols: list[str] | tuple[str, ...] | None = None, rulebook: dict | None = None,
                 record_decisions: bool = False):
        self.params = params
        self.account = params["account"]
        # The sizing value (guardrails.SIZING_*): only strategies a person signed to grow use it; set each morning
        self.sizing_equity = guardrails.SIZING_BASE_EQUITY
        self.guard = guard
        self.bar = timedelta(minutes=bar_minutes)
        self.no_entries_after = parse_hhmm(self.account["no_new_entries_after"])
        self.early_flatten = None   # set by set_early_close() on an early-close day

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
        self.ranges = {s: sit_out.RangeHistory() for s in self.symbols}
        # Completed regular sessions (open, high, low, close), oldest first, so strategies can use
        # levels such as the prior day's high and low. In a backtest the engine builds them from the
        # bars it saw; live, the runner seeds them from the same 5-minute history (seed_prior_days).
        self.prior_days: dict[str, list[dict]] = {s: [] for s in self.symbols}
        # Morning market-bias floors per symbol (premarket.py). They can only raise min_pace.
        self.bias_floor: dict[str, float] = {}
        self.trend_dir: dict[str, str] = {}     # multi-day trend per symbol where the trend filter is on
        self.morning: dict[str, dict] = {}      # morning market bias per symbol (input for strategies)
        self.regime: dict[str, str] = {}        # "trend" or "range" per symbol today (strategy selector)
        # Today's movement status per symbol, for the journal and the evening report.
        self.movement: dict[str, dict] = {}
        self.last_price: dict[str, float] = {}
        self.last_equity: float = guard.state.high_water_mark

        self.open_trades: dict[str, OpenTrade] = {}
        self.pending: dict[str, EnterAction] = {}
        self.closed: list[ClosedTrade] = []
        self.rejections: list[dict] = []
        self.entry_context: dict[str, dict] = {}  # symbol -> the inputs behind a pending entry
        self.exit_context: dict[str, dict] = {}   # symbol -> the inputs behind an exit the engine asked for
        self.day: str | None = None
        self.trades_today = 0
        self.news_windows: dict[str, list[tuple[int, int, str]]] = {}  # symbol -> (from_min, to_min, name), ET minutes

        # Rule tables (rulebook.py): which strategies may trade, decided by a signed table lookup.
        # The built-in default allows every enabled strategy at full size (unchanged behavior).
        rb = rulebook if rulebook is not None else rulebook_mod.default_rulebook(params)
        rulebook_mod.validate(rb, params)
        self.rulebook = rb
        self.rulebook_hash = rulebook_mod.digest(rb)
        self.group = {s: group_of(s) for s in self.symbols}
        # Decision log: one record per ETF per bar (features, rule, versions, signals, actions).
        self.record_decisions = record_decisions
        self.decisions: list[dict] = []
        self.tick_now: datetime | None = None  # set by the live runner each tick, to measure lag
        # Input journal for the replay check (None = off; the live runner turns it on).
        self.journal: list[dict] | None = None
        self._depth = 0

    def exits_for(self, symbol: str) -> dict:
        """Exit settings for one symbol, plus the account risk budget the trail rules use."""
        return {**self.settings[symbol]["exits"], "risk_per_trade_usd": self.settings[symbol]["risk_per_trade_usd"]}

    def risk_for(self, symbol: str) -> float:
        return self.settings[symbol]["risk_per_trade_usd"]

    def max_notional_for(self, symbol: str, strategy: str) -> float:
        """The settings' per-trade cap, grown for a growing strategy and never above the locked caps."""
        if not self.grows(symbol, strategy):
            return float(self.account["max_notional_per_trade"])
        return min(float(self.account["max_notional_per_trade"]) * self.growth(symbol, strategy),
                   guardrails.HARD_MAX_NOTIONAL_SHARE_GROWING * self.sizing_value(symbol, strategy))

    def set_sizing_equity(self, value: float) -> None:
        """Once a day, before trading (sizing_equity.compute): what growing strategies are sized from."""
        self.sizing_equity = float(value)

    def grows(self, symbol: str, strategy: str) -> bool:
        """A person signed this strategy to grow with the account (grow_with_account = 1)."""
        strat = next((x for x in self.strategies.get(symbol, []) if x.name == strategy), None)
        return bool(strat is not None and "grow_with_account" in getattr(strat, "param_space", {})
                    and int(strat.p.get("grow_with_account", 0) or 0) == 1)

    def growth(self, symbol: str, strategy: str) -> float:
        """How much bigger (or smaller) than at the base a growing strategy trades; 1.0 for every other one."""
        if not self.grows(symbol, strategy):
            return 1.0
        return float(getattr(self, "sizing_equity", guardrails.SIZING_BASE_EQUITY)) / guardrails.SIZING_BASE_EQUITY

    def sizing_value(self, symbol: str, strategy: str) -> float:
        """The sizing value for this strategy: the account's (checked) value if it grows, else the base."""
        if not self.grows(symbol, strategy):
            return guardrails.SIZING_BASE_EQUITY
        return float(getattr(self, "sizing_equity", guardrails.SIZING_BASE_EQUITY))

    def warmup_sessions(self) -> dict[str, int]:
        """Symbol -> how many earlier sessions of 5-minute bars its strategies want before today."""
        out = {}
        for sym, strats in self.strategies.items():
            n = max((int(getattr(s, "warmup_sessions", 0) or 0) for s in strats), default=0)
            if n > 0:
                out[sym] = n
        return out

    def warm_strategies(self, bars) -> None:
        """Feed earlier sessions' 5-minute bars to the strategies that asked for them. Call before
        start_day; the live runner does, so the morning copy for the replay check already has them."""
        for sym, strats in self.strategies.items():
            mine = [b for b in bars if b.symbol == sym]
            for s in strats:
                if getattr(s, "warmup_sessions", 0) and mine:
                    s.warm_up(mine)

    # -- day lifecycle -------------------------------------------------------------------------
    @_journaled
    def start_day(self, day: str, equity: float) -> None:
        self.day = day
        self.trades_today = 0
        self.no_entries_after = parse_hhmm(self.account["no_new_entries_after"])   # an early close lasts one day
        self.early_flatten = None
        self.guard.start_day(day, equity)
        self.bias_floor = {}
        self.trend_dir = {}
        self.morning = {}
        self.regime = {}
        self.movement = {}
        from .premarket import events_for  # weekly releases are known from the date alone
        self.news_windows = {}
        self._add_events(events_for(day, None))
        for s in self.symbols:
            self.ranges[s].start_day()
            self._profiles()[s].start_day()
            self._close_prior_day(s)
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
        return self.open_trade_risk_usd() + sum(self.risk_for(s) * self._signed_share(s, self.pending[s].strategy)
                                                * self.growth(s, self.pending[s].strategy) for s in self.pending)

    def _signed_share(self, symbol: str, strategy: str) -> float:
        """A strategy's own risk share when a person signed it above 1 (only the QQQ pair); 1.0 otherwise."""
        strat = next((x for x in self.strategies.get(symbol, []) if x.name == strategy), None)
        if strat is None or "risk_share" not in getattr(strat, "param_space", {}):
            return 1.0
        return max(1.0, float(strat.p.get("risk_share", 1.0) or 1.0))

    @_journaled
    def check_guard(self, equity: float, ts: datetime) -> list[Action]:
        """Call once per timestamp with the marked account value. Flattens everything on a breach."""
        self.last_equity = equity
        if self.guard.update(equity, ts.isoformat()):
            return self.flatten_all(self.guard.state.halt_reason or self.guard.state.day_halt_reason)
        return []

    @_journaled
    def set_early_close(self, close_hhmm: str) -> None:
        """An early-close day (the exchange closes before 16:00, e.g. 13:00 on Christmas Eve): no new entries in the
        last 30 minutes and every position flat 5 minutes before the close. Only ever earlier than the normal times
        (guardrails.FLATTEN_BY_ET and no_new_entries_after); ordinary days never call this."""
        h, m = (int(x) for x in close_hhmm.split(":"))
        close_min = h * 60 + m
        flat = time((close_min - 5) // 60, (close_min - 5) % 60)
        cutoff = time((close_min - 30) // 60, (close_min - 30) % 60)
        self.early_flatten = min(flat, guardrails.FLATTEN_BY_ET)
        self.no_entries_after = min(self.no_entries_after, cutoff)

    def flat_time(self):
        """When positions must be flat today: 15:55, or 5 minutes before an early close."""
        early = getattr(self, "early_flatten", None)
        return min(early, guardrails.FLATTEN_BY_ET) if early else guardrails.FLATTEN_BY_ET

    @_journaled
    def flatten_all(self, reason: str) -> list[Action]:
        self.pending.clear()
        return [ExitAction(sym, reason) for sym in list(self.open_trades)]

    # -- main entry point ------------------------------------------------------------------------
    @_journaled
    def on_bar(self, bar: Bar, equity: float) -> list[Action]:
        rec: dict | None = {} if getattr(self, "record_decisions", False) else None
        actions = self._on_bar(bar, equity, rec)
        if rec:
            rec["act"] = [_action_text(a) for a in actions]
            self.decisions.append(rec)
        return actions

    def _features(self, sym: str, bar: Bar, atr, equity: float, cache: dict) -> dict:
        if "f" not in cache:
            cache["f"] = features_mod.snapshot(self, sym, bar, atr, equity)
        return cache["f"]

    def _on_bar(self, bar: Bar, equity: float, rec: dict | None) -> list[Action]:
        sym = bar.symbol
        self.last_equity = equity
        if sym not in self.strategies:
            return []
        if self.day != session_day(bar.ts):
            raise RuntimeError("start_day() must be called before the first bar of a session")

        self.atr[sym].update(bar.high, bar.low, bar.close)
        self.vwap[sym].update(bar.high, bar.low, bar.close, bar.volume)
        self.day_bars[sym].append(bar)
        self.ranges[sym].update(bar.high, bar.low)
        self._profiles()[sym].update(chop.slot_of(et_time(bar.ts), int(self.bar.total_seconds() // 60)),
                                     bar.high, bar.low)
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
        quiet = False
        if entries_allowed:
            entries_allowed = self._moving_enough(sym, bar_end)
            quiet = not entries_allowed
        cache: dict = {}
        decision = None
        rb = getattr(self, "rulebook", None)
        if trade is None and rb is not None:
            decision = rulebook_mod.evaluate(rb, self.group[sym],
                                             lambda: self._features(sym, bar, atr, equity, cache))
            if entries_allowed and decision.block:
                entries_allowed = False
        if rec is not None:
            f = self._features(sym, bar, atr, equity, cache)
            rec.update({"t": bar_end.isoformat(), "s": sym, "rb": self.rulebook_hash,
                        "rbv": self.rulebook.get("version"), "pv": self.params.get("version"),
                        "fsv": rulebook_mod.FEATURE_SET_VERSION, "fh": features_mod.digest(f), "f": f,
                        "open": trade is not None, "row": decision.row_id if decision else None,
                        "rule": decision.reason if decision else "managing open trade",
                        "size": decision.size_mult if decision else None,
                        "shadow": decision.shadow_rows if decision else [], "ok": entries_allowed,
                        "lag_s": round((self.tick_now - bar_end).total_seconds(), 1) if self.tick_now else None})
        ctx = BarContext(
            symbol=sym, bar=bar, day_bars=self.day_bars[sym], atr=atr,
            vwap=self.vwap[sym].value, minutes_since_open=minutes_since_open(bar.ts),
            entries_allowed=entries_allowed, bias=self.morning.get(sym),
            prior_days=(getattr(self, "prior_days", None) or {}).get(sym, ()),
        )

        signals = [s.on_bar(ctx) for s in self.strategies[sym]]
        if rec is not None:
            rec["sig"] = [f"{g.strategy}:{g.side.value}" for g in signals if g is not None]
        if quiet and trade is None:
            self._log_held_back(sym, bar, atr, equity, rec)

        if trade is not None:
            return self._manage_open_trade(trade, bar, ctx, end_t)
        if not entries_allowed:
            return []
        min_q = self.settings[sym]["sit_out"]["min_setup_quality"]
        inputs = None
        for sig in signals:
            if sig is None:
                continue
            inputs = inputs or self.inputs_for(sym, bar, atr, equity)
            if decision is not None and not decision.allows(sig.strategy):
                self._reject(sig, bar.ts, f"{decision.reason} does not allow {sig.strategy}", inputs)
                continue
            off = self._wrong_regime(sym, sig.strategy)
            if off:
                self._reject(sig, bar.ts, off, inputs)
                continue
            if sig.quality is not None and sig.quality < min_q:
                self._reject(sig, bar.ts, f"setup quality {sig.quality:.2f} below {min_q:.2f}", inputs)
                continue
            wild = self._chop_block(sym, sig.side)
            if wild:
                self._reject(sig, bar.ts, wild, inputs)
                continue
            against = self._against_trend(sym, sig.side)
            if against:
                self._reject(sig, bar.ts, against, inputs)
                continue
            news = self._news_block(sym, bar_end)
            if news:
                self._reject(sig, bar.ts, news, inputs)
                continue
            cluster = self._cluster_block(sym, sig.side)
            if cluster:
                self._reject(sig, bar.ts, cluster, inputs)
                continue
            if decision is not None and (decision.size_mult != 1.0 or decision.row_id != "default"):
                inputs = {**inputs, "rule": {"row": decision.row_id, "size_mult": decision.size_mult,
                                             "rulebook": self.rulebook_hash,
                                             "rulebook_version": self.rulebook.get("version")}}
            mult = decision.size_mult if decision is not None else 1.0
            action = self._size_signal(sig, bar.close, bar.ts, atr, equity, inputs, size_mult=mult)
            if action is not None:
                self.pending[sym] = action
                return [action]
        return []

    def _log_held_back(self, sym: str, bar: Bar, atr: float, equity: float, rec: dict | None) -> None:
        """Logging only (Dec 31 2026): a signal that the quiet-market rule held back goes in the signals not taken,
        so the report no longer says "no signal" when there was one. Changes no decision."""
        why = (self.movement.get(sym) or {}).get("last_reason") or "market too quiet"
        for strat in self.strategies[sym]:
            held = getattr(strat, "held_back", None)
            if held is None:
                continue
            strat.held_back = None
            self._reject(held, bar.ts, f"held back by the quiet-market rule: {why}", self.inputs_for(sym, bar, atr, equity))
            if rec is not None:
                rec.setdefault("held", []).append(f"{held.strategy}:{held.side.value}")

    # -- the data points behind each decision (for the evening report) --------------------------
    def inputs_for(self, sym: str, bar: Bar, atr: float, equity: float) -> dict:
        """A snapshot of everything the entry checks looked at, in plain numbers."""
        m = self.movement.get(sym) or {}
        cfg = self.settings[sym]["sit_out"]
        morning = self.morning.get(sym) or {}
        trend = morning.get("trend") or {}
        conv = morning.get("conviction") or {}
        g = self.guard.state
        start = g.day_start_equity or equity
        return {
            "bar": {"start": bar.ts.isoformat(), "minutes": int(self.bar.total_seconds() // 60),
                    "open": bar.open, "high": bar.high, "low": bar.low, "close": bar.close,
                    "volume": bar.volume},
            "atr": round(atr, 4) if atr else atr,
            "vwap": round(self.vwap[sym].value, 4) if self.vwap[sym].value else None,
            "minutes_since_open": round(minutes_since_open(bar.ts)),
            "movement": m.get("last_reason", ""),
            "movement_needed": self.bias_floor.get(sym, cfg.get("min_pace")),
            "morning_bias": {k: morning.get(k) for k in ("direction", "gap_pct", "volatility", "premarket_volume")
                             if morning.get(k) is not None},
            "high_conviction": conv.get("reasons") if conv.get("high") else None,
            "trend": trend.get("direction"),
            "trend_filter": self.trend_dir.get(sym),
            "regime": self.regime.get(sym),
            "day_pnl_pct": round(equity / start - 1, 4) if start else None,
            "drawdown_pct": round(equity / g.high_water_mark - 1, 4) if g.high_water_mark else None,
            "trades_today": self.trades_today,
            "open_positions": len(self.open_trades) + len(self.pending),
        }

    # -- scheduled releases (lesson 5) ------------------------------------------------------------
    @_journaled
    def set_events(self, events: list[dict]) -> None:
        """Today's scheduled releases from the calendar (FOMC, CPI, jobs, weekly EIA): no new entries
        in the ETFs a release moves from NEWS_BEFORE_MIN before it to NEWS_AFTER_MIN after."""
        self.news_windows = {}
        self._add_events(events)

    def _add_events(self, events: list[dict]) -> None:
        for e in events or []:
            try:
                h, m = str(e.get("time", "")).split(":")
                at = int(h) * 60 + int(m)
            except ValueError:
                continue
            syms = e.get("symbols") or [s for s in UNIVERSE if group_of(s) in (e.get("groups") or [])]
            for sym in syms:
                w = (at - NEWS_BEFORE_MIN, at + NEWS_AFTER_MIN, str(e.get("name", "release")))
                lst = self.__dict__.setdefault("news_windows", {}).setdefault(sym, [])
                if w not in lst:
                    lst.append(w)

    def _news_block(self, sym: str, when: datetime) -> str | None:
        t = et_time(when)
        now = t.hour * 60 + t.minute
        for lo, hi, name in getattr(self, "news_windows", {}).get(sym, ()):
            if lo <= now <= hi:
                return f"no new entries around {name} ({NEWS_BEFORE_MIN} min before to {NEWS_AFTER_MIN} min after)"
        return None

    def _cluster_block(self, sym: str, side: Side) -> str | None:
        if sym not in INDEX_CLUSTER:
            return None
        for other in INDEX_CLUSTER:
            if other == sym:
                continue
            t = self.open_trades.get(other)
            p = self.pending.get(other)
            held = (t is not None and t.side is side) or (p is not None and p.side is side)
            if held:
                return f"{other} already carries the index bet this way (SPY, QQQ and IWM move together)"
        return None

    # -- morning bias and multi-day trend (inputs that can only make us pickier) ------------------
    @_journaled
    def set_morning(self, bias_by_symbol: dict[str, dict], trends: dict[str, dict], hot_groups: set[str]) -> None:
        """Call after ``start_day``. ``hot_groups`` have a high-impact release today."""
        from .universe import group_of

        for s in self.symbols:
            cfg = self.settings[s]
            self.morning[s] = {**(bias_by_symbol.get(s) or {}), "trend": trends.get(s)}
            if group_of(s) in hot_groups and cfg["bias"]["event_extra_pace"] > 0:
                self.bias_floor[s] = cfg["sit_out"]["min_pace"] + cfg["bias"]["event_extra_pace"]
            d = (trends.get(s) or {}).get("direction")
            if trends:
                self.regime[s] = "trend" if d in ("up", "down") else "range"
            if cfg["bias"]["trend_filter"] and d in ("up", "down"):
                self.trend_dir[s] = d

    def _wrong_regime(self, sym: str, strategy: str) -> str | None:
        regime = self.regime.get(sym)
        if regime is None:
            return None  # no daily data (backtests): every strategy runs
        for st in self.strategies[sym]:
            if st.name == strategy and "any" not in st.regimes and regime not in st.regimes:
                return f"{strategy} is for {'/'.join(st.regimes)} days; today is a {regime} day"
        return None

    def _against_trend(self, sym: str, side: Side) -> str | None:
        d = self.trend_dir.get(sym)
        if (d == "up" and side is Side.SHORT) or (d == "down" and side is Side.LONG):
            return f"against the multi-day {d} trend"
        return None

    # -- sit out wild, choppy days (Nil, Dec 17 2026; chop.py) ----------------------------------
    def _profiles(self) -> dict:
        p = getattr(self, "range_profiles", None)
        if p is None:  # engines pickled before the choppy-day filter existed
            p = self.range_profiles = {s: chop.RangeProfile() for s in self.symbols}
        return p

    def seed_profiles(self, days: dict[str, list[list[float]]]) -> None:
        """Load past sessions' range-by-time-of-day paths (live warm-up). Oldest first."""
        for sym, paths in days.items():
            if sym in self.symbols:
                self._profiles()[sym].seed(paths)

    def _chop_block(self, sym: str, side: Side) -> str | None:
        cfg = self.settings[sym]["sit_out"]
        if not cfg.get("chop_filter", False):
            return None
        prof = self._profiles()[sym]
        bars = self.day_bars[sym]
        pace = prof.ratio(len(prof.today) - 1, int(cfg["lookback_days"]), int(cfg["min_history_days"]))
        if pace is None:
            pace = (self.movement.get(sym) or {}).get("pace")
        ok, why, label = chop.check(cfg, pace, bars, 1 if side is Side.LONG else -1)
        m = self.movement.get(sym)
        if m is not None:
            m["day_kind"] = label
        return None if ok else why

    # -- sit out quiet markets ----------------------------------------------------------------
    def _moving_enough(self, sym: str, now: datetime) -> bool:
        """Nil's rule: trade an ETF only while it is moving enough. Records why for the report."""
        cfg = self.settings[sym]["sit_out"]
        ok, why, pace = sit_out.check(cfg, list(self.ranges[sym].ranges), self.ranges[sym].today,
                                      minutes_since_open(now), self.bias_floor.get(sym))
        m = self.movement.setdefault(sym, {"traded_ok": False, "first_ok": None, "best_pace": None,
                                           "last_reason": "", "checks": 0})
        m["checks"] += 1
        m["last_reason"] = why
        m["pace"], m["ok_now"], m["checked_at"] = pace, ok, now.isoformat()
        m["need"] = max(cfg.get("min_pace", 0.0), self.bias_floor.get(sym) or 0.0)
        if pace is not None and (m["best_pace"] is None or pace > m["best_pace"]):
            m["best_pace"] = pace
        if ok and not m["traded_ok"]:
            m["traded_ok"], m["first_ok"] = True, now.isoformat()
        return ok

    @_journaled
    def _close_prior_day(self, sym: str) -> None:
        bars = self.day_bars.get(sym) or []
        if not bars:
            return
        pd = getattr(self, "prior_days", None)
        if pd is None:  # engines pickled before prior days existed
            pd = self.prior_days = {s: [] for s in self.symbols}
        pd.setdefault(sym, []).append(daily_ohlc(bars))
        del pd[sym][:-PRIOR_DAYS_KEPT]

    def seed_prior_days(self, days: dict[str, list[dict]]) -> None:
        """Load completed sessions (live warm-up), oldest first, as built by ``prior_days_from_bars``."""
        for sym, rows in days.items():
            if sym in self.prior_days:
                self.prior_days[sym] = [dict(r) for r in rows][-PRIOR_DAYS_KEPT:]

    def seed_ranges(self, ranges: dict[str, list[float]]) -> None:
        """Load past sessions' daily ranges (live warm-up). Oldest first."""
        for sym, rs in ranges.items():
            if sym in self.ranges:
                self.ranges[sym].seed(rs)

    def movement_summary(self) -> dict[str, dict]:
        """Per symbol: whether it was ever moving enough to trade today, and if not, why."""
        out = {}
        for sym in self.symbols:
            m = self.movement.get(sym)
            if m is None:
                out[sym] = {"status": "not checked", "reason": "no bars reached the entry check"}
            elif m["traded_ok"]:
                out[sym] = {"status": "active", "from": m["first_ok"], "best_pace": m["best_pace"],
                            "need": m.get("need"), "checks": m["checks"]}
            else:
                out[sym] = {"status": "sat out", "reason": m["last_reason"], "best_pace": m["best_pace"],
                            "need": m.get("need"), "checks": m["checks"]}
        return out

    def _manage_open_trade(self, trade: OpenTrade, bar: Bar, ctx: BarContext, end_t) -> list[Action]:
        if end_t >= self.flat_time():
            return [ExitAction(trade.symbol, "flat by the close" if end_t >= guardrails.FLATTEN_BY_ET
                               else "flat before the early close")]
        strat = self._strategy(trade)
        hold = bool(getattr(strat, "hold_exits", False))
        why = None if hold else getattr(trade, "close_reason", None)
        if why:
            self.exit_context[trade.symbol] = {"why": why, "bar_close": bar.close,
                                               "at": (bar.ts + self.bar).isoformat()}
            return [ExitAction(trade.symbol, "fill too close to the stop")]
        if strat is not None and not strat.setup_valid(trade, ctx):
            self.exit_context[trade.symbol] = {
                "why": f"{trade.strategy} says the setup is gone", "bar_close": bar.close,
                "atr": round(ctx.atr, 4) if ctx.atr else ctx.atr,
                "vwap": round(ctx.vwap, 4) if ctx.vwap else None, "at": (bar.ts + self.bar).isoformat()}
            return [ExitAction(trade.symbol, "setup no longer valid")]
        if hold:   # tested held to the close with the stop where it started
            return []
        exits = self.exits_for(trade.symbol)
        target_r = float(exits.get("target_r") or 0.0)
        if target_r > 0 and trade.unrealized(bar.close) >= target_r * exits["risk_per_trade_usd"]:
            self.exit_context[trade.symbol] = {
                "why": f"profit target {target_r:g}x the risk budget reached", "bar_close": bar.close,
                "atr": round(ctx.atr, 4) if ctx.atr else ctx.atr, "at": (bar.ts + self.bar).isoformat()}
            return [ExitAction(trade.symbol, "profit target")]
        old_stop, was_locked = trade.stop_price, trade.locked_in
        new_stop = update_stop(trade, bar.high, bar.low, ctx.atr, exits, ctx.day_bars)
        if new_stop is not None:
            trade.stop_price = new_stop
            moves = getattr(trade, "stop_moves", None)
            if moves is not None:
                rule = "trailing" if was_locked else ("breakeven / gain locked" if trade.locked_in else "trail")
                moves.append({"at": (bar.ts + self.bar).isoformat(), "from": old_stop, "to": new_stop,
                              "price": bar.close, "best_price": trade.peak_price,
                              "atr": round(ctx.atr, 4) if ctx.atr else ctx.atr, "rule": rule})
            return [MoveStopAction(trade.symbol, new_stop, "breakeven / trail")]
        return []

    def _size_signal(self, sig, price: float, ts: datetime, atr: float, equity: float,
                     inputs: dict | None = None, size_mult: float = 1.0) -> EnterAction | None:
        half = costs_for(sig.symbol).half_spread
        est_entry = price + sig.side.sign * half
        dist = abs(est_entry - sig.stop_price)
        wrong_side = (sig.stop_price >= est_entry) if sig.side is Side.LONG else (sig.stop_price <= est_entry)
        if wrong_side:
            return self._reject(sig, ts, "stop is on the wrong side of the entry", inputs)
        if dist < self.account["min_stop_atr"] * atr:
            return self._reject(sig, ts, f"stop {dist:.3f} tighter than {self.account['min_stop_atr']} ATR", inputs)
        budget = self.risk_for(sig.symbol)
        if size_mult != 1.0:  # a rule can only scale the budget down (0 < size_mult <= 1)
            budget = budget * min(1.0, max(size_mult, 0.0))
        strat = next((s for s in self.strategies.get(sig.symbol, []) if s.name == sig.strategy), None)
        if strat is not None and "risk_share" in getattr(strat, "param_space", {}):
            # signed by a person (range checked); larger than 1.0 only for the QQQ pair, and the risk gate's
            # locked cap still applies to every order
            share = max(float(strat.p.get("risk_share", getattr(strat, "risk_mult", 1.0)) or 1.0), 0.0)
            budget = budget * share * self.growth(sig.symbol, sig.strategy)
            if share > 1.0:  # never more than the locked cap allows, so a trade is sized down, not refused
                budget = min(budget, guardrails.HARD_MAX_RISK_SIGNED_SHARE_PCT
                             * self.sizing_value(sig.symbol, sig.strategy) / 1.05)
            elif self.growth(sig.symbol, sig.strategy) != 1.0:  # growing at a share of 1 or less: the $150 cap
                budget = min(budget, guardrails.HARD_MAX_RISK_PER_TRADE_USD / 1.05)
        else:
            mult = float(getattr(strat, "risk_mult", 1.0) or 1.0)
            if mult != 1.0:  # a strategy can only ask for smaller trades
                budget = budget * min(1.0, max(mult, 0.0))
        slip = entry_slip_per_share(atr)
        max_notional = self.max_notional_for(sig.symbol, sig.strategy)
        qty = shares_for_risk(sig.symbol, est_entry, sig.stop_price, budget, max_notional, slip=slip)
        if qty <= 0:
            return self._reject(sig, ts, "size rounds to zero shares", inputs)
        trip_cost = round_trip_cost_per_share(sig.symbol, est_entry, stop_exit=True) * qty
        if trip_cost > MAX_COST_SHARE * budget:
            return self._reject(sig, ts, f"round-trip costs ${trip_cost:.2f} are over {MAX_COST_SHARE:.0%} "
                                         f"of the ${budget:.0f} risk budget", inputs)
        new_risk = risk_usd(sig.symbol, est_entry, sig.stop_price, qty)
        open_risk = self.open_risk_usd()
        ok, why = self.guard.can_open(equity, open_risk, new_risk)
        if not ok:
            return self._reject(sig, ts, why, inputs)
        self.entry_context[sig.symbol] = {
            **(inputs or {}),
            "signal": sig.reason, "strategy": sig.strategy, "side": sig.side.value,
            "quality": sig.quality, "signal_at": ts.isoformat(),
            "sizing": {"price": price, "est_entry": round(est_entry, 4), "half_spread": half,
                       "stop": sig.stop_price, "stop_distance": round(dist, 4),
                       "stop_atr": round(dist / atr, 2) if atr else None, "qty": qty,
                       "risk_usd": round(new_risk, 2), "risk_budget_usd": budget,
                       "fill_buffer": {"per_share": round(slip, 4),
                                       "risk_if_fill_that_much_worse_usd": round(risk_usd(
                                           sig.symbol, est_entry + sig.side.sign * slip, sig.stop_price, qty), 2)},
                       "notional": round(qty * est_entry, 2),
                       "max_notional": max_notional, "sizing_equity": self.sizing_value(sig.symbol, sig.strategy),
                       "open_risk_before_usd": round(open_risk, 2),
                       "spread_round_trip_usd": round(2 * half * qty, 2)},
        }
        return EnterAction(sig.symbol, sig.side, qty, sig.stop_price, sig.strategy, sig.reason)

    def _reject(self, sig, ts: datetime, why: str, inputs: dict | None = None) -> None:
        rec = {"ts": ts.isoformat(), "symbol": sig.symbol, "strategy": sig.strategy, "why": why,
               "side": sig.side.value, "signal": sig.reason}
        if inputs:
            rec["inputs"] = {k: inputs.get(k) for k in ("atr", "movement", "trend", "regime", "morning_bias",
                                                        "day_pnl_pct", "trades_today", "open_positions")}
            rec["inputs"]["price"] = (inputs.get("bar") or {}).get("close")
        self.rejections.append(rec)
        return None

    # -- signals from outside (TradingView alerts) ----------------------------------------------
    @_journaled
    def external_signal(self, symbol: str, side: Side | None, stop: float | None, strategy: str,
                        reason: str, ts: datetime, price: float | None, equity: float, *,
                        source: str = "TradingView alert", filters: bool = True,
                        max_qty: int | None = None) -> tuple[Action | None, str]:
        """Turn an outside signal into an action, under the same rules as a coded strategy.

        ``side`` None means "close the position this strategy opened". Returns (action, why); the
        risk gate still checks the action before it reaches the broker.

        ``filters=False`` (Nil's own desk orders) skips the agent's when-to-trade filters (sit-out
        and multi-day trend) but none of the limits: strategy on and approved, position and trade
        caps, entry time, guardrails, stop distance and sizing for the risk budget all still apply,
        and the risk gate checks the result. ``max_qty`` can only make the trade smaller.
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
        if filters and all(ok for ok, _ in checks):
            cfg = self.settings[symbol]["sit_out"]
            ok, why, _ = sit_out.check(cfg, list(self.ranges[symbol].ranges), self.ranges[symbol].today,
                                       minutes_since_open(ts), self.bias_floor.get(symbol))
            checks.append((ok, f"sitting out: {why}"))
            if side is not None:
                against = self._against_trend(symbol, side)
                checks.append((not against, against or ""))
        for ok, why in checks:
            if not ok:
                return None, why
        atr = self.atr[symbol].value
        if stop is None:
            stop = price - side.sign * strat.p["stop_atr_mult"] * atr
        sig = Signal(symbol, side, round(stop, 4), f"{strategy}: {reason}", strategy)
        before = len(self.rejections)
        self.last_price[symbol] = price
        last = self.day_bars[symbol][-1] if self.day_bars.get(symbol) else Bar(ts, symbol, price, price, price, price)
        inputs = {**self.inputs_for(symbol, last, atr, equity), "source": source}
        action = self._size_signal(sig, price, ts, atr, equity, inputs)
        if action is None:
            return None, self.rejections[before]["why"] if len(self.rejections) > before else "not sized"
        if max_qty is not None and 0 < int(max_qty) < action.qty:  # smaller only, so less risk
            action = replace(action, qty=int(max_qty))
            sz = self.entry_context.get(symbol, {}).get("sizing")
            if sz:
                est = sz["est_entry"]
                sz.update(qty=action.qty, risk_usd=round(risk_usd(symbol, est, action.stop_price, action.qty), 2),
                          notional=round(action.qty * est, 2), capped_by="max shares asked on the desk",
                          spread_round_trip_usd=round(2 * sz["half_spread"] * action.qty, 2))
        self.pending[symbol] = action
        return action, "sized"

    def _strategy(self, trade: OpenTrade):
        for s in self.strategies.get(trade.symbol, []):
            if s.name == trade.strategy:
                return s
        return None

    # -- broker callbacks ----------------------------------------------------------------------
    @_journaled
    def on_entry_fill(self, symbol: str, price: float, qty: int, ts: datetime) -> OpenTrade:
        action = self.pending.pop(symbol)
        side = action.side
        fees = sell_fees(price, qty) if side is Side.SHORT else 0.0
        trade = OpenTrade(
            symbol=symbol, side=side, qty=qty, entry_price=price, entry_ts=ts,
            stop_price=action.stop_price, initial_stop=action.stop_price,
            strategy=action.strategy, reason=action.reason, peak_price=price, entry_costs=fees,
        )
        ctx = getattr(self, "entry_context", {}).pop(symbol, {})
        if ctx:
            ctx["fill"] = {"price": price, "qty": qty, "at": ts.isoformat(),
                           "vs_estimate": round((price - ctx["sizing"]["est_entry"]) * side.sign, 4)}
        planned = abs((ctx.get("sizing") or {}).get("stop_distance") or 0.0)
        if planned > 0:
            used = 1.0 - (price - action.stop_price) * side.sign / planned  # share of the stop room gone
            if used > MAX_FILL_DRIFT:
                trade.close_reason = (f"fill used {used:.0%} of the stop room (over {MAX_FILL_DRIFT:.0%}); "
                                      "stop too tight to hold")
                if ctx:
                    ctx["fill"]["stop_room_used"] = round(used, 3)
        trade.context = ctx
        self.open_trades[symbol] = trade
        self.trades_today += 1
        strat = self._strategy(trade)
        if strat is not None:
            strat.on_trade_opened(trade)
        return trade

    @_journaled
    def on_entry_cancelled(self, symbol: str) -> None:
        self.pending.pop(symbol, None)
        getattr(self, "entry_context", {}).pop(symbol, None)

    @_journaled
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
        best = (t.peak_price - t.entry_price) * t.qty * t.side.sign
        closed.decision = {
            "entry": getattr(t, "context", {}) or {},
            "stop_moves": (getattr(t, "stop_moves", []) or [])[-20:],
            "exit": {"reason": reason, "price": round(price, 4), "at": ts.isoformat(),
                     "initial_stop": t.initial_stop, "final_stop": t.stop_price, "best_price": t.peak_price,
                     "best_unrealized_usd": round(best, 2), "gain_locked": t.locked_in,
                     "r_multiple": round(closed.net_pnl / initial_risk, 2) if initial_risk else None,
                     **(getattr(self, "exit_context", {}).pop(symbol, {}) or {})},
        }
        self.closed.append(closed)
        return closed


def _action_text(a) -> str:
    if isinstance(a, EnterAction):
        return f"enter {a.side.value} {a.qty} stop {a.stop_price} ({a.strategy})"
    if isinstance(a, MoveStopAction):
        return f"stop -> {a.stop_price}"
    if isinstance(a, ExitAction):
        return f"exit ({a.reason})"
    return type(a).__name__
