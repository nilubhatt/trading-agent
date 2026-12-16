"""The paper-only climax-range fade (strategies/climax_range.py) on hand-made 5-minute bars."""

from datetime import datetime, timedelta, timezone

from trading_agent.models import Bar, Side
from trading_agent.strategies.base import BarContext
from trading_agent.strategies.climax_range import ClimaxRangeFade
from trading_agent import params as params_mod

OPEN = datetime(2026, 12, 15, 14, 30, tzinfo=timezone.utc)  # 09:30 New York


def _run(rows, allowed=True):
    s = ClimaxRangeFade({}, "SPY")
    s.start_day()
    out = []
    for i, (o, h, lo, c) in enumerate(rows):
        b = Bar(OPEN + timedelta(minutes=5 * i), "SPY", o, h, lo, c, 1000)
        ctx = BarContext("SPY", b, [], atr=0.10, vwap=None, minutes_since_open=5 * i, entries_allowed=allowed)
        out.append(s.on_bar(ctx))
    return s, out


QUIET = [(100.0, 100.05, 99.95, 100.0)] * 20
PAIR = [(100.0, 100.5, 99.98, 100.45), (100.45, 100.47, 99.9, 99.95)]   # big bull, then big bear
NEUTRAL = (99.95, 100.0, 99.92, 99.96)
BULL_SIGNAL = (99.93, 100.05, 99.91, 100.04)   # good bull bar, low near the pair low (99.90)


def test_buy_after_a_climax_pair_with_stop_past_the_low_and_target_the_middle():
    s, out = _run(QUIET + PAIR + [NEUTRAL, BULL_SIGNAL])
    sig = out[-1]
    assert sig is not None and sig.side is Side.LONG and sig.strategy == "climax_range_fade"
    assert sig.stop_price == 99.89 and abs(s.middle - 100.2) < 1e-9
    assert all(x is None for x in out[:-1])
    trade = type("T", (), {"side": Side.LONG})()
    hit = Bar(OPEN, "SPY", 100.1, 100.21, 100.05, 100.15, 1)
    miss = Bar(OPEN, "SPY", 100.1, 100.19, 100.05, 100.15, 1)
    ctx = lambda b: BarContext("SPY", b, [], 0.1, None, 200, False)   # noqa: E731
    assert s.setup_valid(trade, ctx(miss)) and not s.setup_valid(trade, ctx(hit))


def test_one_signal_a_day_and_nothing_the_bar_right_after_the_pair():
    _, out = _run(QUIET + PAIR + [BULL_SIGNAL, NEUTRAL, BULL_SIGNAL, BULL_SIGNAL])
    assert out[22] is None                    # the bar right after the pair is not looked at
    assert sum(x is not None for x in out) == 1


def test_no_signal_when_entries_are_not_allowed_and_the_day_is_used_up():
    s, out = _run(QUIET + PAIR + [NEUTRAL, BULL_SIGNAL], allowed=False)
    assert all(x is None for x in out) and s.done


def test_no_pair_means_no_trade_and_it_is_off_with_nothing_to_tune():
    _, out = _run(QUIET * 3)
    assert all(x is None for x in out)
    p = params_mod.default_params()
    for g in p["groups"].values():
        assert g["strategies"]["climax_range_fade"]["enabled"] is False
    assert ClimaxRangeFade.param_space == {}
