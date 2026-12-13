"""Tests one proposed change against the current settings, on the instruments it affects.

Method
------
* Recent 1-minute bars (``data/bars/1min``, written by the end-of-day job) are resampled to the
  engine's bar size.
* The sessions are split: the most recent ``holdout_frac`` (30%) are held back; the rest is the
  in-sample stretch, itself cut into an earlier and a later half.
* Baseline (current settings) and candidate (one change) are backtested on the same bars, only
  on the change's instruments: its group's symbols, or every symbol for an account change.
* The candidate is accepted only if ALL of these hold:
    - more net P&L than the baseline on both in-sample halves AND on the held-back days
      (the held-back days are the closest thing to "how it would do next", and the agents
      never chose the change looking at a split made this way);
    - max drawdown no more than 10% (+$1) worse than the baseline's;
    - at least ``min_trades`` trades (baseline or candidate, whichever made more) in-sample, so
      the comparison is not decided by a handful of trades.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from ..backtest import data
from ..backtest.metrics import max_drawdown
from ..backtest.simulator import run_backtest
from ..clock import session_day
from ..models import Bar

MIN_DAYS = 6
HOLDOUT_FRAC = 0.3
MIN_TRADES = 20


@dataclass
class ExperimentResult:
    accepted: bool
    reason: str
    symbols: list[str]
    baseline: dict
    candidate: dict
    segments: list[dict] = field(default_factory=list)  # earlier / later / holdout: baseline and candidate net
    days: int = 0


def load_recent_bars(files, window_days: int, bar_minutes: int = 5) -> list[Bar]:
    days = [p for p in files.list("data/bars/1min") if p.endswith(".csv")][-window_days:]
    bars: list[Bar] = []
    for p in days:
        bars.extend(data.csv_to_bars(files.read(p) or ""))
    return data.resample(bars, bar_minutes) if bar_minutes > 1 else bars


def _segment_of(day: str, mid: str, holdout_start: str) -> str:
    if day >= holdout_start:
        return "holdout"
    return "earlier" if day < mid else "later"


def _stats(res, symbols, holdout_start: str) -> dict:
    trades = [t for t in res.trades if t.symbol in symbols]
    by_day: dict[str, float] = {}
    insample = 0
    for t in trades:
        d = session_day(datetime.fromisoformat(t.entry_ts))
        by_day[d] = by_day.get(d, 0.0) + t.net_pnl
        insample += d < holdout_start
    curve, eq = [0.0], 0.0
    for d in sorted(by_day):
        eq += by_day[d]
        curve.append(eq)
    return {"trades": len(trades), "net_pnl": round(sum(t.net_pnl for t in trades), 2),
            "max_drawdown": max_drawdown(curve), "insample_trades": insample, "_by_day": by_day}


def run_experiment(bars: list[Bar], baseline: dict, candidate: dict, symbols: list[str],
                   holdout_frac: float = HOLDOUT_FRAC, min_trades: int = MIN_TRADES) -> ExperimentResult:
    days = sorted({session_day(b.ts) for b in bars})
    if len(days) < MIN_DAYS:
        return ExperimentResult(False, f"only {len(days)} days of data; need at least {MIN_DAYS}", symbols, {}, {},
                                days=len(days))
    n_hold = max(2, round(len(days) * holdout_frac))
    holdout_start = days[-n_hold]
    insample = days[:-n_hold]
    mid = insample[len(insample) // 2]

    b = _stats(run_backtest(bars, baseline, symbols=symbols), symbols, holdout_start)
    c = _stats(run_backtest(bars, candidate, symbols=symbols), symbols, holdout_start)

    segments = []
    for name in ("earlier", "later", "holdout"):
        bn = round(sum(v for d, v in b["_by_day"].items() if _segment_of(d, mid, holdout_start) == name), 2)
        cn = round(sum(v for d, v in c["_by_day"].items() if _segment_of(d, mid, holdout_start) == name), 2)
        segments.append({"segment": name, "baseline_net": bn, "candidate_net": cn})

    base_view = {k: v for k, v in b.items() if not k.startswith("_")}
    cand_view = {k: v for k, v in c.items() if not k.startswith("_")}
    ins_b, ins_c = b["insample_trades"], c["insample_trades"]

    if max(ins_b, ins_c) < min_trades:
        return ExperimentResult(False, f"only {max(ins_b, ins_c)} trades before the held-back days; need {min_trades}",
                                symbols, base_view, cand_view, segments, len(days))
    beats = all(s["candidate_net"] > s["baseline_net"] for s in segments)
    dd_ok = c["max_drawdown"] <= b["max_drawdown"] * 1.10 + 1.0
    if beats and dd_ok:
        reason = "better on both earlier stretches and on the held-back recent days, with no worse drawdown"
    elif not beats:
        lost = [s["segment"] for s in segments if s["candidate_net"] <= s["baseline_net"]]
        reason = "did not beat the current settings on: " + ", ".join(lost)
    else:
        reason = f"drawdown worse ({c['max_drawdown']:.0f} vs {b['max_drawdown']:.0f})"
    return ExperimentResult(beats and dd_ok, reason, symbols, base_view, cand_view, segments, len(days))
