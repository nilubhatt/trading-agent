"""Tests one proposed change against the current settings on recent history.

Method
------
* Load the most recent ``window_days`` of 1-minute bars from ``data/bars/1min`` (written by
  the AWS end-of-day job), resample to the engine's bar size.
* Backtest the baseline (current params) and the candidate (one change) on the same bars.
* Split the window into an earlier half and a later half. The candidate is accepted only if
  it makes more net P&L than the baseline on BOTH halves, its max drawdown is no more than
  10% worse, and the window has at least ``min_trades`` baseline trades. Two halves guard
  against a change that only fits one stretch of the market.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from .. import params as params_mod
from ..backtest import data
from ..backtest.metrics import summarize
from ..backtest.simulator import run_backtest
from ..clock import session_day
from ..models import Bar
from ..storage import FileStore


@dataclass
class ExperimentResult:
    accepted: bool
    reason: str
    baseline: dict
    candidate: dict
    halves: list[dict]  # per half: baseline/candidate net
    days: int


def load_recent_bars(files: FileStore, window_days: int, bar_minutes: int = 5) -> list[Bar]:
    days = [p for p in files.list("data/bars/1min") if p.endswith(".csv")][-window_days:]
    bars: list[Bar] = []
    for p in days:
        bars.extend(data.csv_to_bars(files.read(p) or ""))
    return data.resample(bars, bar_minutes) if bar_minutes > 1 else bars


def _short(s: dict) -> dict:
    keys = ("days", "trades", "net_pnl", "win_rate", "profit_factor", "max_drawdown", "spy_buy_and_hold")
    return {k: s.get(k) for k in keys}


def run_experiment(bars: list[Bar], baseline: dict, candidate: dict, min_trades: int = 20) -> ExperimentResult:
    days = sorted({session_day(b.ts) for b in bars})
    if len(days) < 4:
        return ExperimentResult(False, f"only {len(days)} days of data; need at least 4", {}, {}, [], len(days))

    base_res = run_backtest(bars, baseline)
    cand_res = run_backtest(bars, candidate)
    b, c = summarize(base_res), summarize(cand_res)

    mid = days[len(days) // 2]

    def half_net(trades, earlier: bool) -> float:
        return round(sum(t.net_pnl for t in trades
                         if (session_day(datetime.fromisoformat(t.entry_ts)) < mid) == earlier), 2)

    halves = [
        {"half": "earlier", "baseline_net": half_net(base_res.trades, True),
         "candidate_net": half_net(cand_res.trades, True)},
        {"half": "later", "baseline_net": half_net(base_res.trades, False),
         "candidate_net": half_net(cand_res.trades, False)},
    ]

    if b["trades"] < min_trades:
        return ExperimentResult(False, f"baseline made only {b['trades']} trades; need {min_trades} to judge",
                                _short(b), _short(c), halves, len(days))
    better_both = all(h["candidate_net"] > h["baseline_net"] for h in halves)
    dd_ok = c["max_drawdown"] <= b["max_drawdown"] * 1.10 + 1.0
    if better_both and dd_ok:
        reason = "better on both halves of the window with no worse drawdown"
    elif not better_both:
        reason = "did not beat the current settings on both halves"
    else:
        reason = f"drawdown worse ({c['max_drawdown']:.0f} vs {b['max_drawdown']:.0f})"
    return ExperimentResult(better_both and dd_ok, reason, _short(b), _short(c), halves, len(days))

