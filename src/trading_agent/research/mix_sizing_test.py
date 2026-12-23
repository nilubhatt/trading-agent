"""The most a mix of tested pieces could make inside the 10% stop (plan: knowledge-base/strategies/mix_sizing).

Sizes pieces already tested (the live QQQ pair, the overnight hold, SPY in up-trends, SPY held); not a new strategy.
Design years only. Run with ``research cand --rules mix_sizing``.
"""

from __future__ import annotations

import json
import statistics

from ..clock import session_day
from . import crash_hold_test as ch
from . import fresh_list1_test as fl
from . import overnight_sizing_test as ons
from . import swing_trend_test as sw
from . import trend_hold_test as th
from . import trend_test as tt  # noqa: F401  (the cand handler reads tt.TRIALS_FILE as a fallback)
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "mix-sizing"
TRIALS_FILE = tc.NEW_FILE
TITLE = "The most a mix of tested pieces could make inside the 10% stop"
EQUITY = 100_000.0
MAX_DROP = 6_000.0
MAX_DAY_LOSS = 1_000.0
MAX_OVERNIGHT = 100_000.0
MAX_PAIR_MULT = 3.0
BASE_SIZE = {"PAIR": 1.0, "ON": 5_000.0, "SUP": 10_000.0, "SPY": 10_000.0}   # PAIR: times today's $50 risk
MIXES = {"M1": ["PAIR", "ON"], "M2": ["PAIR", "ON", "SUP"], "M3": ["PAIR", "SPY"], "M4": ["PAIR", "ON", "SPY"]}
NAMES = {"PAIR": "QQQ pair", "ON": "overnight hold", "SUP": "SPY in up-trends", "SPY": "SPY held"}


def pieces(bars, base) -> tuple[dict, list[str]]:
    ser = fl._ser([b for b in bars if b.symbol in ch.SYMS])
    days = sorted({r["day"] for rows in ser.values() for r in rows})
    pdd = ons.pair_daily([b for b in bars if b.symbol == "QQQ"], base, days)
    on = fl.daily_list(ch.trades(ser, "base"), days)
    _, sup = th.config(ser, ["SPY"], BASE_SIZE["SUP"])
    spy = [v * BASE_SIZE["SPY"] / th.EQUITY for v in th.spy_bh(ser, days)]
    return {"PAIR": [pdd[k] for k in days], "ON": on, "SUP": [sup.get(k, 0.0) for k in days], "SPY": spy}, days


def _overnight_per_unit(piece: str, w: float) -> float:
    """Dollars held overnight at most, per unit of mix scale."""
    if piece == "ON":
        return 3 * BASE_SIZE["ON"] * w
    if piece in ("SUP", "SPY"):
        return BASE_SIZE[piece] * w
    return 0.0


def size_mix(parts: list[str], series: dict, days: list[str], years: list[str], use_day_rule: bool = True) -> dict:
    w = {p: 1_000.0 / abs(sw.drop(series[p]) or 1.0) for p in parts}           # equal worst drops of $1,000
    unit = [sum(series[p][i] * w[p] for p in parts) for i in range(len(days))]
    limits = {"worst drop $6,000": MAX_DROP / abs(sw.drop(unit) or 1e-9),
              "overnight $100,000": MAX_OVERNIGHT / (sum(_overnight_per_unit(p, w[p]) for p in parts) or 1e-9),
              "pair at 3x": MAX_PAIR_MULT / w["PAIR"]}
    if use_day_rule:
        limits["1% day stop"] = MAX_DAY_LOSS / abs(min(unit) or -1e-9)
    bind = min(limits, key=limits.get)
    k = limits[bind]
    dl = [x * k for x in unit]
    by_year = {y: round(sum(v for d, v in zip(days, dl) if d[:4] == y), 2) for y in years}
    net = sum(dl)
    sd = statistics.pstdev(dl)
    sizes = {p: round(w[p] * k * BASE_SIZE[p], 2) for p in parts}
    return {"sizes": sizes, "binding": bind, "scale": round(k, 4), "net": round(net, 2),
            "per_month": round(net / (len(years) * 12), 2), "worst_drop": sw.drop(dl), "worst_day": round(min(dl), 2),
            "by_year": by_year, "worst_year": min(by_year.items(), key=lambda kv: kv[1]),
            "years_up": f"{sum(1 for v in by_year.values() if v > 0)}/{len(years)}",
            "sharpe": round(statistics.mean(dl) / sd * 252 ** 0.5, 2) if sd else 0.0}


