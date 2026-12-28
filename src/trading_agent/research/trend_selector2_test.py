"""Trend-day selector, version 2: previous sessions, news and the open, and today's first half hour, each timed by
when it was public (Nil, Dec 28 2026: "Doesn't the news and the previous few sessions trends contribute to telling the
trend early?"). Written down before this test: knowledge-base/strategies/trend_day_selector/README.md ("Version 2").
Counted under the fresh test count. Run with ``research cand --rules trend_selector2``.
"""

from __future__ import annotations

import json
import math
import random
import statistics

from ..clock import session_day
from ..review.ladder import DSR_MIN, PBO_MAX, RANDOM_MIN_BEAT, deflated_sharpe, pbo
from ..universe import costs_for
from . import calendar as cal
from . import fresh_list2_test as f2
from . import swing_trend_test as sw
from . import trend_selector_test as v1
from . import trend_test as tt
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "trend-selector2"
TRIALS_FILE = tc.NEW_FILE
SYMS = v1.SYMS
PICK, JUDGE = v1.PICK_YEARS, v1.JUDGE_YEARS
GROUPS = {"P": ["ret1", "ret3", "ret5", "prng", "coil", "ploc", "nstrong5", "volreg", "trend"],
          "N": ["gap", "cpi", "jobs", "fomc", "earn", "news", "nonews"],
          "T": ["mv10", "rng10", "eff10", "loc10"]}
VERSIONS = {"P": ["P"], "N": ["N"], "T": ["T"], "P+N": ["P", "N"], "P+N+T": ["P", "N", "T"]}
TOP = 0.20
L2 = 0.01
ITERS = 400
LR = 0.5
WARM = 120
ENTRY_SLOT = 6   # the 10:00 bar


def _tagged(tags, day, *keys) -> float:
    t = tags.get(day, {})
    return 1.0 if any(k in t for k in keys) else 0.0


def features(rows, i, tags) -> dict:
    r, p = rows[i], rows[i - 1]
    D = v1.atr14(rows, i)
    px = p["c"]
    dn = D if D > 0 else 1e-9
    rngs = [x["h"] - x["l"] for x in rows[i - 7:i]]
    coil = 1.0 if (p["h"] - p["l"]) <= min(rngs) or (p["h"] <= rows[i - 2]["h"] and p["l"] >= rows[i - 2]["l"]) else 0.0
    pr = p["h"] - p["l"]
    atrs = [v1.atr14(rows, k) for k in range(i - 100, i, 5)]
    med = statistics.median(atrs) if atrs else D
    t = tags.get(r["day"], {})
    d = r["d"]
    o0 = d.o[0]
    c5 = d.close_upto(5)
    hs = [x for x in d.h[:6] if x is not None]
    ls = [x for x in d.l[:6] if x is not None]
    cs = [x for x in d.c[:6] if x is not None]
    path = sum(abs(cs[k] - cs[k - 1]) for k in range(1, len(cs))) + (abs(cs[0] - o0) if cs and o0 else 0.0)
    mid = (max(hs) + min(ls)) / 2 if hs and ls else c5
    return {
        "ret1": (p["c"] - p["o"]) / dn, "ret3": (p["c"] - rows[i - 4]["c"]) / dn, "ret5": (p["c"] - rows[i - 6]["c"]) / dn,
        "prng": pr / dn, "coil": coil, "ploc": abs(((p["c"] - p["l"]) / pr if pr > 0 else 0.5) - 0.5),
        "nstrong5": float(sum(1 for x in rows[i - 5:i] if v1.strong(x) != 0)),
        "volreg": D / med if med else 1.0, "trend": float(sw.trend(p)) if p.get("ok") else 0.0,
        "gap": abs(r["o"] - px) / dn, "cpi": _tagged(tags, r["day"], "cpi"), "jobs": _tagged(tags, r["day"], "jobs"),
        "fomc": _tagged(tags, r["day"], "fomc"),
        "earn": _tagged(tags, r["day"], "earnings_mega_tech"),
        "news": float(len(t.get("news_surge", [])) + len(t.get("news_build", []))),
        "nonews": 1.0 if r["day"] < "2017-02-01" else 0.0,
        "mv10": abs((c5 or o0) - o0) / dn if o0 else 0.0, "rng10": (max(hs) - min(ls)) / dn if hs and ls else 0.0,
        "eff10": abs((c5 or o0) - o0) / path if path > 0 and o0 else 0.0,
        "loc10": abs((c5 - mid) / (max(hs) - min(ls))) if hs and ls and max(hs) > min(ls) and c5 else 0.0,
        "dir10": 1 if c5 and o0 and c5 > o0 else -1 if c5 and o0 and c5 < o0 else 0}


