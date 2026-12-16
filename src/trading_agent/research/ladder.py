"""The full checks for a stage-1 lead, on the design years (2016-2024), before any vault run.

A lead is a scan test that met every stage-1 rule (e.g. "B9as_60|QQQ"). The rule has no settings
fitted to the data, so walk-forward means "it made money in at least 70% of the years". Then:

- random entries: 200 runs with the same number of trades, each on a random design day, at a random
  5-minute bar from 09:35 to 15:00, a random way, held the same number of bars (flat by 15:55), with
  the same spread; the lead must beat 95% of them;
- deflated Sharpe: the lead's per-trade-day Sharpe against the best that luck would give across every
  test in the trial log (all stage-1 tests counted, threshold from the Sharpe estimate's own spread),
  must be at least 0.95;
- probability of backtest overfitting (PBO) across the lead's family (the same rule in its other forms
  and timeframes on the same ETF), must be under 0.2.

Thresholds are the ones the strategy lab uses (review/ladder.py). Passing all four earns one run on
the locked 2025-2026 years; passing that earns the shadow lane on Nil's yes. Never reads the vault.
"""

from __future__ import annotations

import random
import statistics

from ..review.ladder import DSR_MIN, PBO_MAX, RANDOM_MIN_BEAT, WF_MIN_WIN, deflated_sharpe, pbo
from . import hypotheses as hy
from .days import EXIT_SLOT, build_days, hhmm, slot_of
from .scan import read_trials, run_one
from .vault import assert_design

RANDOM_RUNS = 200
RANDOM_WALK_DAYS = 1500   # Dec 16, after the climax-range review: every lead must show NO edge on a
RANDOM_WALK_T_MAX = 2.0   # pure random walk (t-stat of its net bps a trade below 2); any edge there is a bug
LAST_RANDOM_ENTRY = slot_of("15:00")


def random_walk_t(h, sym: str, way: int = 1, n_days: int = RANDOM_WALK_DAYS, seed: int = 11) -> tuple[float, float]:
    """(t-stat, net bps a trade) of the rule on a pure random walk shaped like ``sym``. A real rule
    has nothing to find there, so a clearly positive result means the test engine is fooling us."""
    from datetime import date as _date
    from ..backtest.synthetic import generate
    bars = generate([sym], _date(2001, 1, 2), n_days, seed=seed, trend=False)
    days = build_days(bars)[sym]
    nets = [x[4] for x in _trades(days, h, way)]
    if len(nets) < 2:
        return 0.0, 0.0
    m, sd = statistics.fmean(nets), statistics.stdev(nets)
    return (m / (sd / len(nets) ** 0.5) if sd > 0 else 0.0), m


def family(vid: str) -> list[str]:
    """The lead's rule in all its forms and timeframes (B9as_60 -> B9as_5 ... B9af_60); for a scalp,
    the rule with every stop and exit tried."""
    def _rule(b: str) -> str:
        if b.startswith("Q"):
            return b[:-1]
        return b[:-1] if b[-1] in "sf" and b[0] in "BO" else b
    rule = _rule(vid.split("_")[0])
    out = []
    for v, _, skip in hy.variants():
        if skip:
            continue
        if _rule(v.split("_")[0]) == rule:
            out.append(v)
    return out


def _filtered(sym_days, sym, ordinary, nomacro, fl_all):
    """One ETF's design sessions, with the same filters as the lead (big-news or macro days out)."""
    days = [d for d in sym_days if d.complete()]
    if nomacro:
        days = [d for d in days if not any(k in d.tags for k in hy.MACRO)]
    if ordinary:
        fl = (fl_all or {}).get(sym, {})
        days = [d for d in days if d.day not in fl]
    return days


def _trades(days, h, way: int = 1):
    """(day, side, entry slot, exit slot, net bps) for every trade of the lead."""
    out = []
    for d in days:
        if not d.complete():
            continue
        sig = h.fn(d)
        if not sig:
            continue
        legs = sig if isinstance(sig, list) else [(sig[0], sig[1], sig[2], d.open_at(sig[1]), d.open_at(sig[2]))]
        for sd, a, b, pa, pb in legs:
            if pa and pb:
                out.append((d.day, way * sd, a, b, way * sd * (pb - pa) / pa * 1e4 - d.cost_bps(pa)))
    return out


def _random_total(days, trades, rng) -> float:
    tot = 0.0
    for _, _, a, b, _ in trades:
        hold = max(1, b - a)
        d = rng.choice(days)
        t0 = rng.randint(1, LAST_RANDOM_ENTRY)
        t1 = min(t0 + hold, EXIT_SLOT)
        pa, pb = d.open_at(t0), d.open_at(t1)
        if not pa or not pb:
            continue
        tot += rng.choice((1, -1)) * (pb - pa) / pa * 1e4 - d.cost_bps(pa)
    return tot


