"""Entry and exit rules of the course-derived strategies, on hand-made bars (docs/ADDING_A_STRATEGY.md
step 6), plus the prior-session levels they read, which must be the same in a backtest and live."""

from datetime import date, datetime, timedelta, timezone

import pytest

from trading_agent import params as P
from trading_agent.backtest.simulator import run_backtest
from trading_agent.backtest.synthetic import generate
from trading_agent.engine import Engine, prior_days_from_bars
from trading_agent.guardrails import RiskGuard
from trading_agent.models import Bar, Side
from trading_agent.strategies import patterns as pt
from trading_agent.strategies import registry
from trading_agent.strategies.base import BarContext

COURSE = ["false_break_fade", "breakout_retest", "candle_at_level", "fib_pullback",
          "bollinger_third_pierce", "ma_cross_trend"]
T0 = datetime(2026, 3, 3, 14, 30, tzinfo=timezone.utc)  # 09:30 New York
PD = [{"day": "2026-03-02", "open": 99.0, "high": 101.0, "low": 98.0, "close": 100.0}]


def bar(i, o, h, l, c, v=10_000.0):
    return Bar(T0 + timedelta(minutes=5 * i), "SPY", o, h, l, c, v)


def feed(strategy, bars, atr=0.5, vwap=None, prior=PD, allowed=True):
    """Run bars through a strategy the way the engine does; return (index, signal) pairs."""
    strategy.start_day()
    out, day = [], []
    for i, b in enumerate(bars):
        day.append(b)
        ctx = BarContext("SPY", b, list(day), atr, vwap if vwap is not None else b.close,
                         5 * i, allowed, prior_days=prior)
        s = strategy.on_bar(ctx)
        if s is not None:
            out.append((i, s))
    return out


def flat(n, p=100.0, start=0):
    return [bar(start + i, p, p + 0.1, p - 0.1, p) for i in range(n)]


def test_all_course_strategies_registered_and_off_by_default():
    p = P.default_params()
    for name in COURSE:
        assert registry.exists(name)
        for g in p["groups"].values():
            assert g["strategies"][name]["enabled"] is False
            assert g["strategies"][name]["approval"] is None


def test_candle_shapes():
    assert pt.hammer(Bar(T0, "SPY", 100.0, 100.2, 99.0, 100.15))
    assert not pt.hammer(Bar(T0, "SPY", 100.0, 101.0, 99.9, 100.9))
    assert pt.shooting_star(Bar(T0, "SPY", 100.0, 101.0, 99.95, 99.97))
    assert pt.bullish_engulfing(Bar(T0, "SPY", 100.5, 100.6, 99.9, 100.0), Bar(T0, "SPY", 99.9, 100.8, 99.8, 100.7))
    assert pt.bearish_engulfing(Bar(T0, "SPY", 100.0, 100.6, 99.9, 100.5), Bar(T0, "SPY", 100.6, 100.7, 99.7, 99.8))
    assert pt.piercing(Bar(T0, "SPY", 101.0, 101.1, 99.9, 100.0), Bar(T0, "SPY", 99.9, 100.8, 99.8, 100.7))
    assert pt.dark_cloud(Bar(T0, "SPY", 100.0, 101.1, 99.9, 101.0), Bar(T0, "SPY", 101.1, 101.2, 100.2, 100.3))
    fib = pt.fib_levels(100.0, 110.0)
    assert fib[0.5] == pytest.approx(105.0) and fib[0.786] == pytest.approx(102.14)


def test_false_break_fade_shorts_a_failed_break_of_the_prior_day_high():
    s = registry.get("false_break_fade")({"use_opening_range": False}, "SPY")
    bars = flat(3, 100.8) + [bar(3, 100.8, 101.4, 100.7, 101.2),  # poke above 101.0
                             bar(4, 101.2, 101.3, 100.6, 100.7)]  # closes back below
    sig = feed(s, bars)
    assert len(sig) == 1 and sig[0][0] == 4
    assert sig[0][1].side is Side.SHORT
    assert sig[0][1].stop_price == pytest.approx(101.4 + 0.2 * 0.5)
    assert "prior-day high" in sig[0][1].reason


def test_false_break_fade_ignores_a_break_that_holds():
    s = registry.get("false_break_fade")({"use_opening_range": False, "confirm_bars": 2}, "SPY")
    bars = flat(3, 100.8) + [bar(3 + i, 101.2, 101.5, 101.1, 101.3) for i in range(4)] \
        + [bar(7, 101.3, 101.3, 100.5, 100.6)]
    assert feed(s, bars) == []


