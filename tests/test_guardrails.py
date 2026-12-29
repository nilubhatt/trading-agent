from datetime import time

from trading_agent import guardrails, params
from trading_agent.guardrails import RiskGuard


def test_guardrail_values_are_pinned():
    # Changing any of these is a human decision. If this test fails, someone edited a guardrail.
    assert guardrails.DAILY_LOSS_LIMIT_PCT == 0.01
    assert guardrails.MAX_DRAWDOWN_PCT == 0.15
    assert guardrails.DAY_STOP_COUNTS_OVERNIGHT_HOLD is False
    assert guardrails.FLATTEN_BY_ET == time(15, 55)
    assert guardrails.ALPACA_PAPER_URL == "https://paper-api.alpaca.markets"
    assert guardrails.HARD_MAX_RISK_PER_TRADE_USD == 150.0
    assert guardrails.HARD_MAX_RISK_SIGNED_SHARE_PCT == 0.0021
    assert guardrails.HARD_MAX_NOTIONAL_PER_TRADE == 100_000.0
    assert guardrails.HARD_MAX_NOTIONAL_SHARE_GROWING == 1.0
    assert guardrails.SIZING_BASE_EQUITY == 100_000.0
    assert guardrails.SIZING_EQUITY_MAX_JUMP == 0.10
    assert guardrails.HARD_MAX_OPEN_POSITIONS == 6
    assert guardrails.HARD_MAX_TRADES_PER_DAY == 30
    assert guardrails.OVERNIGHT_STRATEGY == "overnight_hold"
    assert guardrails.OVERNIGHT_SYMBOLS == frozenset({"SPY", "QQQ", "IWM"})
    assert guardrails.OVERNIGHT_MAX_SHARE_PER_SYMBOL == 1 / 3
    assert guardrails.OVERNIGHT_MAX_SHARE_TOTAL == 1.0
    # at the base, the same dollars as option 2 (Dec 24): $33,333 a fund, $100,000 in all, $210 for the pair
    from trading_agent.live import overnight
    assert overnight.caps()["per"] == 33_333.0 and overnight.caps()["total"] == 100_000.0
    assert round(guardrails.HARD_MAX_RISK_SIGNED_SHARE_PCT * guardrails.SIZING_BASE_EQUITY, 6) == 210.0


def test_guardrails_are_not_tunable():
    for path in params.allowed_paths():
        low = path.lower()
        assert "loss_limit" not in low and "drawdown" not in low and "flatten" not in low and "url" not in low


def test_daily_loss_halt():
    g = RiskGuard.fresh(100_000)
    g.start_day("2026-12-14", 100_000)
    assert not g.update(99_100)
    assert g.update(98_999)  # down more than 1%
    assert g.state.day_halted and not g.state.halted
    ok, _ = g.can_open(99_500, 0, 100)
    assert not ok
    g.start_day("2026-12-15", 98_999)
    assert not g.state.day_halted


def test_drawdown_halt_is_permanent_until_reset():
    g = RiskGuard.fresh(100_000)
    g.start_day("d1", 100_000)
    g.update(110_000)
    g.start_day("d2", 104_000)
    g.update(93_000)  # 15% below the 110k high
    assert g.state.halted
    g.start_day("d3", 99_000)
    assert g.must_flatten
    g.reset_halt(99_000, who="test")
    assert not g.state.halted


def test_worst_case_check_blocks_entry_that_could_breach_limit():
    g = RiskGuard.fresh(100_000)
    g.start_day("d", 100_000)
    ok, _ = g.can_open(99_200, open_risk_usd=200, new_risk_usd=100)  # -800 -200 -100 = -1100
    assert not ok
    ok, _ = g.can_open(99_800, open_risk_usd=200, new_risk_usd=100)
    assert ok


def test_overnight_night_is_left_out_of_the_day_stop_but_not_the_total_stop():
    g = RiskGuard.fresh(100_000)
    g.start_day("d1", 100_000)
    g.set_night_result(-1_500)                 # the hold's night: -1.5%
    assert not g.update(98_500)                # day trades flat: no day stop
    assert g.update(97_400)                    # day trades lose another 1.1%: day stop
    g2 = RiskGuard.fresh(100_000)
    g2.start_day("d1", 100_000)
    g2.set_night_result(-16_000)
    assert g2.update(84_000) and g2.state.halted   # the total stop still sees the night
    g2.start_day("d2", 84_000)
    assert g2.state.night_usd == 0.0
