"""The one run of the QQQ pair on the locked years (2025-01-02 to 2026-12-21).

Plan fixed before the run: knowledge-base/research/patterns/vault-plan-qqq-pair.md. Judged: the rule exactly as
first tested (research/qqq_pair_test.py). Reported beside it, not judged: the live strategy with the signed
settings. Started through the vault workflow with leads "QQP|QQQ,BENCH|SPY" (SPY is only the buy-and-hold
benchmark). The id is logged as started before any result; a second run after a result is refused.
"""

from __future__ import annotations

import statistics

from ..clock import session_day
from ..review.ladder import RANDOM_MIN_BEAT
from . import qqq_pair_replay_test as rp
from . import qqq_pair_test as qp
from . import swing_trend_test as sw
from .days import build_days
from .vault import VaultLocked, log_runs, read_log

LEAD = "QQP|QQQ"
START, END = "2025-01-02", "2026-12-21"
EQUITY = 100_000.0
DESIGN = {"sharpe": 1.27, "worst_drop": -2237.0, "per_year_2019_2024": 1972.0}


def _summary(trades, days, day_key="exit_day") -> dict:
    years = sorted({d[:4] for d in days})
    daily = dict.fromkeys(days, 0.0)
    for t in trades:
        if t[day_key] in daily:
            daily[t[day_key]] += t["net"]
    dl = list(daily.values())
    active = [v for v in dl if v != 0]
    sd = statistics.pstdev(dl) if dl else 0.0
    net = round(sum(dl), 2)
    by_year = {y: round(sum(v for d, v in daily.items() if d[:4] == y), 2) for y in years}
    n_years = len(days) / 252 if days else 1
    return {"trades": len(trades), "net": net, "per_year": round(net / n_years, 2), "by_year": by_year,
            "win_rate": round(sum(1 for t in trades if t["net"] > 0) / len(trades), 3) if trades else None,
            "green_days": round(sum(1 for v in active if v > 0) / len(active), 3) if active else None,
            "worst_drop": sw.drop(dl), "sharpe": round(statistics.mean(dl) / sd * 252 ** 0.5, 2) if sd else 0.0}


