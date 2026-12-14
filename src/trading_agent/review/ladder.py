"""Validation ladder for a candidate change, run on long history (Alpaca SIP since 2016).

Design: knowledge-base/research/2026-12-14-decision-and-feedback-loop-design.md, section 3.4.
Every step is plain code; any failure holds the change. In order:

1. Walk-forward by calendar year: the candidate must beat the current settings in at least 70% of
   the years and in the most recent year (years where both make exactly the same are left out).
2. Random-entry benchmark: the same engine, sizing, stops and exits, but entries at random times
   and directions, at the candidate's own trade rate. The candidate must beat at least 95% of the
   runs. This separates a real entry signal from good exits plus luck. Runs on the most recent
   ``random_years`` years to fit in one nightly job; the run count is reported, and too few runs
   in the time budget is a failure, never a pass.
3. Buy-and-hold of each ETF (open to close each day, $50k), reported for comparison.
4. Deflated Sharpe ratio >= 0.95 (Bailey and Lopez de Prado), counting every variant ever tried
   for the group from the trial register.
5. Probability of backtest overfitting < 0.2 (combinatorially symmetric cross-validation on time
   blocks) across the current settings, the candidate and any neighbours given.

Every run is appended to the trial register, pass or fail, so later tests know how many tries
came before them. Pure Python (the Lambdas have no numpy)."""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import random
import statistics
import time
from datetime import datetime, timezone
from statistics import NormalDist

from ..backtest.simulator import run_backtest
from ..models import Side, Signal
from ..params import ParamSpec, canonical
from ..strategies.base import BarContext, Strategy
from ..universe import BENCHMARK_CAPITAL_USD

TRIALS_PATH = "knowledge-base/experiments/trials.jsonl"
ACCOUNT = 100_000.0
WF_MIN_WIN = 0.70
RANDOM_MIN_BEAT = 0.95
DSR_MIN = 0.95
PBO_MAX = 0.20
EULER = 0.5772156649
_N = NormalDist()


# -- statistics ---------------------------------------------------------------------------------
def sharpe(r: list[float]) -> float:
    if len(r) < 2:
        return 0.0
    sd = statistics.stdev(r)
    return 0.0 if sd == 0 else statistics.fmean(r) / sd


def _moments(r: list[float]) -> tuple[float, float]:
    n = len(r)
    m = statistics.fmean(r)
    sd = statistics.pstdev(r)
    if sd == 0:
        return 0.0, 3.0
    skew = sum((x - m) ** 3 for x in r) / n / sd ** 3
    kurt = sum((x - m) ** 4 for x in r) / n / sd ** 4
    return skew, kurt


def deflated_sharpe(r: list[float], n_trials: int, trial_sharpes: list[float] | None = None) -> float:
    """Probability that the true (per-period) Sharpe is above what the best of ``n_trials`` pure-luck
    variants would show. ``trial_sharpes``: per-period Sharpes of the variants tried (their spread
    sets the luck threshold); without them, the estimator's own variance 1/T is used."""
    T = len(r)
    if T < 10:
        return 0.0
    sr = sharpe(r)
    skew, kurt = _moments(r)
    if n_trials <= 1:
        sr0 = 0.0
    else:
        ts = [s for s in (trial_sharpes or []) if s is not None]
        var = statistics.pvariance(ts) if len(ts) >= 2 else 1.0 / T
        var = max(var, 1e-12)
        sr0 = math.sqrt(var) * ((1 - EULER) * _N.inv_cdf(1 - 1 / n_trials)
                                + EULER * _N.inv_cdf(1 - 1 / (n_trials * math.e)))
    denom = 1 - skew * sr + (kurt - 1) / 4 * sr * sr
    if denom <= 0:
        return 0.0
    return _N.cdf((sr - sr0) * math.sqrt(T - 1) / math.sqrt(denom))