def run(bars, base: dict, files=None) -> dict:
    assert_design(sorted({session_day(b.ts) for b in bars}))
    series, days = pieces(bars, base)
    years = sorted({d[:4] for d in days})
    alone = {p: {"net": round(sum(s), 2), "per_month": round(sum(s) / (len(years) * 12), 2), "worst_drop": sw.drop(s),
                 "worst_day": round(min(s), 2)} for p, s in series.items()}
    mixes = {m: size_mix(parts, series, days, years) for m, parts in MIXES.items()}
    info = {m: size_mix(parts, series, days, years, use_day_rule=False) for m, parts in MIXES.items()}
    best = max(mixes, key=lambda m: mixes[m]["per_month"])
    return {"years": years, "n_new": tc.n_new(files) + len(MIXES), "n_old": tc.n_old(files) + len(MIXES),
            "pieces": alone, "mixes": mixes, "without_day_rule": info, "best": best}


def trial_lines(r: dict, stamp: str) -> str:
    return "".join(json.dumps({"key": f"MIX|{m}", "run": stamp, "stage": "mix-sizing", "net_usd": v["net"],
                               "passed": False}, sort_keys=True) + "\n" for m, v in r["mixes"].items())


def report(r: dict, stamp: str) -> str:
    u = sw._usd
    label = {m: " + ".join(NAMES[p] for p in parts) for m, parts in MIXES.items()}
    b = r["mixes"][r["best"]]
    L = [f"# {TITLE} ({stamp})", "",
         "Plan written first: knowledge-base/strategies/mix_sizing/README.md. Design years 2016-2024 (sized on the same "
         "years, so it will look better than it would later). $100,000 account. Nothing live changes.", "",
         f"Fresh count after this run: {r['n_new']} (old count on record: {r['n_old']}).", "",
         f"**Best: {r['best']} ({label[r['best']]}): {u(b['per_month'])} a month**, worst drop {u(b['worst_drop'])}, "
         f"worst year {b['worst_year'][0]} {u(b['worst_year'][1])}, {b['years_up']} years up. Limit that binds: "
         f"{b['binding']}. Distance from $1,100 a month: {u(1100 - b['per_month'])}.", "",
         "## Pieces at their base sizes", "", "| Piece | Base size | $ a month | Worst drop | Worst day |", "|---|---|---|---|---|"]
    for p, v in r["pieces"].items():
        size = "today's $50 risk" if p == "PAIR" else u(BASE_SIZE[p]) + (" a fund" if p == "ON" else "")
        L.append(f"| {NAMES[p]} | {size} | {u(v['per_month'])} | {u(v['worst_drop'])} | {u(v['worst_day'])} |")
    L += ["", "## Mixes at the largest size the room rule allows", "",
          "| Mix | Sizes | $ a month | Worst drop | Worst day | Worst year | Years up | Sharpe | Binding limit |",
          "|---|---|---|---|---|---|---|---|---|"]
    for m, v in r["mixes"].items():
        sizes = ", ".join(f"{NAMES[p]} {('x' + format(s, '.2f')) if p == 'PAIR' else u(s) + (' a fund' if p == 'ON' else '')}"
                          for p, s in v["sizes"].items())
        L.append(f"| {m} {label[m]} | {sizes} | {u(v['per_month'])} | {u(v['worst_drop'])} | {u(v['worst_day'])} | "
                 f"{v['worst_year'][0]} {u(v['worst_year'][1])} | {v['years_up']} | {v['sharpe']:.2f} | {v['binding']} |")
    L += ["", "## Information only: the same mixes without the 1% day stop", "",
          "| Mix | $ a month | Worst drop | Worst day | Binding limit |", "|---|---|---|---|---|"]
    for m, v in r["without_day_rule"].items():
        L.append(f"| {m} {label[m]} | {u(v['per_month'])} | {u(v['worst_drop'])} | {u(v['worst_day'])} | {v['binding']} |")
    L += ["", "| Year | " + " | ".join(r["mixes"]) + " |", "|---|" + "---|" * len(r["mixes"])]
    for y in r["years"]:
        L.append(f"| {y} | " + " | ".join(u(v["by_year"][y]) for v in r["mixes"].values()) + " |")
    return "\n".join(L) + "\n"
