"""Nil's five signed-off lessons from Dec 14-16 (his words, Dec 16: "all 5 are signed off by me").

1. One index bet per direction: REMOVED Dec 22 2026 at Nil's request (not his rule).
2. Lock in profit: once the best open profit reaches lock_from_r x the risk budget, the stop
   keeps lock_keep_pct of it.
3. Fill drift: a fill that used more than 40% of the stop room closes at the next bar.
4. Costs: skip a trade whose round-trip costs are over 10% of its risk budget.
5. Scheduled releases: no new entries from 30 min before to 10 min after (UNG on Thursday's
   EIA gas storage, XLE on Wednesday's EIA oil, every ETF in the groups a calendar event moves).
None of them can add risk; the review can't loosen them.
"""
from datetime import datetime, timezone

from trading_agent import params
from trading_agent.engine import Engine, MAX_COST_SHARE
from trading_agent.guardrails import GuardState, RiskGuard
from trading_agent.models import EnterAction, OpenTrade, Side, Signal
from trading_agent.trade_manager import update_stop

UTC = timezone.utc


def _engine(day="2026-12-17"):
    eng = Engine(params.default_params(), RiskGuard(GuardState(high_water_mark=100_000)), bar_minutes=5)
    eng.start_day(day, 100_000)
    return eng


def _et(day, hh, mm):  # December: ET = UTC-5
    y, m, d = map(int, day.split("-"))
    return datetime(y, m, d, hh + 5, mm, tzinfo=UTC)


# -- 5. scheduled releases --------------------------------------------------------------------
def test_ung_waits_around_thursday_gas_storage():
    eng = _engine("2026-12-17")  # Thursday
    assert eng._news_block("UNG", _et("2026-12-17", 10, 0)) is not None
    assert eng._news_block("UNG", _et("2026-12-17", 10, 40)) is not None
    assert eng._news_block("UNG", _et("2026-12-17", 9, 55)) is None
    assert eng._news_block("UNG", _et("2026-12-17", 10, 45)) is None
    assert eng._news_block("SPY", _et("2026-12-17", 10, 30)) is None


def test_xle_waits_around_wednesday_oil_inventories():
    eng = _engine("2026-12-16")  # Wednesday
    assert eng._news_block("XLE", _et("2026-12-16", 10, 25)) is not None
    assert eng._news_block("UNG", _et("2026-12-16", 10, 25)) is None


def test_calendar_event_covers_its_groups_and_replays():
    eng = _engine("2026-12-18")
    eng.set_events([{"time": "08:30", "name": "CPI", "groups": ["equity_index"], "impact": "high"}])
    assert eng._news_block("SPY", _et("2026-12-18", 8, 35)) is not None
    assert eng._news_block("GLD", _et("2026-12-18", 8, 35)) is None
    assert "set_events" in open(__import__("trading_agent.engine", fromlist=["x"]).__file__).read()


# -- 1. one index bet per direction: REMOVED Dec 22 at Nil's request ---------------------------
def test_index_etfs_may_each_trade_the_same_direction():
    from trading_agent import engine as E
    assert E.INDEX_CLUSTER == ()
    eng = _engine()
    eng.pending["SPY"] = EnterAction("SPY", Side.LONG, 10, 600.0, "orb_placeholder", "test")
    assert eng._cluster_block("QQQ", Side.LONG) is None
    assert eng._cluster_block("IWM", Side.LONG) is None
    assert eng._cluster_block("QQQ", Side.SHORT) is None


# -- 4. costs ---------------------------------------------------------------------------------
def test_trade_whose_costs_eat_over_10_percent_of_budget_is_skipped():
    eng = _engine()
    ts = _et("2026-12-17", 11, 0)
    tight = Signal("UNG", Side.LONG, 14.90, "test", "orb_placeholder")  # ~0.1 stop on a $15 fund
    assert eng._size_signal(tight, 15.0, ts, 0.05, 100_000) is None
    assert "round-trip costs" in eng.rejections[-1]["why"]
    roomy = Signal("SPY", Side.LONG, 598.0, "test", "orb_placeholder")
    assert eng._size_signal(roomy, 600.0, ts, 1.0, 100_000) is not None
    assert MAX_COST_SHARE == 0.10


# -- 3. fill drift ----------------------------------------------------------------------------
def test_fill_that_used_most_of_the_stop_room_closes_next_bar():
    eng = _engine()
    ts = _et("2026-12-17", 11, 0)
    act = eng._size_signal(Signal("SPY", Side.LONG, 598.0, "test", "orb_placeholder"), 600.0, ts, 1.0, 100_000)
    eng.pending["SPY"] = act
    t = eng.on_entry_fill("SPY", 599.0, act.qty, ts)  # filled ~half way to the stop
    assert t.close_reason and "stop room" in t.close_reason
    eng2 = _engine()
    act2 = eng2._size_signal(Signal("SPY", Side.LONG, 598.0, "test", "orb_placeholder"), 600.0, ts, 1.0, 100_000)
    eng2.pending["SPY"] = act2
    t2 = eng2.on_entry_fill("SPY", 600.01, act2.qty, ts)
    assert t2.close_reason is None


# -- 2. lock in profit --------------------------------------------------------------------------
def _long(qty=100):
    ts = datetime(2026, 12, 17, 16, 0, tzinfo=UTC)
    return OpenTrade("SPY", Side.LONG, qty, 100.0, ts, 99.0, 99.0, "orb_placeholder", "t", 100.0)


def test_stop_keeps_half_the_best_profit_past_one_r():
    exits = dict(_engine().exits_for("SPY"))
    assert exits["lock_from_r"] == 1.0 and exits["lock_keep_pct"] == 0.5
    t = _long()
    new = update_stop(t, 102.0, 101.6, 2.0, exits)  # best open profit $200, past 1R ($100)
    assert new is not None and new >= 101.0 - 1e-9
    off = dict(exits, lock_from_r=0.0)
    t2 = _long()
    new2 = update_stop(t2, 102.0, 101.6, 2.0, off)
    assert new2 is None or new2 < 101.0


def test_review_cannot_change_the_lock():
    assert "lock_from_r" in params.HUMAN_ONLY_EXITS and "lock_keep_pct" in params.HUMAN_ONLY_EXITS