def _spy(bars, days) -> dict:
    by_day: dict[str, list] = {}
    for b in bars:
        if b.symbol == "SPY":
            by_day.setdefault(session_day(b.ts), []).append(b)
    ds = [d for d in days if d in by_day]
    if not ds:
        return {}
    first = min(by_day[ds[0]], key=lambda b: b.ts).open
    qty = int(EQUITY // first)
    closes = {d: max(by_day[d], key=lambda b: b.ts).close for d in ds}
    run = peak = worst = 0.0
    prev = first
    by_year: dict[str, float] = {}
    for d in ds:
        ch = (closes[d] - prev) * qty
        by_year[d[:4]] = by_year.get(d[:4], 0.0) + ch
        run += ch
        peak = max(peak, run)
        worst = min(worst, run - peak)
        prev = closes[d]
    return {"net": round(run, 2), "by_year": {y: round(v, 2) for y, v in by_year.items()}, "worst_drop": round(worst, 2),
            "per_year": round(run / (len(ds) / 252), 2)}


def evaluate(bars, base: dict, start: str, end: str) -> dict:
    """Both versions on sessions start..end (bars before start are look-back only)."""
    bars = [b for b in bars if session_day(b.ts) <= end]
    qbars = [b for b in bars if b.symbol == "QQQ"]
    days = sorted({session_day(b.ts) for b in qbars if session_day(b.ts) >= start})
    in_window = lambda t, k="exit_day": start <= t[k] <= end  # noqa: E731
    days_by_sym = build_days(qbars)
    idx = {(d.symbol, d.day): d for ds in days_by_sym.values() for d in ds}
    nb, bh = qp._entries(qbars, base, days_by_sym)
    pair, stats = qp.combine(nb, bh, idx)
    pair = [t for t in pair if in_window(t)]
    nb_t = [t for t in qp.alone(nb, idx, qp.NB_EXIT) if in_window(t)]
    bh_t = [t for t in qp.alone(bh, idx, qp.BH_EXIT) if in_window(t)]
    years = sorted({d[:4] for d in days})
    rnd = qp.random_draws(pair, days_by_sym, years)
    live = [t for t in rp.live_trades(qbars, base) if in_window(t, "day")]
    s = _summary(pair, days)
    held = s["net"] > 0 and rnd["beat"] is not None and rnd["beat"] >= RANDOM_MIN_BEAT
    verdict = "held up" if held else ("failed" if s["net"] <= 0 else "unclear")
    return {"window": [days[0], days[-1]] if days else [start, end], "sessions": len(days), "verdict": verdict,
            "as_tested": {**s, "random": rnd}, "noise_band": _summary(nb_t, days), "brooks": _summary(bh_t, days),
            "live_version": _summary(live, days, "day"), "spy": _spy(bars, days), "design": DESIGN,
            "overlap": stats}


def run(bars, files, base: dict) -> dict:
    if any(r.get("candidate") == LEAD and r.get("status") == "result" for r in read_log(files)):
        raise VaultLocked(f"{LEAD} already had its one vault run")
    log_runs(files, [{"candidate": LEAD, "status": "started"}])
    res = evaluate(bars, base, START, END)
    a = res["as_tested"]
    log_runs(files, [{"candidate": LEAD, "status": "result", "verdict": res["verdict"], "trades": a["trades"],
                      "net_usd": a["net"], "beat_random": a["random"]["beat"], "passed": res["verdict"] == "held up"}])
    return res


def report(r: dict, stamp: str, title: str = "QQQ pair: the one run on the locked years") -> str:
    u = sw._usd
    a, nb, bh, lv, sp = r["as_tested"], r["noise_band"], r["brooks"], r["live_version"], r["spy"]
    rb = a["random"]["beat"]
    L = [f"# {title} ({stamp})", "",
         f"Sessions {r['window'][0]} to {r['window'][1]} ({r['sessions']}). Plan fixed before the run: "
         "knowledge-base/research/patterns/vault-plan-qqq-pair.md. $50 risk a trade (0.05% of $100,000), spread, fees, "
         "stop slippage. Nothing live changes.", "",
         f"## Verdict: {r['verdict'].upper()}", "",
         f"Judged version (as first tested): net {u(a['net'])}, beat random entries in "
         f"{'-' if rb is None else format(rb, '.0%')} of {a['random']['runs']} draws.", "",
         "| | $ a year | Net | Trades | Win rate | Green days | Worst drop | Sharpe (a year) |", "|---|---|---|---|---|---|---|---|"]
    fmt = lambda x: "-" if x is None else format(x, ".0%")  # noqa: E731
    for name, v in (("Pair, as tested (judged)", a), ("Noise-band part alone", nb), ("Brooks part alone", bh),
                    ("Pair, live version (not judged)", lv)):
        L.append(f"| {name} | {u(v['per_year'])} | {u(v['net'])} | {v['trades']} | {fmt(v['win_rate'])} | "
                 f"{fmt(v['green_days'])} | {u(v['worst_drop'])} | {v['sharpe']:.2f} |")
    d = r["design"]
    L += ["", f"Design years for comparison: Sharpe {d['sharpe']:.2f}, worst drop {u(d['worst_drop'])} (2016-2024), "
          f"{u(d['per_year_2019_2024'])} a year (2019-2024).", "",
          "| Year | Pair, as tested | Noise-band part | Brooks part | Live version | SPY bought and held ($100,000) |",
          "|---|---|---|---|---|---|"]
    for y in sorted(a["by_year"]):
        L.append(f"| {y} | {u(a['by_year'][y])} | {u(nb['by_year'].get(y, 0))} | {u(bh['by_year'].get(y, 0))} | "
                 f"{u(lv['by_year'].get(y, 0))} | {u(sp.get('by_year', {}).get(y, 0))} |")
    L += ["", f"SPY bought and held, same dates: {u(sp.get('net', 0))}, worst drop {u(sp.get('worst_drop', 0))}.",
          f"Overlap: {r['overlap']}"]
    return "\n".join(L) + "\n"
