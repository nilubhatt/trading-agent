"""Trend-day selector, version 4: the before-the-open predictor (version 2's P+N) as a filter on an opening-range
breakout (Dec 28 2026). Written down before this test: knowledge-base/strategies/trend_day_selector/README.md
("Version 4"). Counted under the fresh test count. Run with ``research cand --rules trend_selector4``.
"""

from __future__ import annotations

import json
import random
import statistics

from ..clock import session_day
from ..review.ladder import DSR_MIN, PBO_MAX, RANDOM_MIN_BEAT, deflated_sharpe, pbo
from ..universe import costs_for
from . import calendar as cal
from . import fresh_list2_test as f2
from . import swing_trend_test as sw
from . import trend_selector2_test as t2
from . import trend_selector_test as v1
from . import trend_test as tt
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "trend-selector4"
TRIALS_FILE = tc.NEW_FILE
COLS = t2.GROUPS["P"] + t2.GROUPS["N"]
OR_END = 6        # 09:30-10:00 = slots 0-5
LAST_SIGNAL = 29  # the 11:55 bar


def flag_days(tab) -> None:
    pick = [x for x in tab if x["year"] in v1.PICK_YEARS]
    m = t2._fit([[x[c] for c in COLS] for x in pick], [x["y"] for x in pick])
    pp = [t2._prob(m, [x[c] for c in COLS]) for x in pick]
    thr = sorted(pp)[int(len(pp) * (1 - t2.TOP))] if pp else 1.0
    for x in tab:
        x["flag"] = t2._prob(m, [x[c] for c in COLS]) >= thr


def raw_trade(sym, rows, i) -> dict | None:
    d = rows[i]["d"]
    hs = [x for x in d.h[:OR_END] if x is not None]
    ls = [x for x in d.l[:OR_END] if x is not None]
    if not hs or not ls:
        return None
    hi, lo = max(hs), min(ls)
    k = side = None
    for m in range(OR_END, LAST_SIGNAL + 1):
        if d.c[m] is None:
            continue
        if d.c[m] > hi:
            k, side = m, 1
            break
        if d.c[m] < lo:
            k, side = m, -1
            break
    if k is None or d.o[k + 1] is None:
        return None
    c = costs_for(sym)
    e = k + 1
    fill = d.o[e] + side * c.half_spread
    stop = lo - 0.01 if side > 0 else hi + 0.01
    rps = (fill - stop) * side
    if rps <= 0:
        return None
    slip = c.stop_slippage_bps / 1e4
    exit_ = None
    for m in range(e, 77):
        if d.l[m] is None:
            continue
        if (side > 0 and d.l[m] <= stop) or (side < 0 and d.h[m] >= stop):
            px = stop if m == e else (min(stop, d.o[m]) if side > 0 else max(stop, d.o[m]))
            exit_ = px * (1 - slip * side) - side * c.half_spread
            break
        j = m - 2
        if j >= e and all(d.l[x] is not None for x in range(j - 2, j + 3)):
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
    return v1.size([x for x in (raw_trade(s, ser[s], i) for s, i in picks) if x])


def random_draws(cand_net, picks, ser, tab, runs: int = tt.RANDOM_RUNS, seed: int = 95) -> dict:
    pools: dict = {}
    for x in tab:
        pools.setdefault((x["sym"], x["year"]), []).append(x["i"])
    need: dict = {}
    for s, i in picks:
        key = (s, ser[s][i]["day"][:4])
        need[key] = need.get(key, 0) + 1
    rng = random.Random(seed)
    nets = [sum(t["net"] for t in trades_on(ser, [(k[0], i) for k, n in need.items()
                                                  for i in rng.sample(pools[k], min(n, len(pools[k])))]))
            for _ in range(runs)]
    return {"runs": runs, "beat": round(sum(1 for n in nets if n < cand_net) / runs, 3),
            "candidate_net": round(cand_net, 2), "random_median": round(statistics.median(nets), 2) if nets else 0.0}


