"""When to keep holding after a bad overnight fall (plan: knowledge-base/strategies/crash_hold, written first).

Base: the overnight hold at $5,000 a fund. CR1 holds to the 15:55 open after a bad night; CR2 waits for half the fall
back with a stop. Design years only; a separate daily long-history check before 2016 is fetched at run time and not
stored. Run with ``research cand --rules crash_hold``.
"""

from __future__ import annotations

import csv
import io
import json
import statistics
import urllib.request
from datetime import datetime, timezone

from ..clock import session_day
from ..universe import costs_for, sell_fees
from . import fresh_list1_test as fl
from . import overnight_sizing_test as ons
from . import swing_trend_test as sw
from . import trend_test as tt  # noqa: F401  (the cand handler reads tt.TRIALS_FILE as a fallback)
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "crash-hold"
TRIALS_FILE = tc.NEW_FILE
TITLE = "When to keep holding after a bad overnight fall"
SYMS = ons.SYMS
SIZE = 5_000.0
EQUITY = 100_000.0
S1000, S1030, S1555 = 6, 12, 77
MIN_CASES = 30
LONG_END = "2016-01-01"


def is_bad(rows, j) -> bool:
    r = rows[j]
    return bool(r.get("gap95")) and r["o"] / rows[j - 1]["c"] - 1 <= -r["gap95"]


def exit_price(rows, j, version: str, bad: bool) -> tuple[float, str]:
    """(price, how) for leaving on session j."""
    d, o = rows[j]["d"], rows[j]["o"]
    if version == "NOSELL":   # never sell at the open (vault plan for the overnight hold): out at the 15:55 open
        return (d.o[S1555] if d.o[S1555] is not None else d.close_upto(S1555)), "15:55"
    if version == "base" or not bad:
        return o, "open"
    p1555 = d.o[S1555] if d.o[S1555] is not None else d.close_upto(S1555)
    if version == "CR1":
        return p1555, "15:55"
    gap95 = rows[j]["gap95"]
    target = o + 0.5 * (rows[j - 1]["c"] - o)
    stop = o * (1 - gap95)
    for k in range(S1555):
        lo, hi, op = d.l[k], d.h[k], d.o[k]
        if lo is None:
            continue
        if lo <= stop:
            return (min(op, stop) if op is not None else stop), "stop"
        if hi >= target:
            return target, "half back"
    return p1555, "15:55"