def test_false_break_fade_exits_when_price_reclaims_the_level():
    s = registry.get("false_break_fade")({"use_opening_range": False}, "SPY")
    bars = flat(3, 100.8) + [bar(3, 100.8, 101.4, 100.7, 101.2), bar(4, 101.2, 101.3, 100.6, 100.7)]
    feed(s, bars)
    s.on_trade_opened(None)
    hi = bar(5, 100.7, 101.4, 100.7, 101.3)
    ctx = BarContext("SPY", hi, bars + [hi], 0.5, 101.0, 25, False, prior_days=PD)
    assert s.setup_valid(None, ctx) is False


def test_breakout_retest_buys_the_retest_that_holds():
    s = registry.get("breakout_retest")({"use_opening_range": False}, "SPY")
    bars = flat(3, 100.8) + [bar(3, 100.8, 101.4, 100.8, 101.3),  # close 0.3 above 101 (> 0.2 ATR)
                             bar(4, 101.3, 101.5, 101.2, 101.4),
                             bar(5, 101.4, 101.4, 101.05, 101.1),  # pulls back near 101, bearish
                             bar(6, 101.1, 101.4, 101.02, 101.35)]  # touches 101.02, bullish close
    sig = feed(s, bars, vwap=100.5)
    assert [i for i, _ in sig] == [5] or [i for i, _ in sig] == [6]
    i, g = sig[0]
    assert g.side is Side.LONG and g.stop_price < 101.0


def test_breakout_retest_skips_a_failed_breakout():
    s = registry.get("breakout_retest")({"use_opening_range": False}, "SPY")
    bars = flat(3, 100.8) + [bar(3, 100.8, 101.4, 100.8, 101.3), bar(4, 101.3, 101.3, 100.5, 100.6),
                             bar(5, 100.6, 101.2, 100.6, 101.15)]
    assert feed(s, bars, vwap=100.0) == []


def test_candle_at_level_needs_a_level_a_move_in_and_confluence():
    s = registry.get("candle_at_level")({"use_vwap_level": False}, "SPY")
    fall = [bar(i, 100.0 - 0.15 * i, 100.05 - 0.15 * i, 99.85 - 0.15 * i, 99.87 - 0.15 * i) for i in range(12)]
    last = fall[-1].close
    # hammer whose low tags the prior-day low (98.0), on heavy volume
    ham = bar(12, last, last + 0.05, 97.95, last + 0.03, v=40_000)
    sig = feed(s, fall + [ham], vwap=99.5)
    assert sig and sig[-1][1].side is Side.LONG and "hammer" in sig[-1][1].reason
    assert "prior-day low" in sig[-1][1].reason
    # same candle, normal volume and no second level: no trade
    s2 = registry.get("candle_at_level")({"use_vwap_level": False}, "SPY")
    ham2 = bar(12, last, last + 0.05, 97.95, last + 0.03, v=10_000)
    assert feed(s2, fall + [ham2], vwap=99.5) == []


def test_fib_pullback_buys_a_confirmed_pullback_and_stops_beyond_786():
    s = registry.get("fib_pullback")({}, "SPY")
    up = [bar(i, 100 + 0.5 * i, 100.6 + 0.5 * i, 99.9 + 0.5 * i, 100.5 + 0.5 * i) for i in range(8)]  # 99.9 -> 104.1
    hi = up[-1].high
    down = [bar(8, 104.0, 104.0, 103.0, 103.1), bar(9, 103.1, 103.2, 102.0, 102.1)]  # into the 38-62% zone
    conf = bar(10, 102.1, 103.4, 102.0, 103.3)  # bullish, closes above the prior bar's high
    sig = feed(s, up + down + [conf], atr=0.5)
    assert sig and sig[-1][1].side is Side.LONG
    lo, move = 99.9, hi - 99.9
    assert sig[-1][1].stop_price == pytest.approx(round(hi - 0.786 * move - 0.1, 2), abs=0.01)


def test_bollinger_third_pierce_fades_the_third_spike():
    s = registry.get("bollinger_third_pierce")({"bb_bars": 10, "bb_sd": 2.0}, "SPY")
    bars = flat(10, 100.0)
    i = 10
    for k, ext in enumerate((100.6, 100.9, 101.3)):
        bars.append(bar(i, 100.05, ext, 100.0, 100.1)); i += 1   # pierce (wick beyond the band)
        bars.append(bar(i, 100.06, 100.06, 100.04, 100.05)); i += 1  # back inside, above the middle band
    sig = feed(s, bars)
    assert sig, "third pierce should trigger"
    assert sig[-1][1].side is Side.SHORT


