"""The one run on the locked vault (2025 onward) for leads that passed every design-year check.

Pass rules are fixed in advance (knowledge-base/research/patterns/vault-plan-*.md, committed before
the run): a lead passes when, on vault sessions only, it made money after costs AND beat at least
95% of 200 random-entry runs (same trades count, same holds, same spread). Nothing is tuned here:
the lead runs exactly as written. Each lead is logged as used BEFORE any result is computed, so a
crash or a rerun can never give a second look (Nil, Dec 14: one vault run).
"""

from __future__ import annotations

import random
import statistics

from ..review.ladder import RANDOM_MIN_BEAT
from . import hypotheses as hy
from .days import build_days
from .ladder import RANDOM_RUNS, _random_total, _trades
from .vault import VAULT_START, check_unused, log_runs


def run(bars, files, leads: list[str], runs: int = RANDOM_RUNS, seed: int = 1, design: dict | None = None) -> list[dict]:
    """``bars``: the lead ETFs from late 2024 (for the rules' look-back) through the vault.
    ``design``: optional lead -> design-year result row (ladder json), to compare against."""
    check_unused(files, leads)
    log_runs(files, [{"candidate": lead, "status": "started"} for lead in leads])
    by_sym = build_days(bars)
    hyps = {v: h for v, h, skip in hy.variants() if not skip}
    out = []
    for lead in leads:
        parts = lead.split("|")
        vid, sym = parts[0], parts[1]
        way = -1 if "fade" in parts[2:] else 1
        h = hyps[vid]
        days = [d for d in by_sym.get(sym, []) if d.complete() and d.day >= VAULT_START]
        tr = _trades(days, h, way)
        by_day: dict[str, float] = {}
        for day, _, _, _, net in tr:
            by_day[day] = by_day.get(day, 0.0) + net
        years: dict[str, float] = {}
        for day, v in by_day.items():
            years[day[:4]] = years.get(day[:4], 0.0) + v
        total = sum(by_day.values())
        rng = random.Random(seed)
        rand = [_random_total(days, tr, rng) for _ in range(runs)] if tr else [0.0]
        beat = sum(1 for x in rand if total > x) / len(rand)
        nets = [x[4] for x in tr]
        row = {"lead": lead, "sessions": len(days), "first_day": days[0].day if days else None,
               "last_day": days[-1].day if days else None, "trades": len(tr),
               "net_bps_total": round(total, 1), "net_bps_per_trade": round(total / len(tr), 2) if tr else 0.0,
               "win_rate": round(sum(1 for x in nets if x > 0) / len(nets), 3) if nets else 0.0,
               "years": {y: round(v, 1) for y, v in sorted(years.items())},
               "beat_random": round(beat, 3), "random_median_bps": round(statistics.median(rand), 1),
               "checks": {"made_money": total > 0, "random": beat >= RANDOM_MIN_BEAT}}
        row["passed"] = all(row["checks"].values())
        d = (design or {}).get(lead.removesuffix("|wide"))
        if d:
            row["design_net_bps_per_trade"] = d.get("net_bps_per_trade")
            row["design_trades_per_year"] = round(d.get("trades", 0) / max(len(d.get("years", {})), 1), 1)
        out.append(row)
    log_runs(files, [{"candidate": r["lead"], "status": "result", "passed": r["passed"], "trades": r["trades"],
                      "net_bps_total": r["net_bps_total"], "beat_random": r["beat_random"]} for r in out])
    return out


def report(res: list[dict], stamp: str) -> str:
    L = [f"# One-time vault run ({stamp})", "",
         f"Sessions from {VAULT_START} on, never used in design. Each lead ran once, exactly as written. "
         f"Pass (fixed beforehand): made money after costs and beat {RANDOM_MIN_BEAT:.0%} of {RANDOM_RUNS} random-entry runs.", "",
         "| Lead | Sessions | Trades | Net bps a trade | Win rate | Net bps total | Beat random | Design net bps a trade | Passed |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        L.append(f"| {r['lead']} | {r['sessions']} | {r['trades']} | {r['net_bps_per_trade']} | {r['win_rate']:.0%} | "
                 f"{r['net_bps_total']} | {r['beat_random']:.0%} | {r.get('design_net_bps_per_trade', '-')} | "
                 f"{'yes' if r['passed'] else 'no'} |")
    L += [""] + [f"- {r['lead']}: by year (bps) " + ", ".join(f"{y} {v}" for y, v in r["years"].items())
                 + f"; sessions {r['first_day']} to {r['last_day']}." for r in res]
    L += ["", "A lead that passed goes next to the 3 independent reviewers, then shadow and at least 50 paper "
          "trades (Nil, Dec 14). A lead that failed is not retried on the vault."]
    return "\n".join(L) + "\n"