def check(bars, files, leads: list[str], runs: int = RANDOM_RUNS, seed: int = 1) -> list[dict]:
    by_sym = build_days(bars)
    all_days = sorted({d.day for v in by_sym.values() for d in v})
    assert_design(all_days)
    hyps = {v: h for v, h, skip in hy.variants() if not skip}
    trials = [t for t in read_trials(files) if t.get("stage") == 1 and t.get("n")]
    n_trials = len(trials)
    out = []
    fl_all = None
    for lead in leads:
        parts = lead.split("|")
        vid, sym = parts[0], parts[1]
        # extra parts: "fade" tests the scan's fade way (the rule's own way turned round); "wide" runs
        # PBO across every version of the rule that was tried, on every ETF (Nil Dec 16: "Compare all
        # versions"), instead of only the lead's own forms on its own ETF. The PBO threshold is unchanged.
        flags = set(parts[2:])
        way = -1 if "fade" in flags else 1
        wide = "wide" in flags
        ordinary = vid.endswith("~ord")
        vid = vid.removesuffix("~ord")
        nomacro = vid.endswith("-nomacro")
        vid = vid.removesuffix("-nomacro")
        h = hyps[vid]
        if (ordinary or nomacro) and fl_all is None:
            from . import calendar as cal
            from . import ordinary as od
            tags, _ = cal.build(all_days, files)
            for v in by_sym.values():
                for d in v:
                    d.tags = tags.get(d.day, {})
            fl_all = od.flags(by_sym)
        days = [d for d in by_sym.get(sym, []) if d.complete()]
        if nomacro:
            days = [d for d in days if not any(k in d.tags for k in hy.MACRO)]
        flagged_out = None
        if ordinary:
            fl = fl_all.get(sym, {})
            # judged on ordinary sessions; the flagged ones are reported apart, never hidden
            ft = _trades([d for d in days if d.day in fl], h, way)
            flagged_out = {"sessions": len(fl), "trades": len(ft), "net_bps_total": round(sum(x[4] for x in ft), 1),
                           "worst_days": sorted(((round(x[4], 1), x[0], fl.get(x[0], "")) for x in ft))[:5]}
            days = [d for d in days if d.day not in fl]
        tr = _trades(days, h, way)
        by_day: dict[str, float] = {}
        for day, _, _, _, net in tr:
            by_day[day] = by_day.get(day, 0.0) + net
        years: dict[str, float] = {}
        for day, v in by_day.items():
            years[day[:4]] = years.get(day[:4], 0.0) + v
        total = sum(by_day.values())
        yrs_up = sum(1 for v in years.values() if v > 0)
        wf_ok = total > 0 and yrs_up / max(len(years), 1) >= WF_MIN_WIN
        rng = random.Random(seed)
        rand = [_random_total(days, tr, rng) for _ in range(runs)]
        beat = sum(1 for x in rand if total > x) / runs
        series = list(by_day.values())
        # luck threshold from the estimator's own spread (1/T) and the number of tests ever run; the
        # spread of the logged tests' Sharpes is not used: many of them lose for a known reason (costs),
        # which is not luck and would push the threshold out of reach for anything
        dsr = deflated_sharpe(series, n_trials)
        fam = [v for v in family(vid) if v in hyps]
        mat = []
        if wide:
            tried = {t.get("key") for t in trials}
            combos = [(v, s) for v in fam for s in sorted(by_sym) if f"{v}|{s}" in tried]
            sdays = {s: _filtered(by_sym[s], s, ordinary, nomacro, fl_all) for s in {s for _, s in combos}}
            day_list = sorted({d.day for v in sdays.values() for d in v})
            for v, s in combos:
                rows = run_one(sdays[s], hyps[v], False)
                m = {r["day"]: way * r["gross"] - r["cost"] for r in rows}
                mat.append([m.get(day, 0.0) for day in day_list])
            fam = [f"{v}|{s}" for v, s in combos]
        else:
            for v in fam:
                rows = run_one(days, hyps[v], False)
                m = {r["day"]: way * r["gross"] - r["cost"] for r in rows}
                mat.append([m.get(d.day, 0.0) for d in days])
        p = pbo(mat) if len(mat) >= 2 else None
        rw_t, rw_bps = random_walk_t(h, lead.split("|")[1], way)
        checks = {"walk_forward": wf_ok, "random": beat >= RANDOM_MIN_BEAT, "deflated_sharpe": dsr >= DSR_MIN,
                  "pbo": p is not None and p < PBO_MAX, "no_edge_on_random_walk": rw_t < RANDOM_WALK_T_MAX}
        # what 50 paper trades should look like if the history holds (Nil: judge paper by 50 trades)
        nets = [x[4] for x in tr]
        exp50 = None
        if len(nets) >= 50:
            sims = []
            for _ in range(2000):
                smp = [rng.choice(nets) for _ in range(50)]
                w = [x for x in smp if x > 0]
                lo_ = [x for x in smp if x <= 0]
                sims.append((len(w) / 50, sum(smp), statistics.fmean(w) if w else 0.0,
                             statistics.fmean(lo_) if lo_ else 0.0))
            def q(i, f):
                v = sorted(x[i] for x in sims)
                return round(v[int(f * (len(v) - 1))], 3)
            exp50 = {k: [q(i, 0.1), q(i, 0.5), q(i, 0.9)] for i, k in
                     enumerate(("win_rate", "net_bps_total", "avg_win_bps", "avg_loss_bps"))}
        avg_hold = statistics.fmean([b - a for _, _, a, b, _ in tr]) * 5 if tr else 0
        out.append({"lead": lead, "words": h.words, "trades": len(tr), "trade_days": len(by_day),
                    "net_bps_total": round(total, 1), "net_bps_per_trade": round(total / len(tr), 2) if tr else 0,
                    "usd_per_year_100k": round(total / 1e4 * 100_000 / max(len(years), 1)),
                    "years": {y: round(v, 1) for y, v in sorted(years.items())}, "years_up": f"{yrs_up}/{len(years)}",
                    "beat_random": round(beat, 3), "random_median_bps": round(statistics.median(rand), 1),
                    "random_walk_t": round(rw_t, 2), "random_walk_bps_per_trade": round(rw_bps, 2),
                    "deflated_sharpe": round(dsr, 3), "n_trials": n_trials, "pbo": None if p is None else round(p, 3),
                    "family": fam, "avg_hold_min": round(avg_hold), "first_entry": hhmm(min(a for _, _, a, _, _ in tr)) if tr else None,
                    "expected_50_trades": exp50, "checks": checks, "passed": all(checks.values()),
                    "ordinary_only": ordinary, "flagged": flagged_out})
    return out