def table(ser, tags) -> list[dict]:
    out = []
    for sym in SYMS:
        rows = ser.get(sym, [])
        for i in range(WARM + 1, len(rows)):
            d = rows[i]["d"]
            if d.o[0] is None or d.close_upto(5) is None:
                continue
            out.append({"sym": sym, "i": i, "day": rows[i]["day"], "year": rows[i]["day"][:4],
                        "y": 1.0 if v1.strong(rows[i]) != 0 else 0.0, **features(rows, i, tags)})
    return out


def _fit(X, y):
    n, k = len(X), len(X[0])
    mu = [statistics.fmean(c) for c in zip(*X)]
    sd = [statistics.pstdev(c) or 1.0 for c in zip(*X)]
    Z = [[(x - m) / s for x, m, s in zip(row, mu, sd)] for row in X]
    w, b = [0.0] * k, 0.0
    for _ in range(ITERS):
        gw, gb = [0.0] * k, 0.0
        for z, t in zip(Z, y):
            e = 1 / (1 + math.exp(-max(-30.0, min(30.0, b + sum(a * c for a, c in zip(w, z)))))) - t
            gb += e
            for j in range(k):
                gw[j] += e * z[j]
        b -= LR * gb / n
        w = [wj - LR * (g / n + L2 * wj) for wj, g in zip(w, gw)]
    return {"mu": mu, "sd": sd, "w": w, "b": b}


def _prob(m, row):
    z = [(x - a) / s for x, a, s in zip(row, m["mu"], m["sd"])]
    return 1 / (1 + math.exp(-max(-30.0, min(30.0, m["b"] + sum(a * c for a, c in zip(m["w"], z))))))


def auc(p, y) -> float:
    pos = [a for a, t in zip(p, y) if t]
    neg = [a for a, t in zip(p, y) if not t]
    if not pos or not neg:
        return 0.5
    order = sorted(range(len(p)), key=lambda k: p[k])
    ranks = [0.0] * len(p)
    for r_, k in enumerate(order, 1):
        ranks[k] = r_
    rp = sum(ranks[k] for k, t in enumerate(y) if t)
    return round((rp - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)), 3)


