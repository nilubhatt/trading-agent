"""Bigger sizes and looser stops for the overnight hold and the QQQ pair (plan: knowledge-base/strategies/sizes_stops).

Sizes two pieces already tested; not a new strategy. Design years only. Run with ``research cand --rules sizes_stops``.
"""

from __future__ import annotations

import json
import statistics
from datetime import date, datetime, timezone

from ..clock import session_day
from . import crash_hold_test as ch
from . import fresh_list1_test as fl
from . import overnight_sizing_test as ons
from . import swing_trend_test as sw
from . import trend_hold_test as th
from . import trend_test as tt
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "sizes-stops"
TRIALS_FILE = tc.NEW_FILE
TITLE = "Bigger sizes and looser stops: overnight hold and QQQ pair"
EQUITY = 100_000.0
ON_SIZES = [5_000.0, 9_700.0, 15_000.0, 33_333.0]
PAIR_RISKS = [50.0, 100.0, 200.0, 400.0]
STOPS = {"T": (0.01, 0.10, True), "X": (0.01, 0.10, False), "L2": (0.02, 0.15, True), "L3": (0.03, 0.20, True),
         "N": (None, None, True)}
STOP_NAMES = {"T": "today: 1% day (night counts), 10% total", "X": "1% day (night doesn't count), 10% total",
              "L2": "2% day, 15% total", "L3": "3% day, 20% total", "N": "no stops"}
ROOM = 0.6
CRASH = 0.20
STRESS_BP = 0.0001
RULE_PAGE = "knowledge-base/strategies/sizes_stops/README.md"


def pair_trades(qbars, base) -> list[dict]:
    """The live pair at $50 risk, in time order, with each trade's notional."""
    from . import early_extreme_test as et
    acct = {**et.ACCOUNT, "risk_per_trade_usd": 100}   # $100 budget x risk_mult 0.5 = $50, as tested
    out = []
    for t in tt.run_version(qbars, base, "qqq_pair", et.EXITS, account=acct, symbols=["QQQ"]):
        out.append({"day": t["day"], "ts": str(t.get("entry_ts", "")), "net": float(t["net"]),
                    "notional": abs(float(t.get("qty", 0)) * float(t.get("entry_price", 0.0)))})
    return sorted(out, key=lambda t: (t["day"], t["ts"]))


def simulate(days, on_tr, pair_tr, size_mult: float, pair_mult: float, stop: str, bp: float = 0.0) -> dict:
    """Daily path with the day and total stops applied in time order (plan: 'How the stops are applied')."""
    dpct, tpct, night_counts = STOPS[stop]
    on_by_entry: dict = {}
    for t in on_tr:
        on_by_entry.setdefault(t["day"], []).append(t)
    pair_by_day: dict = {}
    for t in pair_tr:
        pair_by_day.setdefault(t["day"], []).append(t)
    eq = peak = EQUITY
    held: list[dict] = []
    daily, nights_l = [], []
    day_stops = 0
    halted_on = None
    for d in days:
        if halted_on:
            daily.append(0.0)
            continue
        n = sum(t["net"] * size_mult - 2 * bp * t["notional"] * size_mult for t in held if t["exit_day"] == d)
        held = [t for t in held if t["exit_day"] != d]
        if n:
            nights_l.append((d, n))
        lim = dpct * eq if dpct else None
        loss = n if night_counts else 0.0
        stopped = lim is not None and loss <= -lim
        p = 0.0
        for t in pair_by_day.get(d, []):
            if stopped:
                break
            v = t["net"] * pair_mult - 2 * bp * t["notional"] * pair_mult
            p += v
            loss += v
            if lim is not None and loss <= -lim:
                stopped = True
        if stopped:
            day_stops += 1
        eq += n + p
        peak = max(peak, eq)
        daily.append(n + p)
        if tpct and eq <= peak * (1 - tpct):
            halted_on = d
            continue
        if not stopped:
            held += [{**t, "notional": t.get("notional", 0.0)} for t in on_by_entry.get(d, [])]
    return {"daily": daily, "nights": nights_l, "day_stops": day_stops, "halted_on": halted_on}


