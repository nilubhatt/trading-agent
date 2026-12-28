"""Before-the-open trend-day selector, then trend-from-the-open on flagged days (Nil, Dec 28 2026: "Yes, test trend days").

Written down before this test: knowledge-base/strategies/trend_day_selector/README.md. Nothing here changes it.
Counted under the fresh test count. Run with ``research cand --rules trend_selector``.
"""

from __future__ import annotations

import json
import random
import statistics

from ..clock import session_day
from ..review.ladder import DSR_MIN, PBO_MAX, RANDOM_MIN_BEAT, deflated_sharpe, pbo
from ..universe import costs_for, sell_fees
from . import fresh_list2_test as f2
from . import swing_trend_test as sw
from . import trend_test as tt
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "trend-selector"
TRIALS_FILE = tc.NEW_FILE
SYMS = ["SPY", "QQQ", "IWM"]
PICK_YEARS = ("2016", "2017", "2018", "2019", "2020")
JUDGE_YEARS = ("2021", "2022", "2023", "2024")
RULES = ("S1", "S2", "S3", "S4")
MIN_FLAGGED = 60
LIFT_MIN = 1.2
BET_RISK = 250.0
MAX_PER_FUND = 33_333.0
EQUITY = 100_000.0
WARM = 15


def strong(r) -> int:
    """+1 strong up trend day, -1 strong down, 0 neither."""
    o, c, h, l = r["o"], r["c"], r["h"], r["l"]
    if not o or c is None or h <= l:
        return 0
    loc = (c - l) / (h - l)
    if c / o - 1 >= 0.01 and loc >= 0.8:
        return 1
    if 1 - c / o >= 0.01 and loc <= 0.2:
        return -1
    return 0


def atr14(rows, i) -> float:
    trs = []
    for k in range(i - 14, i):
        pc = rows[k - 1]["c"]
        trs.append(max(rows[k]["h"], pc) - min(rows[k]["l"], pc))
    return sum(trs) / 14


def flags(rows, i) -> dict:
    r, p, p2 = rows[i], rows[i - 1], rows[i - 2]
    D = atr14(rows, i)
    s1 = abs(r["o"] - p["c"]) >= 0.5 * D
    ranges = [x["h"] - x["l"] for x in rows[i - 7:i]]
    nr7 = (p["h"] - p["l"]) <= min(ranges)
    inside = p["h"] <= p2["h"] and p["l"] >= p2["l"]
    s2 = nr7 or inside
    pr = p["h"] - p["l"]
    loc = (p["c"] - p["l"]) / pr if pr > 0 else 0.5
    s3 = pr >= 1.5 * D and (loc >= 0.9 or loc <= 0.1)
    return {"S1": s1, "S2": s2, "S3": s3, "S4": s1 or s2}


def table(ser) -> list[dict]:
    out = []
    for sym in SYMS:
        rows = ser.get(sym, [])
        for i in range(WARM + 1, len(rows)):
            out.append({"sym": sym, "i": i, "day": rows[i]["day"], "year": rows[i]["day"][:4],
                        "strong": strong(rows[i]) != 0, **flags(rows, i)})
    return out


def rate(xs) -> float:
    return sum(1 for x in xs if x["strong"]) / len(xs) if xs else 0.0


