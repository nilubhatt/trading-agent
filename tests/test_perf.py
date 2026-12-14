from datetime import date

from trading_agent import params as P
from trading_agent import perf
from trading_agent.backtest import synthetic
from trading_agent.backtest.simulator import run_backtest
from trading_agent.universe import UNIVERSE


def test_summary_has_every_figure_nil_asked_for():
    bars = synthetic.generate(list(UNIVERSE), date(2025, 12, 1), 40, seed=4)
    r = run_backtest(bars, P.default_params())
    s = perf.summarize(r)
    for k in ("portfolio", "groups", "symbols", "by_year", "guard", "trades"):
        assert k in s, k
    port = s["portfolio"]
    assert {"net", "spy_buy_and_hold", "max_drawdown_usd", "max_drawdown_pct", "days", "flat_days"} <= set(port)
    t = s["trades"]
    assert {"count", "win_rate", "avg_win", "avg_loss", "wins_at_or_above_target", "losses_beyond_risk"} <= set(t)
    assert set(s["symbols"]) == set(UNIVERSE)
    assert all({"net", "buy_and_hold", "trades", "sat_out_days"} <= set(v) for v in s["symbols"].values())
    assert set(s["by_year"]) == {"2025", "2026"}
    assert abs(sum(v["net"] for v in s["symbols"].values()) - port["net"]) < 0.05
    lines = perf.markdown(s, title="test")
    text = "\n".join(lines)
    assert "placeholder" in text and "SPY" in text and "| Year |" in text


def test_drawdown_is_measured_from_the_running_high():
    assert perf.max_drawdown([100, 110, 90, 95, 120, 100]) == (20, 20 / 110)