def run(bars, base: dict, files=None, runs: int = tt.RANDOM_RUNS) -> dict:
    bars = [b for b in bars if b.symbol in v1.SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser = f2._ser(bars, v1.SYMS)
    days = sorted({r["day"] for s in v1.SYMS for r in ser.get(s, [])})
    years = sorted({d[:4] for d in days})
    tags, _ = cal.build(days, files)
    tab = t2.table(ser, tags)
    flag_days(tab)
    picks = [(x["sym"], x["i"]) for x in tab if x["flag"]]
    allp = [(x["sym"], x["i"]) for x in tab]
    res = {"TRADE": trades_on(ser, picks), "CONTROL": trades_on(ser, allp)}
    n_new = tc.n_new(files) + len(res)
    n_old = tc.n_old(files) + len(res)
    daily = {k: f2.daily_list(v, days) for k, v in res.items()}
    p_val = pbo(list(daily.values()))
    o2, _ = f2.option2_daily(bars, base, days)
    out = {"years": years, "n_new": n_new, "n_old": n_old, "pbo": round(p_val, 3), "flagged_days": len(picks),
           "option2_alone": f2.stats(o2, days, years), "configs": {}}
    for k, trades in res.items():
        s = f2.stats(daily[k], days, years, trades)
        part = {nm: round(sum(t["net"] for t in trades if t["year"] in ys), 2)
                for nm, ys in (("2016-2020", v1.PICK_YEARS), ("2021-2024", v1.JUDGE_YEARS))}
        sides = {nm: {"trades": sum(1 for t in trades if t["side"] == sd),
                      "net": round(sum(t["net"] for t in trades if t["side"] == sd), 2)}
                 for sd, nm in ((1, "long"), (-1, "short"))}
        rnd = random_draws(s["net"], picks, ser, tab, runs) if k == "TRADE" else None
        r = [x / v1.EQUITY for x in daily[k]]
        dsr = deflated_sharpe(r, n_new) if trades else 0.0
        checks = {"net": s["net"] > 0, "years": s["up"] >= 7, "beat_random": bool(rnd and rnd["beat"] >= RANDOM_MIN_BEAT),
                  "deflated_sharpe": dsr >= DSR_MIN, "pbo": p_val < PBO_MAX, "2021-2024": part["2021-2024"] > 0}
        if k == "CONTROL":
            checks = {"control (not a pick)": False}
        out["configs"][k] = {**s, **sides, "by_part": part, "random": rnd, "dsr_fresh": round(dsr, 3),
                             "with_option2": f2.stats([a + b for a, b in zip(daily[k], o2)], days, years),
                             "checks": checks, "passed": all(checks.values())}
    out["passed_any"] = [k for k, v in out["configs"].items() if v["passed"]]
    return out


def trial_lines(r: dict, stamp: str) -> str:
    return "".join(json.dumps({"key": f"TDS4|{k}", "run": stamp, "stage": "trend-selector-4", "n": v["trades"],
                               "net_usd": v["net"], "passed": v["passed"]}, sort_keys=True) + "\n"
                   for k, v in r["configs"].items())


def report(r: dict, stamp: str) -> str:
    u = sw._usd
    L = [f"# Trend-day selector, version 4: opening-range breakout on predicted trend days ({stamp})", "",
         "Rules written first: knowledge-base/strategies/trend_day_selector/README.md (Version 4). SPY, QQQ, IWM; $250 a "
         "bet. History only.", "", "## Verdict", "",
         ("PASSED: " + ", ".join(r["passed_any"])) if r["passed_any"] else "Nothing passed.", "",
         f"Fresh count: {r['n_new']} (old count on record: {r['n_old']}). PBO {r['pbo']:.2f}. Flagged fund-days: {r['flagged_days']}.", "",
         "| | $ a day | $ a month | Trades | 2016-20 | 2021-24 | Years up | Worst drop | Worst day | Days losing over $1,000 | Win rate | Long | Short | Beat random | Deflated Sharpe | Passed |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in r["configs"].items():
        rb = v["random"]["beat"] if v["random"] else None
        L.append(f"| {k} | {u(v['per_day'])} | {u(v['per_month'])} | {v['trades']} | {u(v['by_part']['2016-2020'])} | "
                 f"{u(v['by_part']['2021-2024'])} | {v['years_up']} | {u(v['worst_drop'])} | {u(v['worst_day'])} | "
                 f"{v['days_over_1000_loss']} | {'-' if v['win_rate'] is None else format(v['win_rate'], '.0%')} | "
                 f"{u(v['long']['net'])} | {u(v['short']['net'])} | {'-' if rb is None else format(rb, '.0%')} | "
                 f"{v['dsr_fresh']:.2f} | {'yes' if v['passed'] else 'no'} |")
    o = r["option2_alone"]
    L += ["", f"Option 2 alone: {u(o['per_day'])} a day, worst drop {u(o['worst_drop'])}.", ""]
    for k, v in r["configs"].items():
        w = v["with_option2"]
        L.append(f"- {k} + option 2: {u(w['per_day'])} a day, worst drop {u(w['worst_drop'])}, worst day {u(w['worst_day'])}, "
                 f"days losing over $1,000: {w['days_over_1000_loss']}, {w['years_up']} years up.")
    L += ["", "Failed checks: " + "; ".join(f"{k}: " + (", ".join(c for c, ok in v["checks"].items() if not ok) or "none")
                                           for k, v in r["configs"].items()),
          "", "```", json.dumps({k: v for k, v in r.items() if k != "configs"}, indent=1, default=str)[:8000], "```"]
    return "\n".join(L) + "\n"