def test_ma_cross_trend_needs_the_multi_day_trend():
    up_days = [{"day": f"2026-02-{20 + k}", "open": 90 + k, "high": 91 + k, "low": 89 + k, "close": 90.0 + k}
               for k in range(6)]
    down_days = list(reversed([dict(d, close=96.0 - k) for k, d in enumerate(up_days)]))
    dip = [bar(i, 100 - 0.1 * i, 100.05 - 0.1 * i, 99.85 - 0.1 * i, 99.9 - 0.1 * i) for i in range(14)]
    turn = [bar(14 + k, 98.6 + 0.3 * k, 99.0 + 0.3 * k, 98.5 + 0.3 * k, 98.95 + 0.3 * k) for k in range(4)]
    s = registry.get("ma_cross_trend")({}, "SPY")
    sig = feed(s, dip + turn, vwap=98.0, prior=up_days)
    assert sig and sig[0][1].side is Side.LONG
    s2 = registry.get("ma_cross_trend")({}, "SPY")
    assert feed(s2, dip + turn, vwap=98.0, prior=[dict(d, close=100.0 - i) for i, d in enumerate(up_days)]) == []
    assert down_days  # (kept for readability of the case above)


@pytest.mark.parametrize("name", COURSE)
def test_no_signal_when_entries_are_not_allowed(name):
    s = registry.get(name)({}, "SPY")
    bars = generate(["SPY"], date(2024, 1, 2), 1)
    assert feed(s, bars, allowed=False) == []


def test_prior_days_match_between_backtest_and_live_seed():
    bars = generate(["SPY", "QQQ"], date(2024, 1, 2), 15)
    days = sorted({b.ts.date() for b in bars})
    p = P.default_params()
    seen = {}

    def grab(engine, day):
        seen[day] = {s: [dict(r) for r in engine.prior_days[s]] for s in engine.symbols}

    run_backtest(bars, p, on_day_start=grab)
    last = max(seen)
    live = prior_days_from_bars(bars, last)
    assert live["SPY"] == seen[last]["SPY"] and live["QQQ"] == seen[last]["QQQ"]
    assert len(live["SPY"]) == 10 and len(days) == 15
    # seeding a fresh engine (what the live runner does) gives the same levels
    e = Engine(p, RiskGuard.fresh(100_000.0))
    e.start_day(last, 100_000.0)
    e.seed_prior_days(live)
    assert e.prior_days["SPY"] == seen[last]["SPY"]


@pytest.mark.parametrize("name", COURSE)
def test_each_strategy_trades_safely_in_a_backtest(name):
    """Enabled on its own on synthetic data: every trade within the risk budget and flat by the close."""
    p = P.default_params()
    for g in p["groups"].values():
        for n, st in g["strategies"].items():
            st["enabled"] = n == name
            st["approval"] = {"by": "test", "on": "2026-12-14"} if n == name else None
    bars = generate(["SPY", "QQQ", "IWM"], date(2024, 1, 2), 40, seed=3)
    r = run_backtest(bars, p, symbols=["SPY", "QQQ", "IWM"])
    for t in r.trades:
        assert t.strategy == name
        assert t.initial_risk_usd <= 100 * 1.2
        assert str(t.entry_ts)[:10] == str(t.exit_ts)[:10]


def test_bollinger_track_survives_a_reset_while_still_outside_the_band():
    from trading_agent.strategies.course import BollingerThirdPierce
    s = BollingerThirdPierce({k: v.default for k, v in BollingerThirdPierce.param_space.items()}, "XLE")
    s.start_day()
    st = {"n": 0, "ext": None, "in": True}  # still outside after a signal reset the count
    s._track(st, True, 101.0, lambda a, c: a > c)
    assert st["ext"] == 101.0


def test_fib_pullback_trend_only_trades_with_the_daily_trend():
    from trading_agent.strategies.own import daily_trend
    up_days = [{"day": f"d{i}", "open": 90 + i, "high": 91 + i, "low": 89 + i, "close": 90 + i} for i in range(10)]
    down_days = [dict(d, close=110 - i) for i, d in enumerate(up_days)]
    flat = [dict(d, close=100.0) for d in up_days]
    assert daily_trend(up_days) == 1 and daily_trend(down_days) == -1 and daily_trend(flat) == 0
    assert daily_trend(up_days[:5]) == 0  # not enough sessions: no trades
    up = [bar(i, 100 + 0.5 * i, 100.6 + 0.5 * i, 99.9 + 0.5 * i, 100.5 + 0.5 * i) for i in range(8)]
    down = [bar(8, 104.0, 104.0, 103.0, 103.1), bar(9, 103.1, 103.2, 102.0, 102.1)]
    conf = bar(10, 102.1, 103.4, 102.0, 103.3)
    base = feed(registry.get("fib_pullback")({}, "SPY"), up + down + [conf], atr=0.5)
    assert base and base[-1][1].side is Side.LONG
    s = registry.get("fib_pullback_trend")
    assert feed(s({}, "SPY"), up + down + [conf], atr=0.5, prior=up_days)[-1][1].side is Side.LONG
    assert feed(s({}, "SPY"), up + down + [conf], atr=0.5, prior=down_days) == []
    assert feed(s({}, "SPY"), up + down + [conf], atr=0.5, prior=flat) == []
    assert not s.enabled_by_default