def stats(sim: dict, days, years, free: list[float]) -> dict:
    dl = sim["daily"]
    net = sum(dl)
    by_year = {y: round(sum(v for k, v in zip(days, dl) if k[:4] == y), 2) for y in years}
    active = [v for v in dl if v]
    sd = statistics.pstdev(dl) if dl else 0.0
    h = sim["halted_on"]
    halt_cost = round(sum(v for k, v in zip(days, free) if h and k > h), 2) if h else 0.0
    return {"per_month": round(net / (len(years) * 12), 2), "net": round(net, 2), "by_year": by_year,
            "years_up": sum(1 for v in by_year.values() if v > 0), "green_days": round(sum(v > 0 for v in active) / len(active), 3) if active else 0.0,
            "worst_drop": sw.drop(dl), "worst_day": round(min(dl), 2), "worst_night": round(min((v for _, v in sim["nights"]), default=0.0), 2),
            "worst_night_day": min(sim["nights"], key=lambda x: x[1])[0] if sim["nights"] else None,
            "day_stops": sim["day_stops"], "halted_on": h, "halt_cost": halt_cost,
            "sharpe": round(statistics.mean(dl) / sd * 252 ** 0.5, 2) if sd else 0.0}


def inside_room(s: dict, stop: str, on_size: float) -> bool:
    tpct = STOPS[stop][1]
    if tpct is None:
        return False
    lim = ROOM * tpct * EQUITY
    return (s["halted_on"] is None and -s["worst_drop"] <= lim and CRASH * 3 * on_size <= lim)


def weekends(on_tr) -> dict:
    out = {"single": [], "weekend": [], "holiday": []}
    for t in on_tr:
        a, b = date.fromisoformat(t["day"]), date.fromisoformat(t["exit_day"])
        gap = (b - a).days
        kind = "single" if gap == 1 else ("weekend" if gap == 3 and a.weekday() == 4 else "holiday")
        out[kind].append(t["net"])
    return {k: {"n": len(v), "avg": round(statistics.mean(v), 2) if v else 0.0, "worst": round(min(v), 2) if v else 0.0,
                "total": round(sum(v), 2)} for k, v in out.items()}


# -- long history (fetched at run time, not stored) --------------------------------------------------------------

