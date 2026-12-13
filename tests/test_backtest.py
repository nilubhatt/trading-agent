from datetime import date

from trading_agent import params
from trading_agent.backtest.metrics import summarize
from trading_agent.backtest.simulator import run_backtest
from trading_agent.backtest.synthetic import generate
from trading_agent.clock import session_day
from trading_agent.models import Bar
from trading_agent.universe import UNIVERSE


def _run(days=20, seed=3):
    return run_backtest(generate(UNIVERSE, date(2026, 3, 2), days, seed=seed), params.default_params())


def test_pipeline_runs_and_is_flat_every_night():
    r = _run()
    assert r.trades
    for t in r.trades:
        assert t.entry_ts[:10] == t.exit_ts[:10]


def test_costs_are_charged_on_every_trade():
    r = _run()
    for t in r.trades:
        assert t.spread_cost > 0
        assert t.net_pnl <= t.gross_pnl


def test_losses_stay_near_risk_budget():
    r = _run(days=30)
    # Stop slippage and gaps can push a loss past $100, but not far past it on these bars.
    assert min(t.net_pnl for t in r.trades) > -160


def test_deterministic():
    a, b = summarize(_run()), summarize(_run())
    assert a == b


def test_engine_flattens_and_stops_entries_after_daily_loss():
    from datetime import datetime, timezone

    from trading_agent.engine import Engine
    from trading_agent.guardrails import RiskGuard
    from trading_agent.models import EnterAction, ExitAction, Side

    bars = generate(UNIVERSE, date(2026, 3, 2), 1, seed=2)
    eng = Engine(params.default_params(), RiskGuard.fresh(100_000))
    eng.start_day(session_day(bars[0].ts), 100_000)
    eng.pending["SPY"] = EnterAction("SPY", Side.LONG, 10, 590.0, "orb_placeholder", "test")
    eng.on_entry_fill("SPY", 600.0, 10, bars[0].ts)

    actions = eng.check_guard(98_900, datetime.now(timezone.utc))
    assert actions == [ExitAction("SPY", eng.guard.state.day_halt_reason)]
    eng.on_exit_fill("SPY", 599.0, bars[0].ts, "guard")
    for b in bars:
        assert not any(isinstance(a, EnterAction) for a in eng.on_bar(b, 98_900))