def predictors(tab, runs: int = 1000, seed: int = 83) -> dict:
    pick = [x for x in tab if x["year"] in PICK]
    judge = [x for x in tab if x["year"] in JUDGE]
    base_p = statistics.fmean(x["y"] for x in pick) if pick else 0.0
    base_j = statistics.fmean(x["y"] for x in judge) if judge else 0.0
    out = {"base_pick": round(base_p, 4), "base_judge": round(base_j, 4), "versions": {}}
    pools: dict = {}
    for x in judge:
        pools.setdefault((x["sym"], x["year"]), []).append(x)
    for name, groups in VERSIONS.items():
        cols = [c for g in groups for c in GROUPS[g]]
        if not pick or not judge:
            out["versions"][name] = {"passed": False}
            continue
        m = _fit([[x[c] for c in cols] for x in pick], [x["y"] for x in pick])
        pp = [_prob(m, [x[c] for c in cols]) for x in pick]
        thr = sorted(pp)[int(len(pp) * (1 - TOP))]
        pj = [_prob(m, [x[c] for c in cols]) for x in judge]
        for x, pr in zip(pick, pp):
            x[f"f_{name}"] = pr >= thr
        for x, pr in zip(judge, pj):
            x[f"f_{name}"] = pr >= thr
        fj = [x for x in judge if x[f"f_{name}"]]
        rate_j = statistics.fmean(x["y"] for x in fj) if fj else 0.0
        cand = sum(x["y"] for x in fj)
        need: dict = {}
        for x in fj:
            need[(x["sym"], x["year"])] = need.get((x["sym"], x["year"]), 0) + 1
        rng = random.Random(seed)
        beats = sum(1 for _ in range(runs)
                    if sum(sum(y["y"] for y in rng.sample(pools[k], n)) for k, n in need.items()) < cand)
        lift = rate_j / base_j if base_j else 0.0
        out["versions"][name] = {"inputs": cols, "auc_pick": auc(pp, [x["y"] for x in pick]),
                                 "auc_judge": auc(pj, [x["y"] for x in judge]), "flagged_judge": len(fj),
                                 "rate_judge": round(rate_j, 4), "lift_judge": round(lift, 3),
                                 "beat_random": round(beats / runs, 3) if fj else 0.0,
                                 "weights": dict(zip(cols, [round(w, 3) for w in m["w"]])),
                                 "passed": bool(fj) and lift >= v1.LIFT_MIN and beats / runs >= RANDOM_MIN_BEAT}
    return out


def raw_trade(sym, rows, i, side) -> dict | None:
    """Enter at the 10:00 bar's open in ``side``; stop beyond the 09:30-10:00 opposite extreme; trail swings."""
    d = rows[i]["d"]
    if side == 0 or d.o[ENTRY_SLOT] is None:
        return None
    c = costs_for(sym)
    fill = d.o[ENTRY_SLOT] + side * c.half_spread
    lows = [x for x in d.l[:ENTRY_SLOT] if x is not None]
    highs = [x for x in d.h[:ENTRY_SLOT] if x is not None]
    if not lows or not highs:
        return None
    stop = (min(lows) - 0.01) if side > 0 else (max(highs) + 0.01)
    rps = (fill - stop) * side
    if rps <= 0:
        return None
    slip = c.stop_slippage_bps / 1e4
    exit_ = None
    for m in range(ENTRY_SLOT, 77):
        if d.l[m] is None:
            continue
        if (side > 0 and d.l[m] <= stop) or (side < 0 and d.h[m] >= stop):
            px = stop if m == ENTRY_SLOT else (min(stop, d.o[m]) if side > 0 else max(stop, d.o[m]))
            exit_ = px * (1 - slip * side) - side * c.half_spread
            break
        j = m - 2
        if j >= ENTRY_SLOT and all(d.l[x] is not None for x in range(j - 2, j + 3)):
            if side > 0 and all(d.l[j] <= d.l[x] for x in (j - 2, j - 1, j + 1, j + 2)):
                stop = max(stop, d.l[j] - 0.01)
            if side < 0 and all(d.h[j] >= d.h[x] for x in (j - 2, j - 1, j + 1, j + 2)):
                stop = min(stop, d.h[j] + 0.01)
    if exit_ is None:
        if d.o[77] is None:
            return None
        exit_ = d.o[77] - side * c.half_spread
    return {"sym": sym, "day": rows[i]["day"], "year": rows[i]["day"][:4], "side": side, "entry": fill,
            "exit": exit_, "rps": rps}


def trades_on(ser, picks) -> list[dict]:
    raw = [x for x in (raw_trade(s, ser[s], i, sd) for s, i, sd in picks) if x]
    return v1.size(raw)