def selector(tab, runs: int = 1000, seed: int = 81) -> dict:
    pick = [x for x in tab if x["year"] in PICK_YEARS]
    judge = [x for x in tab if x["year"] in JUDGE_YEARS]
    out = {"base_pick": round(rate(pick), 4), "base_judge": round(rate(judge), 4), "rules": {}}
    for k in RULES:
        fp = [x for x in pick if x[k]]
        fj = [x for x in judge if x[k]]
        out["rules"][k] = {"flagged_pick": len(fp), "rate_pick": round(rate(fp), 4),
                           "lift_pick": round(rate(fp) / out["base_pick"], 3) if out["base_pick"] else 0.0,
                           "flagged_judge": len(fj), "rate_judge": round(rate(fj), 4),
                           "lift_judge": round(rate(fj) / out["base_judge"], 3) if out["base_judge"] else 0.0}
    ok = [k for k in RULES if out["rules"][k]["flagged_pick"] >= MIN_FLAGGED]
    chosen = max(ok, key=lambda k: out["rules"][k]["lift_pick"]) if ok else None
    out["chosen"] = chosen
    if chosen:
        fj = [x for x in judge if x[chosen]]
        cand = sum(1 for x in fj if x["strong"])
        pools: dict = {}
        for x in judge:
            pools.setdefault((x["sym"], x["year"]), []).append(x)
        need: dict = {}
        for x in fj:
            need[(x["sym"], x["year"])] = need.get((x["sym"], x["year"]), 0) + 1
        rng = random.Random(seed)
        beats = 0
        for _ in range(runs):
            n = sum(sum(1 for y in rng.sample(pools[key], m) if y["strong"]) for key, m in need.items())
            beats += n < cand
        lj = out["rules"][chosen]["lift_judge"]
        out["judge"] = {"strong_flagged": cand, "flagged": len(fj), "beat_random": round(beats / runs, 3),
                        "passed": lj >= LIFT_MIN and beats / runs >= RANDOM_MIN_BEAT}
    else:
        out["judge"] = {"passed": False}
    return out


def raw_trade(sym, rows, i) -> dict | None:
    """The B20 entry on day i, unsized: per-share result and risk."""
    d, pd = rows[i]["d"], rows[i - 1]["d"]
    rr = [pd.h[s] - pd.l[s] for s in range(58, 78) if pd.h[s] is not None and pd.l[s] is not None]
    if not rr or d.o[0] is None or d.c[0] is None or d.c[0] == d.o[0]:
        return None
    r20 = sum(rr) / len(rr)
    side = 1 if d.c[0] > d.o[0] else -1
    sig = None
    for s in range(3):
        if None in (d.o[s], d.h[s], d.l[s], d.c[s]):
            continue
        rg = d.h[s] - d.l[s]
        if rg < 1.5 * r20 or rg <= 0 or (d.c[s] - d.o[s]) * side <= 0:
            continue
        loc = (d.c[s] - d.l[s]) / rg
        if (side > 0 and loc >= 2 / 3) or (side < 0 and loc <= 1 / 3):
            sig = s
            break
    if sig is None:
        return None
    c = costs_for(sym)
    trig = d.h[sig] + 0.01 if side > 0 else d.l[sig] - 0.01
    k = None
    for m in range(sig + 1, 12):
        if d.h[m] is None:
            continue
        if (side > 0 and d.h[m] >= trig) or (side < 0 and d.l[m] <= trig):
            k = m
            break
    if k is None:
        return None
    op = d.o[k]
    fill = (max(trig, op) if side > 0 else min(trig, op)) + side * c.half_spread
    lows = [x for x in d.l[:k] if x is not None]
    highs = [x for x in d.h[:k] if x is not None]
    stop = (min(lows) - 0.01) if side > 0 else (max(highs) + 0.01)
    rps = (fill - stop) * side
    if rps <= 0:
        return None
    slip = c.stop_slippage_bps / 1e4
    exit_ = None
    for m in range(k, 77):
        if d.l[m] is None:
            continue
        hit = d.l[m] <= stop if side > 0 else d.h[m] >= stop
        if hit:
            px = stop if m == k else (min(stop, d.o[m]) if side > 0 else max(stop, d.o[m]))
            exit_ = px * (1 - slip * side) - side * c.half_spread
            break
        j = m - 2
        if j >= k and j >= 2 and all(d.l[x] is not None for x in range(j - 2, j + 3)):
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


def size(raw: list[dict]) -> list[dict]:
    groups: dict = {}
    for t in raw:
        groups.setdefault((t["day"], t["side"]), []).append(t)
    out = []
    for g in groups.values():
        alloc = BET_RISK / len(g)
        for t in g:
            qty = int(min(alloc / t["rps"], MAX_PER_FUND / t["entry"]))
            if qty <= 0:
                continue
            sell_px = t["exit"] if t["side"] > 0 else t["entry"]
            net = (t["exit"] - t["entry"]) * t["side"] * qty - sell_fees(sell_px, qty)
            out.append({**t, "qty": qty, "net": round(net, 2)})
    return out