def trades(ser, version: str) -> list[dict]:
    out = []
    for sym in SYMS:
        rows, c = ser.get(sym, []), costs_for(sym)
        for i in range(1, len(rows) - 2):
            r = rows[i]
            if not r.get("ok") or sw.trend(r) != 1:
                continue
            j = i + 1
            bad = is_bad(rows, j)
            px, how = exit_price(rows, j, version, bad)
            pin, pout = r["p"] + c.half_spread, px - c.half_spread
            qty = int(SIZE // pin)
            if qty <= 0:
                continue
            fees = sell_fees(pout, qty)
            net = (pout - pin) * qty - fees
            out.append({"sym": sym, "day": r["day"], "exit_day": rows[j]["day"], "bad": bad, "how": how,
                        "net": round(net, 2), "extra": round((px - rows[j]["o"]) / rows[j]["o"], 5),
                        "daily": {r["day"]: (r["c"] - pin) * qty, rows[j]["day"]: (pout - r["c"]) * qty - fees}})
    return out


def _mean(xs):
    return round(statistics.mean(xs), 5) if xs else None


def _share(xs):
    return round(sum(1 for x in xs if x) / len(xs), 3) if xs else None


def mornings(ser) -> dict:
    """Every morning of each fund: bad vs ordinary, and the splits known at the time."""
    out = {}
    for sym in SYMS:
        rows = ser.get(sym, [])
        groups = {"bad": [], "ordinary": []}
        for k in range(2, len(rows) - 1):
            r, prev = rows[k], rows[k - 1]
            if not r.get("gap95"):
                continue
            g = r["o"] / prev["c"] - 1
            kind = "bad" if g <= -r["gap95"] else ("ordinary" if abs(g) < r["gap95"] else None)
            d = r["d"]
            if kind is None or d.o[S1555] is None or d.o[S1030] is None or d.o[S1000] is None:
                continue
            target = r["o"] + 0.5 * (prev["c"] - r["o"])
            half_slot = next((s for s in range(S1555) if d.h[s] is not None and d.h[s] >= target), None)
            hi = max((x for x in d.h[:S1555] if x is not None), default=r["o"])
            groups[kind].append({
                "day": r["day"], "gap": g, "r1030": d.o[S1030] / r["o"] - 1, "r1555": d.o[S1555] / r["o"] - 1,
                "half": half_slot is not None, "half_min": None if half_slot is None else half_slot * 5,
                "full": hi >= prev["c"], "kept_falling": d.o[S1555] < r["o"], "next_below": rows[k + 1]["c"] < r["o"],
                "uptrend": prev.get("ok", False) and sw.trend(prev) == 1, "big": g <= -2 * r["gap95"],
                "up_at_10": d.o[S1000] >= r["o"]})
        res = {}
        for kind, xs in groups.items():
            hm = [x["half_min"] for x in xs if x["half_min"] is not None]
            res[kind] = {"n": len(xs), "r1030": _mean([x["r1030"] for x in xs]), "r1555": _mean([x["r1555"] for x in xs]),
                         "half": _share([x["half"] for x in xs]), "full": _share([x["full"] for x in xs]),
                         "half_median_min": statistics.median(hm) if hm else None,
                         "kept_falling": _share([x["kept_falling"] for x in xs]),
                         "next_below": _share([x["next_below"] for x in xs])}
        bad = groups["bad"]
        splits = {}
        for name, key in (("still in an up-trend", "uptrend"), ("fall over 2x gap95", "big"), ("up at 10:00", "up_at_10")):
            for val in (True, False):
                xs = [x for x in bad if x[key] == val]
                splits[f"{name}: {'yes' if val else 'no'}"] = {"n": len(xs), "r1555": _mean([x["r1555"] for x in xs]),
                                                              "kept_falling": _share([x["kept_falling"] for x in xs])}
        res["splits"] = splits
        res["worst"] = sorted(({"day": x["day"], "gap": round(x["gap"], 4), "r1555": round(x["r1555"], 4)} for x in bad),
                              key=lambda x: x["gap"])[:5]
        out[sym] = res
    return out


# -- long-history check (daily, before 2016; fetched at run time, not stored) ------------------------------------

def _get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def fetch_daily(sym: str, get=_get) -> list[tuple[str, float, float]]:
    """(day, open, close) before 2016 from Stooq, else Yahoo's chart API; [] if neither answers."""
    try:
        txt = get(f"https://stooq.com/q/d/l/?s={'^spx' if sym == '^GSPC' else sym.lower() + '.us'}&i=d")
        rows = [(r["Date"], float(r["Open"]), float(r["Close"])) for r in csv.DictReader(io.StringIO(txt))
                if r.get("Date") and r.get("Open") not in (None, "", "0")]
        if len(rows) > 500:
            return [x for x in rows if x[0] < LONG_END]
    except Exception:  # noqa: BLE001  (a source that fails is reported, not fatal)
        pass
    try:
        j = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1=0&period2=1451606400"
                           "&interval=1d"))
        res = j["chart"]["result"][0]
        q = res["indicators"]["quote"][0]
        out = []
        for ts, o, c in zip(res["timestamp"], q["open"], q["close"]):
            if o and c:
                out.append((datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d"), float(o), float(c)))
        return [x for x in out if x[0] < LONG_END]
    except Exception:  # noqa: BLE001
        return []


def long_check(get=_get) -> dict:
    periods = {"2000-02": ("2000-03-01", "2002-10-31"), "2008": ("2007-10-01", "2009-03-31"),
               "other years": None}
    out = {}
    for sym in ("SPY", "QQQ", "IWM"):
        rows = fetch_daily(sym, get)
        if len(rows) < 300:
            out[sym] = {"available": False}
            continue
        gaps: list[float] = []
        cases = {k: {"bad": [], "ordinary": []} for k in periods}
        for k in range(1, len(rows)):
            day, o, c = rows[k]
            g = o / rows[k - 1][2] - 1
            if len(gaps) >= 250 and o > 0:
                g95 = sorted(gaps[-250:])[int(0.95 * 249)]
                kind = "bad" if g <= -g95 else ("ordinary" if abs(g) < g95 else None)
                if kind and g95 > 0:
                    per = next((p for p, rng in periods.items() if rng and rng[0] <= day <= rng[1]), "other years")
                    cases[per][kind].append(c / o - 1)
            gaps.append(abs(g))
        out[sym] = {"available": True, "first": rows[0][0], "periods": {
            p: {"bad_n": len(v["bad"]), "bad_open_to_close": _mean(v["bad"]), "bad_kept_falling": _share([x < 0 for x in v["bad"]]),
                "ordinary_open_to_close": _mean(v["ordinary"])} for p, v in cases.items()}}
    idx = fetch_daily("^GSPC", get)
    big = []
    for k in range(1, len(idx) - 5):
        ch = idx[k][2] / idx[k - 1][2] - 1
        if ch <= -0.05:
            big.append({"day": idx[k][0], "fall": round(ch, 4), "next_day": round(idx[k + 1][2] / idx[k][2] - 1, 4),
                        "next_5": round(idx[k + 5][2] / idx[k][2] - 1, 4)})
    out["sp500_big_falls"] = {"available": bool(idx), "first": idx[0][0] if idx else None, "cases": big}
    return out


def run(bars, base: dict, files=None, fetch: bool = True) -> dict:
    bars = [b for b in bars if b.symbol in SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser = fl._ser(bars)
    days = sorted({r["day"] for rows in ser.values() for r in rows})
    years = sorted({d[:4] for d in days})
    pdd = ons.pair_daily([b for b in bars if b.symbol == "QQQ"], base, days)
    pair = [pdd[k] for k in days]
    out = {"years": years, "n_new": tc.n_new(files) + 4, "n_old": tc.n_old(files) + 4, "versions": {},
           "mornings": mornings(ser), "pair": ons.series_stats(pair, days, years)}
    base_tr = trades(ser, "base")
    for v in ("base", "CR1", "CR2"):
        tr = base_tr if v == "base" else trades(ser, v)
        dl = fl.daily_list(tr, days)
        mix = [a + b for a, b in zip(dl, pair)]
        bad = [t for t in tr if t["bad"]]
        ordinary = [t for t in tr if not t["bad"]]
        out["versions"][v] = {
            "alone": ons.series_stats(dl, days, years), "mix": ons.series_stats(mix, days, years),
            "bad_n": len(bad), "bad_net": round(sum(t["net"] for t in bad), 2),
            "bad_extra_mean": _mean([t["extra"] for t in bad]),
            "worst_cases": sorted(({"day": t["exit_day"], "sym": t["sym"], "net": t["net"], "how": t["how"]} for t in bad),
                                  key=lambda x: x["net"])[:10],
            "exits": {h: sum(1 for t in bad if t["how"] == h) for h in ("open", "15:55", "stop", "half back")}}
        if v != "base":
            # the same exit applied to ordinary held mornings, for check 3
            ord_extra = []
            for t in ordinary:
                rows = ser[t["sym"]]
                j = next(k for k, r in enumerate(rows) if r["day"] == t["exit_day"])
                if rows[j].get("gap95"):
                    px, _ = exit_price(rows, j, v, True) if v == "CR1" else _ordinary_cr2(rows, j)
                    ord_extra.append((px - rows[j]["o"]) / rows[j]["o"])
            out["versions"][v]["ordinary_extra_mean"] = _mean(ord_extra)
    b = out["versions"]["base"]
    for v in ("CR1", "CR2"):
        x = out["versions"][v]
        checks = {"loses_less_on_bad_nights": x["bad_net"] > b["bad_net"],
                  "worst_drop_no_worse": x["mix"]["worst_drop"] >= b["mix"]["worst_drop"],
                  "days_over_1pct_no_more": x["mix"]["days_over_1pct"] <= b["mix"]["days_over_1pct"],
                  "never_10pct": x["mix"]["hit_10pct"] is None,
                  "beats_ordinary_mornings": (x["bad_extra_mean"] or 0) > (x["ordinary_extra_mean"] or 0)}
        x["checks"] = checks
        x["enough_cases"] = x["bad_n"] >= MIN_CASES
        x["helps"] = all(checks.values()) and x["enough_cases"]
    out["long"] = long_check() if fetch else {"skipped": True}
    return out


def _ordinary_cr2(rows, j):
    """CR2's exits on an ordinary morning: half a gap95 up as the target, a gap95 down as the stop."""
    d, o, g = rows[j]["d"], rows[j]["o"], rows[j]["gap95"]
    target, stop = o * (1 + 0.5 * g), o * (1 - g)
    for k in range(S1555):
        if d.l[k] is None:
            continue
        if d.l[k] <= stop:
            return (min(d.o[k], stop) if d.o[k] is not None else stop), "stop"
        if d.h[k] >= target:
            return target, "half back"
    return (d.o[S1555] if d.o[S1555] is not None else d.close_upto(S1555)), "15:55"


def trial_lines(r: dict, stamp: str) -> str:
    lines = []
    for v in ("CR1", "CR2"):
        x = r["versions"][v]
        lines.append({"key": f"CH|{v}", "run": stamp, "stage": "crash-hold", "net_usd": x["alone"]["net"], "passed": x["helps"]})
        lines.append({"key": f"CH|PAIR+{v}", "run": stamp, "stage": "crash-hold", "net_usd": x["mix"]["net"], "passed": x["helps"]})
    return "".join(json.dumps(x, sort_keys=True) + "\n" for x in lines)


def _pct(x) -> str:
    return "-" if x is None else f"{x:+.2%}"


def _sh(x) -> str:
    return "-" if x is None else f"{x:.0%}"


def report(r: dict, stamp: str) -> str:
    u = sw._usd
    names = {"base": "Sell at the open (as now)", "CR1": "CR1 hold to 15:55 after a bad night",
             "CR2": "CR2 wait for half the fall back, with a stop"}
    L = [f"# {TITLE} ({stamp})", "",
         "Plan written first: knowledge-base/strategies/crash_hold/README.md. Overnight hold at $5,000 a fund (SPY, QQQ, "
         "IWM), design years 2016-2024; 2025-2026 locked. A bad night: the fund opens below its prior close by at least "
         "its gap95 (95th percentile of its opening gaps over the previous 250 sessions).", "",
         f"Fresh count after this run: {r['n_new']} (old count on record: {r['n_old']}).", "",
         "## The exits on the nights the hold was in", "",
         "| | Bad-night cases | Net on bad nights | Extra hold, bad mornings | Same exit, ordinary mornings | Alone: $ a year | Worst drop | With the pair: $ a year | Worst drop | Days over 1% | 10% stop | Helps |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for v, x in r["versions"].items():
        helps = "-" if v == "base" else ("yes" if x["helps"] else ("too few cases" if not x["enough_cases"] else "no"))
        L.append(f"| {names[v]} | {x['bad_n']} | {u(x['bad_net'])} | {_pct(x['bad_extra_mean'])} | "
                 f"{_pct(x.get('ordinary_extra_mean'))} | {u(x['alone']['per_year'])} | {u(x['alone']['worst_drop'])} | "
                 f"{u(x['mix']['per_year'])} | {u(x['mix']['worst_drop'])} | {x['mix']['days_over_1pct']} | "
                 f"{x['mix']['hit_10pct'] or 'never'} | {helps} |")
    for v in ("CR1", "CR2"):
        x = r["versions"][v]
        L += ["", f"{names[v]}: failed checks: " + (", ".join(k for k, ok in x["checks"].items() if not ok) or "none")
              + f". Exits on bad nights: {x['exits']}.", "", f"Ten worst bad-night cases, {names[v]}:"]
        for c in x["worst_cases"]:
            L.append(f"- {c['day']} {c['sym']}: {u(c['net'])} ({c['how']})")
    L += ["", "Ten worst bad-night cases selling at the open:"]
    for c in r["versions"]["base"]["worst_cases"]:
        L.append(f"- {c['day']} {c['sym']}: {u(c['net'])}")
    L += ["", "## Every morning, held or not (2016-2024)", "",
          "| Fund | Kind | Mornings | Open to 10:30 | Open to 15:55 | Half the fall back by 15:55 | All of it back | Median minutes to half | Kept falling to 15:55 | Next close below the open |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for sym, m in r["mornings"].items():
        for kind in ("bad", "ordinary"):
            x = m[kind]
            L.append(f"| {sym} | {kind} | {x['n']} | {_pct(x['r1030'])} | {_pct(x['r1555'])} | {_sh(x['half'])} | "
                     f"{_sh(x['full'])} | {x['half_median_min'] if x['half_median_min'] is not None else '-'} | "
                     f"{_sh(x['kept_falling'])} | {_sh(x['next_below'])} |")
    L += ["", "Splits on bad mornings (known at the time; information only):", ""]
    for sym, m in r["mornings"].items():
        L.append(f"- {sym}: " + "; ".join(f"{k} (n={v['n']}): open to 15:55 {_pct(v['r1555'])}, kept falling "
                                         f"{_sh(v['kept_falling'])}" for k, v in m["splits"].items()))
        L.append(f"  - Worst bad mornings: " + ", ".join(f"{w['day']} gap {w['gap']:.1%} then {w['r1555']:+.1%} to 15:55"
                                                      for w in m["worst"]))
    lg = r["long"]
    L += ["", "## Long-history check (daily, before 2016; fetched at run time, not stored)", ""]
    if lg.get("skipped"):
        L.append("Skipped.")
    else:
        for sym in ("SPY", "QQQ", "IWM"):
            x = lg.get(sym, {})
            if not x.get("available"):
                L.append(f"- {sym}: could not be fetched.")
                continue
            L.append(f"- {sym} (from {x['first']}): " + "; ".join(
                f"{p}: {v['bad_n']} bad mornings, open to close {_pct(v['bad_open_to_close'])}, kept falling "
                f"{_sh(v['bad_kept_falling'])} (ordinary {_pct(v['ordinary_open_to_close'])})" for p, v in x["periods"].items()))
        sp = lg.get("sp500_big_falls", {})
        if sp.get("available"):
            L += ["", f"S&P 500 days that fell 5% or more (close to close, from {sp['first']}): {len(sp['cases'])}", ""]
            for c in sp["cases"]:
                L.append(f"- {c['day']}: {c['fall']:.1%}, next day {c['next_day']:+.1%}, next 5 days {c['next_5']:+.1%}")
        else:
            L.append("- S&P 500 index: could not be fetched.")
    return "\n".join(L) + "\n"