def pbo(series: list[list[float]], blocks: int = 16) -> float:
    """Combinatorially symmetric cross-validation. ``series``: one daily P&L list per config, same
    days. For every way to pick half the blocks as in-sample, take the config that did best there
    and see where it ranks out of sample. PBO = share of splits where it lands in the bottom half."""
    k = len(series)
    if k < 2:
        return 1.0
    T = min(len(s) for s in series)
    blocks = max(2, min(blocks - blocks % 2, T - T % 2))
    size = T // blocks
    if size == 0:
        return 1.0
    sums = [[sum(s[b * size:(b + 1) * size]) for b in range(blocks)] for s in series]
    bad = total = 0
    for ins in itertools.combinations(range(blocks), blocks // 2):
        ins_set = set(ins)
        is_perf = [sum(c[b] for b in ins) for c in sums]
        oos_perf = [sum(c[b] for b in range(blocks) if b not in ins_set) for c in sums]
        best = max(range(k), key=lambda i: (is_perf[i], -i))
        rank = 1 + sum(1 for i in range(k) if oos_perf[i] < oos_perf[best]) \
            + 0.5 * sum(1 for i in range(k) if i != best and oos_perf[i] == oos_perf[best])
        w = rank / (k + 1)
        bad += math.log(w / (1 - w)) <= 0
        total += 1
    return bad / total


def walk_forward_verdict(base_by_year: dict[str, float], cand_by_year: dict[str, float],
                         min_folds: int = 3) -> dict:
    years = sorted(set(base_by_year) | set(cand_by_year))
    folds = [(y, base_by_year.get(y, 0.0), cand_by_year.get(y, 0.0)) for y in years]
    counted = [(y, b, c) for y, b, c in folds if round(b, 2) != round(c, 2)]
    won = sum(1 for _, b, c in counted if c > b)
    latest = folds[-1] if folds else None
    latest_won = bool(latest and latest[2] > latest[1])
    frac = won / len(counted) if counted else 0.0
    passed = len(counted) >= min_folds and frac >= WF_MIN_WIN and latest_won
    return {"folds": len(counted), "won": won, "win_frac": round(frac, 3), "latest_won": latest_won,
            "by_year": {y: {"current": round(b, 2), "candidate": round(c, 2)} for y, b, c in folds},
            "passed": passed}


# -- random entries ------------------------------------------------------------------------------
class RandomEntry(Strategy):
    """Benchmark only. Deliberately NOT registered, so no settings file can ever enable it. It
    stands in for the strategy it replaces (same name), so the risk gate, sizing and exits apply to
    it exactly as they do to the real strategy."""

    name = "random_entry_benchmark"
    summary = "Random entry times and directions (benchmark for the ladder)"
    source = "ladder"
    param_space = {"p": ParamSpec(0.01, 0.0, 1.0), "stop_atr_mult": ParamSpec(1.5, 0.1, 10.0),
                   "max_per_day": ParamSpec(3, 1, 10), "seed": ParamSpec(0, 0, 10 ** 9)}

    def __init__(self, params: dict, symbol: str):
        super().__init__(params, symbol)
        self.name = params.get("as_name") or self.name
        seed = int(hashlib.sha256(f"{self.p['seed']}:{symbol}".encode()).hexdigest()[:12], 16)
        self.rng = random.Random(seed)

    def start_day(self) -> None:
        self.n = 0

    def on_bar(self, ctx: BarContext) -> Signal | None:
        if not ctx.entries_allowed or ctx.atr <= 0 or self.n >= self.p["max_per_day"]:
            return None
        if self.rng.random() >= self.p["p"]:
            return None
        side = Side.LONG if self.rng.random() < 0.5 else Side.SHORT
        d = self.p["stop_atr_mult"] * ctx.atr
        stop = ctx.bar.close - d if side is Side.LONG else ctx.bar.close + d
        return Signal(ctx.symbol, side, round(stop, 2), "random entry (benchmark)", self.name)

    def on_trade_opened(self, trade) -> None:
        self.n += 1


def _stop_mult(params: dict, symbols: list[str]) -> float:
    from .. import params as P
    for s in symbols:
        r = P.resolve(params, s)
        for _, sp in (r.get("strategies") or {}).items():
            if "stop_atr_mult" in (sp or {}):
                return float(sp["stop_atr_mult"])
    return 1.5


def random_entry_benchmark(bars, params: dict, symbols: list[str], candidate_net: float, runs: int = 200,
                           seed: int = 0, trades_per_symbol_day: float = 0.5, time_budget_s: float | None = None,
                           entry_bars_per_day: int = 60) -> dict:
    p = min(1.0, max(trades_per_symbol_day, 0.05) / entry_bars_per_day)
    stop = _stop_mult(params, symbols)
    nets: list[float] = []
    t0 = time.monotonic()
    for i in range(runs):
        if time_budget_s is not None and nets and time.monotonic() - t0 > time_budget_s:
            break
        sp = {"p": p, "stop_atr_mult": stop, "max_per_day": 3, "seed": seed * 100_003 + i}

        def swap(engine, day, sp=sp):
            if getattr(engine, "_random_swapped", False):
                return
            for s in list(engine.strategies):
                engine.strategies[s] = [RandomEntry({**sp, "as_name": engine.strategies[s][0].name}, s)]
                engine.strategies[s][0].start_day()
            engine._random_swapped = True

        res = run_backtest(bars, params, symbols=symbols, on_day_start=swap)
        nets.append(round(sum(t.net_pnl for t in res.trades), 2))
        if time_budget_s is not None and time.monotonic() - t0 > time_budget_s:
            break
    beaten = sum(1 for n in nets if n < candidate_net) / len(nets) if nets else 0.0
    return {"runs": len(nets), "nets": nets, "beaten_frac": round(beaten, 4), "entry_prob": round(p, 5),
            "stop_atr_mult": stop, "candidate_net": round(candidate_net, 2),
            "random_median": round(statistics.median(nets), 2) if nets else None}


# -- helpers -------------------------------------------------------------------------------------
def _daily(res) -> dict[str, float]:
    return {d["day"]: d["pnl"] for d in res.daily}


def _by_year(daily: dict[str, float]) -> dict[str, float]:
    out: dict[str, float] = {}
    for d, v in daily.items():
        out[d[:4]] = out.get(d[:4], 0.0) + v
    return out


def _bh(res, symbols) -> dict[str, dict]:
    out = {}
    for s in symbols:
        bh = sum(BENCHMARK_CAPITAL_USD * (r["prices"][s][1] / r["prices"][s][0] - 1)
                 for r in res.daily if s in r.get("prices", {}) and r["prices"][s][0])
        net = sum(t.net_pnl for t in res.trades if t.symbol == s)
        out[s] = {"strategy_net": round(net, 2), "buy_and_hold_open_to_close": round(bh, 2)}
    return out


def read_trials(files, group: str | None = None) -> list[dict]:
    text = files.read(TRIALS_PATH) or ""
    rows = []
    for line in text.splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if group is None or r.get("group") == group:
            rows.append(r)
    return rows


def _last_days(bars, years: float):
    if not bars:
        return bars
    end = max(b.ts for b in bars)
    cutoff = end.timestamp() - years * 365.25 * 86400
    return [b for b in bars if b.ts.timestamp() >= cutoff]


# -- the ladder ----------------------------------------------------------------------------------
def run_ladder(files, bars, baseline: dict, candidate: dict, group: str, symbols: list[str], label: str,
               neighbours: list[dict] | None = None, random_runs: int = 200, min_random_runs: int = 200,
               random_years: float = 2.0, min_folds: int = 3, blocks: int = 16,
               time_budget_s: float | None = None, seed: int = 0, record: bool = True) -> dict:
    t0 = time.monotonic()
    base = run_backtest(bars, baseline, symbols=symbols)
    cand = run_backtest(bars, candidate, symbols=symbols)
    bd, cd = _daily(base), _daily(cand)
    days = sorted(set(bd) | set(cd))
    steps: dict = {}
    reasons: list[str] = []

    wf = walk_forward_verdict(_by_year(bd), _by_year(cd), min_folds=min_folds)
    steps["walk_forward"] = wf
    if not wf["passed"]:
        reasons.append(f"walk-forward: won {wf['won']} of {wf['folds']} years"
                       + ("" if wf["latest_won"] else ", lost the most recent year")
                       + (f" (needs {min_folds}+ years with a difference)" if wf["folds"] < min_folds else ""))

    recent = _last_days(bars, random_years)
    cand_recent = run_backtest(recent, candidate, symbols=symbols)
    recent_days = max(1, len(cand_recent.daily))
    rate = len(cand_recent.trades) / recent_days / max(1, len(symbols))
    budget = None if time_budget_s is None else max(0.0, time_budget_s - (time.monotonic() - t0))
    rnd = random_entry_benchmark(recent, candidate, symbols, sum(t.net_pnl for t in cand_recent.trades),
                                 runs=random_runs, seed=seed, trades_per_symbol_day=rate, time_budget_s=budget)
    rnd["window_days"] = recent_days
    steps["random_entry"] = {k: v for k, v in rnd.items() if k != "nets"}
    if rnd["runs"] < min_random_runs:
        reasons.append(f"random-entry benchmark: only {rnd['runs']} of {min_random_runs} runs finished in time")
    elif rnd["beaten_frac"] < RANDOM_MIN_BEAT:
        reasons.append(f"random-entry benchmark: beat {rnd['beaten_frac']:.0%} of random runs (needs 95%)")

    steps["buy_and_hold"] = _bh(cand, symbols)

    rets = [cd.get(d, 0.0) / ACCOUNT for d in days]
    prior = read_trials(files, group)
    n_trials = len(prior) + 1
    dsr = deflated_sharpe(rets, n_trials, [t.get("sharpe_daily") for t in prior] + [sharpe(rets)])
    steps["deflated_sharpe"] = {"value": round(dsr, 4), "n_trials": n_trials,
                                "sharpe_annual": round(sharpe(rets) * math.sqrt(252), 3)}
    if dsr < DSR_MIN:
        reasons.append(f"deflated Sharpe {dsr:.2f} (needs 0.95 after {n_trials} variant(s) tried)")

    family = [[bd.get(d, 0.0) for d in days], [cd.get(d, 0.0) for d in days]]
    for nb in neighbours or []:
        r = _daily(run_backtest(bars, nb, symbols=symbols))
        family.append([r.get(d, 0.0) for d in days])
    p = pbo(family, blocks=blocks)
    steps["pbo"] = {"value": round(p, 4), "configs": len(family), "blocks": blocks}
    if p >= PBO_MAX:
        reasons.append(f"overfitting probability {p:.2f} (needs under 0.20 across {len(family)} configs)")

    passed = not reasons
    verdict = {"group": group, "label": label, "passed": passed, "reasons": reasons, "steps": steps,
               "days": len(days), "first_day": days[0] if days else None, "last_day": days[-1] if days else None,
               "current_net": round(sum(bd.values()), 2), "candidate_net": round(sum(cd.values()), 2),
               "seconds": round(time.monotonic() - t0, 1)}
    if record:
        trial = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "group": group, "label": label,
                 "candidate_hash": hashlib.sha256(canonical(candidate).encode()).hexdigest()[:16],
                 "passed": passed, "reasons": reasons, "sharpe_daily": round(sharpe(rets), 6),
                 "first_day": verdict["first_day"], "last_day": verdict["last_day"],
                 "current_net": verdict["current_net"], "candidate_net": verdict["candidate_net"],
                 "walk_forward": f"{wf['won']}/{wf['folds']}", "random_beaten": rnd["beaten_frac"],
                 "random_runs": rnd["runs"], "dsr": round(dsr, 4), "pbo": round(p, 4)}
        files.append(TRIALS_PATH, json.dumps(trial, sort_keys=True) + "\n", f"Trial: {label}")
    return verdict