def trades_on(ser, picks) -> list[dict]:
    raw = [x for x in (raw_trade(s, ser[s], i) for s, i in picks) if x]
    return size(raw)


def random_draws(cand_net, picks, ser, runs: int = tt.RANDOM_RUNS, seed: int = 91) -> dict:
    pools: dict = {}
    for sym in SYMS:
        rows = ser.get(sym, [])
        for i in range(WARM + 1, len(rows)):
            pools.setdefault((sym, rows[i]["day"][:4]), []).append(i)
    need: dict = {}
    for s, i in picks:
        key = (s, ser[s][i]["day"][:4])
        need[key] = need.get(key, 0) + 1
    rng = random.Random(seed)
    nets = []
    for _ in range(runs):
        pk = [(key[0], i) for key, m in need.items() for i in rng.sample(pools[key], min(m, len(pools[key])))]
        nets.append(sum(t["net"] for t in trades_on(ser, pk)))
    return {"runs": runs, "beat": round(sum(1 for n in nets if n < cand_net) / runs, 3),
            "candidate_net": round(cand_net, 2), "random_median": round(statistics.median(nets), 2)}


def run(bars, base: dict, files=None, runs: int = tt.RANDOM_RUNS) -> dict:
    bars = [b for b in bars if b.symbol in SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser = f2._ser(bars, SYMS)
    days = sorted({r["day"] for s in SYMS for r in ser.get(s, [])})
    years = sorted({d[:4] for d in days})
    tab = table(ser)
    sel = selector(tab)
    chosen = sel["chosen"]
    picks_sel = [(x["sym"], x["i"]) for x in tab if chosen and x[chosen]]
    picks_all = [(x["sym"], x["i"]) for x in tab]
    res = {"TRADE": trades_on(ser, picks_sel), "CONTROL": trades_on(ser, picks_all)}
    n_new = tc.n_new(files) + len(RULES) + len(res)
    n_old = tc.n_old(files) + len(RULES) + len(res)
    daily = {k: f2.daily_list(v, days) for k, v in res.items()}
    p_val = pbo(list(daily.values()))
    o2, _ = f2.option2_daily(bars, base, days)
    out = {"years": years, "n_new": n_new, "n_old": n_old, "pbo": round(p_val, 3), "selector": sel,
           "option2_alone": f2.stats(o2, days, years), "configs": {}}
    for k, trades in res.items():
        s = f2.stats(daily[k], days, years, trades)
        sides = {nm: {"trades": sum(1 for t in trades if t["side"] == sd),
                      "net": round(sum(t["net"] for t in trades if t["side"] == sd), 2)}
                 for sd, nm in ((1, "long"), (-1, "short"))}
        rnd = random_draws(s["net"], picks_sel if k == "TRADE" else picks_all, ser, runs) if k == "TRADE" else None
        r = [x / EQUITY for x in daily[k]]
        dsr = deflated_sharpe(r, n_new) if trades else 0.0
        checks = {"selector": sel["judge"]["passed"], "net": s["net"] > 0, "years": s["up"] >= 7,
                  "beat_random": bool(rnd and rnd["beat"] >= RANDOM_MIN_BEAT), "deflated_sharpe": dsr >= DSR_MIN,
                  "pbo": p_val < PBO_MAX}
        if k == "CONTROL":
            checks = {"control (not a pick)": False}
        out["configs"][k] = {**s, **sides, "random": rnd, "dsr_fresh": round(dsr, 3),
                             "dsr_old_count": round(deflated_sharpe(r, n_old), 3) if trades else 0.0,
                             "with_option2": f2.stats([a + b for a, b in zip(daily[k], o2)], days, years),
                             "checks": checks, "passed": all(checks.values())}
    out["passed_any"] = [k for k, v in out["configs"].items() if v["passed"]]
    return out


def trial_lines(r: dict, stamp: str) -> str:
    L = []
    for k in RULES:
        v = r["selector"]["rules"][k]
        L.append({"key": f"TDS|{k}", "run": stamp, "stage": "trend-selector", "n": v["flagged_pick"] + v["flagged_judge"],
                  "lift_pick": v["lift_pick"], "lift_judge": v["lift_judge"],
                  "passed": bool(k == r["selector"]["chosen"] and r["selector"]["judge"]["passed"])})
    for k, v in r["configs"].items():
        L.append({"key": f"TDS|{k}", "run": stamp, "stage": "trend-selector", "n": v["trades"], "net_usd": v["net"],
                  "passed": v["passed"]})
    return "".join(json.dumps(x, sort_keys=True) + "\n" for x in L)


def report(r: dict, stamp: str) -> str:
    u = sw._usd
    sel = r["selector"]
    L = [f"# Before-the-open trend-day selector, then trend-from-the-open ({stamp})", "",
         "Design years 2016-2024 only (2025-2026 locked). Rules written first: knowledge-base/strategies/"
         "trend_day_selector/README.md. SPY, QQQ, IWM; $250 risk a bet; spread, fees and stop slippage. History only.", "",
         "## Verdict", "", ("PASSED: " + ", ".join(r["passed_any"])) if r["passed_any"] else "Nothing passed.", "",
         f"Fresh count: {r['n_new']} trials (old count on record: {r['n_old']}). PBO {r['pbo']:.2f}.", "",
         "## Step 1: the prediction", "",
         f"Strong trend days (1%+ open to close, close in the outer fifth): {sel['base_pick']:.1%} of fund-days in "
         f"2016-2020, {sel['base_judge']:.1%} in 2021-2024.", "",
         "| Rule | Flagged 2016-20 | Strong rate | Lift | Flagged 2021-24 | Strong rate | Lift |", "|---|---|---|---|---|---|---|"]
    for k, v in sel["rules"].items():
        L.append(f"| {k}{' (chosen)' if k == sel['chosen'] else ''} | {v['flagged_pick']} | {v['rate_pick']:.1%} | "
                 f"{v['lift_pick']:.2f} | {v['flagged_judge']} | {v['rate_judge']:.1%} | {v['lift_judge']:.2f} |")
    j = sel["judge"]
    L += ["", f"Judged on 2021-2024: beat random days {j.get('beat_random', 0):.0%}; "
              f"{'passed' if j['passed'] else 'failed'} (needs lift 1.2 and 95%).", "",
          "## Step 2: the trade", "",
          "| | $ a day | $ a month | Trades | Years up | Green days | Worst drop | Worst day | Days losing over $1,000 | Win rate | Long | Short | Beat random | Deflated Sharpe | Passed |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in r["configs"].items():
        rb = v["random"]["beat"] if v["random"] else None
        L.append(f"| {k} | {u(v['per_day'])} | {u(v['per_month'])} | {v['trades']} | {v['years_up']} | {v['green_days']:.0%} | "
                 f"{u(v['worst_drop'])} | {u(v['worst_day'])} | {v['days_over_1000_loss']} | "
                 f"{'-' if v['win_rate'] is None else format(v['win_rate'], '.0%')} | {u(v['long']['net'])} ({v['long']['trades']}) | "
                 f"{u(v['short']['net'])} ({v['short']['trades']}) | {'-' if rb is None else format(rb, '.0%')} | "
                 f"{v['dsr_fresh']:.2f} | {'yes' if v['passed'] else 'no'} |")
    o = r["option2_alone"]
    L += ["", f"Option 2 alone: {u(o['per_day'])} a day, worst drop {u(o['worst_drop'])}.", ""]
    for k, v in r["configs"].items():
        w = v["with_option2"]
        L.append(f"- {k} + option 2: {u(w['per_day'])} a day, {u(w['per_month'])} a month, worst drop {u(w['worst_drop'])}, "
                 f"worst day {u(w['worst_day'])}, days losing over $1,000: {w['days_over_1000_loss']}, {w['years_up']} years up.")
    L += ["", "Failed checks: " + "; ".join(f"{k}: " + (", ".join(c for c, ok in v["checks"].items() if not ok) or "none")
                                           for k, v in r["configs"].items()),
          "", "```", json.dumps({k: v for k, v in r.items() if k != "configs"}, indent=1, default=str)[:12000], "```"]
    return "\n".join(L) + "\n"