def report(res: list[dict], stamp: str) -> str:
    L = [f"# Full checks for the stage-1 leads ({stamp})", "",
         "Design years 2016-2024 only; the vault was not read. Thresholds: money in at least "
         f"{WF_MIN_WIN:.0%} of years, beat {RANDOM_MIN_BEAT:.0%} of {RANDOM_RUNS} random-entry runs, deflated Sharpe "
         f"at least {DSR_MIN}, PBO under {PBO_MAX}. $ a year assumes a $100k position on every trade.", "",
         "| Lead | Trades | Net bps a trade | $ a year | Years up | Beat random | Deflated Sharpe | PBO | Passed |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        L.append(f"| {r['lead']} | {r['trades']} | {r['net_bps_per_trade']} | ${r['usd_per_year_100k']:,} | {r['years_up']} | "
                 f"{r['beat_random']:.0%} | {r['deflated_sharpe']} | {r['pbo']} | {'yes' if r['passed'] else 'no'} |")
    L += [""]
    for r in res:
        failed = [k for k, v in r["checks"].items() if not v]
        L.append(f"- {r['lead']}: {r['words']}. Average hold {r['avg_hold_min']} min. By year (bps): "
                 + ", ".join(f"{y} {v}" for y, v in r["years"].items())
                 + (f". Failed: {', '.join(failed)}." if failed else ". Passed every check."))
        if r.get("flagged"):
            f = r["flagged"]
            L.append(f"  - Big-news sessions left out ({f['sessions']}), shown apart: {f['trades']} trades, "
                     f"{f['net_bps_total']} bps in total. Worst: "
                     + "; ".join(f"{day} {v} bps ({why})" for v, day, why in f["worst_days"]) + ".")
    ps = [r for r in res if r["passed"] and r.get("expected_50_trades")]
    if ps:
        L += ["", "## What 50 paper trades should look like (10th / 50th / 90th percentile, from history)", "",
              "| Lead | Win rate | Net bps over 50 trades | Avg win bps | Avg loss bps |", "|---|---|---|---|---|"]
        for r in ps:
            e = r["expected_50_trades"]
            L.append(f"| {r['lead']} | " + " | ".join(" / ".join(str(x) for x in e[k]) for k in
                     ("win_rate", "net_bps_total", "avg_win_bps", "avg_loss_bps")) + " |")
    L += ["", "Next for a passer (Nil, Dec 14): one run on the locked 2025-2026 years; then 3 independent reviewers "
          "who don't see each other's work until all are done (one rebuilds it from the written rules alone and must "
          "get the same trades, one re-tests it with harsher costs, shuffled order and other years and ETFs, one hunts "
          "for look-ahead, leaks and overfitting); then shadow and paper for at least 50 trades, compared with the "
          "ranges above, before any talk of real money."]
    return "\n".join(L) + "\n"
