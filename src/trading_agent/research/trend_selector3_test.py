"""Trend-day selector, version 3: the news group again, with the free sources reloaded (Dec 28 2026). Written down
before this test: knowledge-base/strategies/trend_day_selector/README.md ("Version 3"). 2021-2024 is a second look for
this predictor, so the news group must also add to the previous-sessions group. Counted under the fresh test count.
Run with ``research cand --rules trend_selector3``.
"""

from __future__ import annotations

import json
import random
import statistics

from ..clock import session_day
from ..review.ladder import RANDOM_MIN_BEAT
from . import calendar as cal
from . import fresh_list2_test as f2
from . import trend_selector2_test as t2
from . import trend_selector_test as v1
from . import trend_test as tt  # noqa: F401
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "trend-selector3"
TRIALS_FILE = tc.NEW_FILE
N3 = ["gap", "cpi", "jobs", "fomc", "earn", "nsurge", "nbuild", "nonews"]
VERSIONS = {"N3": N3, "P+N3": t2.GROUPS["P"] + N3}
REFERENCE = {"P": t2.GROUPS["P"]}       # version 2's previous-sessions group, re-run for the comparison (not a trial)
AUC_GAIN = 0.01


def table(ser, tags) -> list[dict]:
    rows = t2.table(ser, tags)
    for x in rows:
        t = tags.get(x["day"], {})
        x["nsurge"] = float(len(t.get("news_surge", [])))
        x["nbuild"] = float(len(t.get("news_build", [])))
    return rows


def judge(tab, cols, runs: int = 1000, seed: int = 85) -> dict:
    pick = [x for x in tab if x["year"] in v1.PICK_YEARS]
    jud = [x for x in tab if x["year"] in v1.JUDGE_YEARS]
    if not pick or not jud:
        return {"passed": False}
    base_j = statistics.fmean(x["y"] for x in jud)
    m = t2._fit([[x[c] for c in cols] for x in pick], [x["y"] for x in pick])
    pp = [t2._prob(m, [x[c] for c in cols]) for x in pick]
    thr = sorted(pp)[int(len(pp) * (1 - t2.TOP))]
    pj = [t2._prob(m, [x[c] for c in cols]) for x in jud]
    fj = [x for x, p in zip(jud, pj) if p >= thr]
    rate_j = statistics.fmean(x["y"] for x in fj) if fj else 0.0
    pools: dict = {}
    for x in jud:
        pools.setdefault((x["sym"], x["year"]), []).append(x)
    need: dict = {}
    for x in fj:
        need[(x["sym"], x["year"])] = need.get((x["sym"], x["year"]), 0) + 1
    cand = sum(x["y"] for x in fj)
    rng = random.Random(seed)
    beats = sum(1 for _ in range(runs) if sum(sum(y["y"] for y in rng.sample(pools[k], n)) for k, n in need.items()) < cand)
    lift = rate_j / base_j if base_j else 0.0
    return {"auc_pick": t2.auc(pp, [x["y"] for x in pick]), "auc_judge": t2.auc(pj, [x["y"] for x in jud]),
            "flagged_judge": len(fj), "rate_judge": round(rate_j, 4), "lift_judge": round(lift, 3),
            "beat_random": round(beats / runs, 3) if fj else 0.0,
            "weights": dict(zip(cols, [round(w, 3) for w in m["w"]])),
            "alone_ok": bool(fj) and lift >= v1.LIFT_MIN and beats / runs >= RANDOM_MIN_BEAT}


def run(bars, base: dict, files=None) -> dict:
    bars = [b for b in bars if b.symbol in v1.SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser = f2._ser(bars, v1.SYMS)
    days = sorted({r["day"] for s in v1.SYMS for r in ser.get(s, [])})
    tags, notes = cal.build(days, files)
    tab = table(ser, tags)
    out = {"n_new": tc.n_new(files) + len(VERSIONS), "n_old": tc.n_old(files) + len(VERSIONS), "event_notes": notes,
           "sessions_with_cpi": sum(1 for t in tags.values() if "cpi" in t),
           "sessions_with_jobs": sum(1 for t in tags.values() if "jobs" in t),
           "sessions_with_news_flags": sum(1 for t in tags.values() if t.get("news_surge") or t.get("news_build")),
           "versions": {k: judge(tab, cols) for k, cols in {**REFERENCE, **VERSIONS}.items()}}
    v = out["versions"]
    gain = (v["P+N3"].get("auc_judge", 0) - v["P"].get("auc_judge", 0)) if "auc_judge" in v.get("P", {}) else 0.0
    out["auc_gain_over_P"] = round(gain, 3)
    out["passed"] = bool(v["N3"].get("alone_ok") and gain >= AUC_GAIN)
    return out


def trial_lines(r: dict, stamp: str) -> str:
    return "".join(json.dumps({"key": f"TDS3|{k}", "run": stamp, "stage": "trend-selector-3",
                               "n": r["versions"][k].get("flagged_judge", 0), "lift_judge": r["versions"][k].get("lift_judge"),
                               "passed": r["passed"]}, sort_keys=True) + "\n" for k in VERSIONS)


def report(r: dict, stamp: str) -> str:
    L = [f"# Trend-day selector, version 3: the news group with the free sources reloaded ({stamp})", "",
         "Rules written first: knowledge-base/strategies/trend_day_selector/README.md (Version 3). Fit on 2016-2020, "
         "judged on 2021-2024, a second look for this predictor. History only.", "",
         f"## Verdict: {'PASSED' if r['passed'] else 'failed'}", "",
         f"Fresh count: {r['n_new']} (old count on record: {r['n_old']}). AUC gain of adding news to previous sessions on "
         f"2021-2024: {r['auc_gain_over_P']:+.3f} (needs +0.010).", "",
         f"Data: {r['sessions_with_cpi']} CPI days, {r['sessions_with_jobs']} jobs-report days, "
         f"{r['sessions_with_news_flags']} sessions with a news surge or build-up. Sources: "
         + "; ".join(f"{k}: {v}" for k, v in r["event_notes"].items()), "",
         "| Inputs | AUC 2016-20 | AUC 2021-24 | Flagged 2021-24 | Strong rate | Lift | Beat random |", "|---|---|---|---|---|---|---|"]
    for k, v in r["versions"].items():
        if "auc_judge" in v:
            L.append(f"| {k}{' (reference, not a trial)' if k in REFERENCE else ''} | {v['auc_pick']:.3f} | {v['auc_judge']:.3f} | "
                     f"{v['flagged_judge']} | {v['rate_judge']:.1%} | {v['lift_judge']:.2f} | {v['beat_random']:.0%} |")
    L += ["", "```", json.dumps(r, indent=1, default=str)[:12000], "```"]
    return "\n".join(L) + "\n"