def random_draws(cand_net, picks, ser, tab, runs: int = tt.RANDOM_RUNS, seed: int = 93) -> dict:
    pools: dict = {}
    for x in tab:
        pools.setdefault((x["sym"], x["year"]), []).append((x["i"], x["dir10"]))
    need: dict = {}
    for s, i, _ in picks:
        key = (s, ser[s][i]["day"][:4])
        need[key] = need.get(key, 0) + 1
    rng = random.Random(seed)
    nets = []
    for _ in range(runs):
        pk = [(k[0], i, sd) for k, n in need.items() for i, sd in rng.sample(pools[k], min(n, len(pools[k])))]
        nets.append(sum(t["net"] for t in trades_on(ser, pk)))
    return {"runs": runs, "beat": round(sum(1 for n in nets if n < cand_net) / runs, 3),
            "candidate_net": round(cand_net, 2), "random_median": round(statistics.median(nets), 2)}


def run(bars, base: dict, files=None, runs: int = tt.RANDOM_RUNS) -> dict:
    bars = [b for b in bars if b.symbol in SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser = f2._ser(bars, SYMS)
    days = sorted({r["day"] for s in SYMS for r in ser.get(s, [])})
    years = sorted({d[:4] for d in days})
    tags, notes = cal.build(days, files)
    tab = table(ser, tags)
    pred = predictors(tab)
    picks = [(x["sym"], x["i"], x["dir10"]) for x in tab if x.get("f_P+N+T")]
    allp = [(x["sym"], x["i"], x["dir10"]) for x in tab]
    res = {"TRADE": trades_on(ser, picks), "CONTROL": trades_on(ser, allp)}
    n_new = tc.n_new(files) + len(VERSIONS) + len(res)
    n_old = tc.n_old(files) + len(VERSIONS) + len(res)
    daily = {k: f2.daily_list(v, days) for k, v in res.items()}
    p_val = pbo(list(daily.values()))
    o2, _ = f2.option2_daily(bars, base, days)
    news_cover = sorted({d for d, t in tags.items() if t.get("news_surge") or t.get("news_build")})
    out = {"years": years, "n_new": n_new, "n_old": n_old, "pbo": round(p_val, 3), "predictors": pred,
           "event_notes": notes, "news_sessions_flagged": len(news_cover),
           "option2_alone": f2.stats(o2, days, years), "configs": {}}
    for k, trades in res.items():
        s = f2.stats(daily[k], days, years, trades)
        part = {nm: round(sum(t["net"] for t in trades if t["year"] in ys), 2)
                for nm, ys in (("2016-2020", PICK), ("2021-2024", JUDGE))}
        sides = {nm: {"trades": sum(1 for t in trades if t["side"] == sd),
                      "net": round(sum(t["net"] for t in trades if t["side"] == sd), 2)}
                 for sd, nm in ((1, "long"), (-1, "short"))}
        rnd = random_draws(s["net"], picks, ser, tab, runs) if k == "TRADE" else None
        r = [x / v1.EQUITY for x in daily[k]]
        dsr = deflated_sharpe(r, n_new) if trades else 0.0
        checks = {"predictor": pred["versions"].get("P+N+T", {}).get("passed", False), "net": s["net"] > 0,
                  "years": s["up"] >= 7, "beat_random": bool(rnd and rnd["beat"] >= RANDOM_MIN_BEAT),
                  "deflated_sharpe": dsr >= DSR_MIN, "pbo": p_val < PBO_MAX}
        if k == "CONTROL":
            checks = {"control (not a pick)": False}
        out["configs"][k] = {**s, **sides, "by_part": part, "random": rnd, "dsr_fresh": round(dsr, 3),
                             "with_option2": f2.stats([a + b for a, b in zip(daily[k], o2)], days, years),
                             "checks": checks, "passed": all(checks.values())}
    out["passed_any"] = [k for k, v in out["configs"].items() if v["passed"]]
    return out


def trial_lines(r: dict, stamp: str) -> str:
    L = [{"key": f"TDS2|{k}", "run": stamp, "stage": "trend-selector-2", "n": v.get("flagged_judge", 0),
          "lift_judge": v.get("lift_judge"), "passed": v.get("passed", False)}
         for k, v in r["predictors"]["versions"].items()]
    L += [{"key": f"TDS2|{k}", "run": stamp, "stage": "trend-selector-2", "n": v["trades"], "net_usd": v["net"],
           "passed": v["passed"]} for k, v in r["configs"].items()]
    return "".join(json.dumps(x, sort_keys=True) + "\n" for x in L)


def report(r: dict, stamp: str) -> str:
    u = sw._usd
    pr = r["predictors"]
    L = [f"# Trend-day selector, version 2: previous sessions, news and the first half hour ({stamp})", "",
         "Design years 2016-2024 only (2025-2026 locked). Rules written first: knowledge-base/strategies/"
         "trend_day_selector/README.md (Version 2). Fit on 2016-2020, judged on 2021-2024. History only.", "",
         "## Verdict", "", ("PASSED: " + ", ".join(r["passed_any"])) if r["passed_any"] else "Nothing passed.", "",
         f"Fresh count: {r['n_new']} trials (old count on record: {r['n_old']}). PBO {r['pbo']:.2f}.", "",
         f"Strong trend days: {pr['base_pick']:.1%} of fund-days in 2016-2020, {pr['base_judge']:.1%} in 2021-2024.", "",
         "## What each group of inputs tells, on 2021-2024 (unseen by the fit)", "",
         "| Inputs | AUC 2016-20 | AUC 2021-24 | Flagged 2021-24 | Strong rate | Lift | Beat random | Passed |",
         "|---|---|---|---|---|---|---|---|"]
    names = {"P": "Previous sessions", "N": "News and the open", "T": "First half hour", "P+N": "Before the open (P+N)",
             "P+N+T": "All three"}
    for k, v in pr["versions"].items():
        if "auc_judge" not in v:
            continue
        L.append(f"| {names[k]} | {v['auc_pick']:.3f} | {v['auc_judge']:.3f} | {v['flagged_judge']} | {v['rate_judge']:.1%} | "
                 f"{v['lift_judge']:.2f} | {v['beat_random']:.0%} | {'yes' if v['passed'] else 'no'} |")
    L += ["", f"News coverage: {r['news_sessions_flagged']} sessions with a GDELT surge or build-up. Sources: "
              + "; ".join(f"{k}: {v}" for k, v in r["event_notes"].items()), "",
          "## The trade (P+N+T flagged days, 10:00 entry)", "",
          "| | $ a day | $ a month | Trades | 2016-20 | 2021-24 | Years up | Worst drop | Worst day | Days losing over $1,000 | Win rate | Beat random | Deflated Sharpe | Passed |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in r["configs"].items():
        rb = v["random"]["beat"] if v["random"] else None
        L.append(f"| {k} | {u(v['per_day'])} | {u(v['per_month'])} | {v['trades']} | {u(v['by_part']['2016-2020'])} | "
                 f"{u(v['by_part']['2021-2024'])} | {v['years_up']} | {u(v['worst_drop'])} | {u(v['worst_day'])} | "
                 f"{v['days_over_1000_loss']} | {'-' if v['win_rate'] is None else format(v['win_rate'], '.0%')} | "
                 f"{'-' if rb is None else format(rb, '.0%')} | {v['dsr_fresh']:.2f} | {'yes' if v['passed'] else 'no'} |")
    o = r["option2_alone"]
    L += ["", f"Option 2 alone: {u(o['per_day'])} a day, worst drop {u(o['worst_drop'])}.", ""]
    for k, v in r["configs"].items():
        w = v["with_option2"]
        L.append(f"- {k} + option 2: {u(w['per_day'])} a day, worst drop {u(w['worst_drop'])}, worst day {u(w['worst_day'])}, "
                 f"days losing over $1,000: {w['days_over_1000_loss']}, {w['years_up']} years up.")
    L += ["", "Failed checks: " + "; ".join(f"{k}: " + (", ".join(c for c, ok in v["checks"].items() if not ok) or "none")
                                           for k, v in r["configs"].items()),
          "", "```", json.dumps({k: v for k, v in r.items() if k != "configs"}, indent=1, default=str)[:12000], "```"]
    return "\n".join(L) + "\n"