def _yahoo(sym: str, get=ch._get) -> list[tuple[str, float, float]]:
    try:
        j = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1=-1325635200&period2=1735689600"
                           "&interval=1d"))
        res = j["chart"]["result"][0]
        q = res["indicators"]["quote"][0]
        return [(datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d"), float(o), float(c))
                for ts, o, c in zip(res["timestamp"], q["open"], q["close"]) if o and c]
    except Exception:  # noqa: BLE001  (a source that fails is reported, not fatal)
        return []


def _uptrend(closes: list[float], k: int) -> bool:
    """The hold's trend check at the close of day k: above a rising 100-day average."""
    if k < 101:
        return False
    s, sp = sum(closes[k - 99:k + 1]) / 100, sum(closes[k - 100:k]) / 100
    return closes[k] > s and s > sp


def long_history(get=ch._get) -> dict:
    out: dict = {}
    idx = [r for r in _yahoo("^GSPC", get) if r[0] >= "1949-06-01"]
    if idx:
        closes = [r[2] for r in idx]
        falls = {}
        for th_ in (0.03, 0.05, 0.10):
            ev = [(idx[k][0], round(closes[k] / closes[k - 1] - 1, 4), _uptrend(closes, k - 1))
                  for k in range(1, len(idx)) if idx[k][0] >= "1950-01-01" and closes[k] / closes[k - 1] - 1 <= -th_]
            falls[f"{int(th_ * 100)}%"] = {"n": len(ev), "in_uptrend_before": sum(e[2] for e in ev),
                                           "worst": sorted(ev, key=lambda e: e[1])[:5]}
        yrs = (date.fromisoformat(idx[-1][0]) - date(1950, 1, 1)).days / 365.25
        out["sp500_one_day"] = {"from": "1950-01-01", "to": idx[-1][0], "years": round(yrs, 1), "falls": falls}
    else:
        out["sp500_one_day"] = {"available": False}
    for sym in ("SPY", "QQQ", "IWM"):
        rows = _yahoo(sym, get)
        if len(rows) < 300:
            out[sym] = {"available": False}
            continue
        closes = [r[2] for r in rows]
        res = {}
        for th_ in (0.03, 0.05, 0.10):
            ev = [(rows[k][0], round(rows[k][1] / closes[k - 1] - 1, 4), _uptrend(closes, k - 1))
                  for k in range(1, len(rows)) if rows[k][1] / closes[k - 1] - 1 <= -th_]
            res[f"{int(th_ * 100)}%"] = {"n": len(ev), "in_uptrend_before": sum(e[2] for e in ev),
                                         "worst": sorted(ev, key=lambda e: e[1])[:5]}
        yrs = (date.fromisoformat(rows[-1][0]) - date.fromisoformat(rows[0][0])).days / 365.25
        out[sym] = {"from": rows[0][0], "to": rows[-1][0], "years": round(yrs, 1), "overnight_falls": res}
    return out


def run(bars, base: dict, files=None, fetch: bool = True) -> dict:
    bars = [b for b in bars if b.symbol in ch.SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser = fl._ser(bars)
    days = sorted({r["day"] for rows in ser.values() for r in rows})
    years = sorted({d[:4] for d in days})
    on_unit = ons.on_trades(ser, 5_000.0)
    for t in on_unit:
        t["notional"] = 5_000.0
    ptr = pair_trades([b for b in bars if b.symbol == "QQQ"], base)
    gaps = ons.worst_gaps(ser)
    combos = [("ON", s, None) for s in ON_SIZES] + [("PAIR", None, r) for r in PAIR_RISKS] + \
             [("BOTH", s, r) for s in ON_SIZES for r in PAIR_RISKS]
    grid, stress = {}, {}
    for struct, s, r in combos:
        om = (s / 5_000.0) if s else 0.0
        pm = (r / 50.0) if r else 0.0
        free = simulate(days, on_unit if s else [], ptr if r else [], om, pm, "N")["daily"]
        for stop in STOPS:
            key = f"{struct}|{int(s) if s else 0}|{int(r) if r else 0}|{stop}"
            sim = simulate(days, on_unit if s else [], ptr if r else [], om, pm, stop)
            st = stats(sim, days, years, free)
            st["inside_room"] = inside_room(st, stop, s or 0.0)
            st["crash_1987"] = round(-CRASH * 3 * (s or 0.0), 2)
            st["mar16_2020_if_held"] = round(sum((gaps[x]["mar16_2020"] or 0.0) * (s or 0.0) for x in gaps), 2)
            grid[key] = st
            if stop == "T":
                st2 = stats(simulate(days, on_unit if s else [], ptr if r else [], om, pm, stop, bp=STRESS_BP), days, years, free)
                stress[key] = {"per_month": st2["per_month"], "worst_drop": st2["worst_drop"]}
    best = {}
    for stop in STOPS:
        ok = {k: v for k, v in grid.items() if k.endswith("|" + stop) and v["inside_room"]}
        best[stop] = max(ok, key=lambda k: ok[k]["per_month"]) if ok else None
    notional = {}
    for r in PAIR_RISKS:
        ns = [t["notional"] * r / 50.0 for t in ptr]
        notional[int(r)] = {"median": round(statistics.median(ns), 0) if ns else 0, "max": round(max(ns), 0) if ns else 0,
                            "over_100k": round(sum(x > 100_000 for x in ns) / len(ns), 3) if ns else 0.0,
                            "over_400k": round(sum(x > 400_000 for x in ns) / len(ns), 3) if ns else 0.0}
    spy = ons.series_stats(th.spy_bh(ser, days), days, years)
    spy["per_month"] = round(spy["net"] / (len(years) * 12), 2)
    fl1 = {"held_45k_per_year": 3923.99, "worst_drop": -4331.57}
    check = {"per_month_100k": round(fl1["held_45k_per_year"] * 100 / 45 / 12, 2),
             "drop_100k": round(fl1["worst_drop"] * 100 / 45, 2),
             "tested_33k_a_fund": {k: grid[f"ON|33333|0|N"][k] for k in ("per_month", "worst_drop")}}
    return {"years": years, "grid": grid, "stress_T": stress, "best": best, "pair_notional": notional,
            "pair_trades": len(ptr), "weekends_2016_24": weekends(on_unit), "spy_bh": spy, "gaps": gaps,
            "scaling_check": check, "long_history": long_history() if fetch else {},
            "n_new": tc.n_new(files) + 15, "n_old": tc.n_old(files) + 15}


def trial_lines(r: dict, stamp: str) -> str:
    out = []
    for struct in ("ON", "PAIR", "BOTH"):
        for stop in STOPS:
            ks = [k for k in r["grid"] if k.startswith(struct + "|") and k.endswith("|" + stop)]
            bestk = max(ks, key=lambda k: r["grid"][k]["per_month"])
            out.append(json.dumps({"key": f"SZ|{struct}|{stop}", "run": stamp, "stage": "sizes-stops",
                                   "net_usd": r["grid"][bestk]["net"], "passed": False}, sort_keys=True) + "\n")
    return "".join(out)


def records(r: dict) -> dict:
    return {"rule_page": RULE_PAGE, "versions": [
        {"key": f"SZ|{k}", "stage": FILE_PREFIX, "count": "fresh", "passed": False,
         "summary": {x: v[x] for x in ("per_month", "worst_drop", "years_up", "halted_on", "day_stops", "inside_room")}}
        for k, v in r["grid"].items()]}


def _label(k: str) -> str:
    struct, s, rk, _ = k.split("|")
    parts = []
    if struct in ("ON", "BOTH"):
        parts.append(f"hold ${int(s):,} a fund")
    if struct in ("PAIR", "BOTH"):
        parts.append(f"pair ${int(rk)} risk")
    return " + ".join(parts)


def report(r: dict, stamp: str) -> str:
    u = sw._usd
    g = r["grid"]
    L = [f"# {TITLE} ({stamp})", "",
         f"Plan written first: {RULE_PAGE}. Design years 2016-2024, $100,000 account, sized on the same years (so it "
         "flatters). Nothing live changes.", "",
         f"Fresh count after this run: {r['n_new']} (old count on record: {r['n_old']}).", "",
         "## Best inside the room rule, by stop set", "",
         "| Stops | Best set | $ a month | Worst drop | Worst night | Years up | Green days | Day stops hit |",
         "|---|---|---|---|---|---|---|---|"]
    for stop, k in r["best"].items():
        if k:
            v = g[k]
            L.append(f"| {STOP_NAMES[stop]} | {_label(k)} | {u(v['per_month'])} | {u(v['worst_drop'])} | "
                     f"{u(v['worst_night'])} | {v['years_up']}/9 | {v['green_days']:.0%} | {v['day_stops']} |")
        else:
            L.append(f"| {STOP_NAMES[stop]} | none inside the rule | | | | | | |")
    L += ["", f"SPY bought and held with $100,000: {u(r['spy_bh']['per_month'])} a month, worst drop "
          f"{u(r['spy_bh']['worst_drop'])}.", "", "## Every set", "",
          "| Set | Stops | $ a month | Worst drop | Worst night | Worst day | Years up | Day stops | Total stop hit | Halt cost | 1987 night | Inside |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in g.items():
        L.append(f"| {_label(k)} | {k.split('|')[3]} | {u(v['per_month'])} | {u(v['worst_drop'])} | {u(v['worst_night'])} | "
                 f"{u(v['worst_day'])} | {v['years_up']}/9 | {v['day_stops']} | {v['halted_on'] or 'no'} | "
                 f"{u(v['halt_cost'])} | {u(v['crash_1987'])} | {'yes' if v['inside_room'] else 'no'} |")
    L += ["", "## Stress: 1 basis point a side extra (today's stops)", "", "| Set | $ a month | Worst drop |", "|---|---|---|"]
    for k, v in r["stress_T"].items():
        L.append(f"| {_label(k)} | {u(v['per_month'])} | {u(v['worst_drop'])} |")
    L += ["", "## Pair notional per trade", "", "| Risk | Median | Largest | Above $100,000 | Above $400,000 |", "|---|---|---|---|---|"]
    for rk, v in r["pair_notional"].items():
        L.append(f"| ${rk} | {u(v['median'])} | {u(v['max'])} | {v['over_100k']:.1%} | {v['over_400k']:.1%} |")
    L += ["", "## Weekend and holiday holds, $5,000 a fund, 2016-2024", "", "| Kind | Holds | Average | Worst | Total |", "|---|---|---|---|---|"]
    for kind, v in r["weekends_2016_24"].items():
        L.append(f"| {kind} | {v['n']} | {u(v['avg'])} | {u(v['worst'])} | {u(v['total'])} |")
    L += ["", "## Scaling check", "", "```", json.dumps(r["scaling_check"], indent=1), "```", "",
          "## Long history", "", "```", json.dumps(r["long_history"], indent=1, default=str)[:6000], "```"]
    return "\n".join(L) + "\n"
