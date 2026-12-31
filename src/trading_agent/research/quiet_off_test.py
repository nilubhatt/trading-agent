"""The quiet-market rule switched off (Nil, Dec 31 2026). Written down first:
knowledge-base/strategies/quiet_rule_off/README.md. Design years only. Run with ``research cand --rules quiet_off``.
"""

from __future__ import annotations

import copy
import json
from contextlib import contextmanager

from ..backtest.simulator import run_backtest
from ..clock import session_day
from . import crash_hold_test as ch
from . import fresh_list2_test as f2
from . import grow_test as gt
from . import overnight_sizing_test as ons
from . import sizes_stops_test as ss
from . import swing_trend_test as sw
from . import trend_test as tt
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "quiet-off"
TRIALS_FILE = tc.NEW_FILE
ALL = ("SPY", "QQQ", "IWM", "XLK", "XLF", "XLE", "GLD", "UNG")


def rule_off(base: dict, syms) -> dict:
    p = copy.deepcopy(base)
    for s in syms:
        p.setdefault("symbols", {}).setdefault(s, {}).setdefault("sit_out", {})["enabled"] = False
    return p


@contextmanager
def index_limit_as_live():
    from .. import engine as eng
    orig = eng.INDEX_CLUSTER
    eng.INDEX_CLUSTER = ()
    try:
        yield
    finally:
        eng.INDEX_CLUSTER = orig


def _summ(daily: list[float], days: list[str], equity: list[float] | None = None) -> dict:
    years = sorted({d[:4] for d in days})
    by_year = {y: round(sum(x for d, x in zip(days, daily) if d[:4] == y), 2) for y in years}
    out = {"usd_a_year": round(sum(daily) / max(1, len(years)), 2), "worst_drop_usd": sw.drop(daily),
           "years_up": sum(1 for v in by_year.values() if v > 0), "by_year": by_year}
    if equity:
        peak, worst = gt.START, 0.0
        for e in equity:
            peak = max(peak, e)
            worst = min(worst, e / peak - 1)
        out["end_balance"] = round(equity[-1], 2)
        out["worst_drop_pct"] = round(worst * 100, 2)
    return out


def qqq(bars, base: dict) -> dict:
    """Q: the pair with the rule on vs off for QQQ, with the hold, growing (G1) and fixed (F)."""
    ser = f2._ser(bars, ch.SYMS)
    days = sorted({r["day"] for rows in ser.values() for r in rows})
    on_unit = ons.on_trades(ser, gt.UNIT)
    qb = [b for b in bars if b.symbol == "QQQ"]
    out = {}
    for name, b in (("rule_on", base), ("rule_off", rule_off(base, ["QQQ"]))):
        ptr = ss.pair_trades(qb, f2.half_share(b))
        v = {}
        for ver in ("G1", "F"):
            sim = gt.simulate(days, on_unit, ptr, ver)
            v[ver] = {**_summ(sim["daily"], days, sim["equity"]), "day_stops": sim["day_stops"]}
        pair_daily = {}
        for t in ptr:
            pair_daily[t["day"]] = pair_daily.get(t["day"], 0.0) + t["net"] * 4   # $50 -> $200 trades
        v["pair_alone_200"] = {**_summ([pair_daily.get(d, 0.0) for d in days], days), "trades": len(ptr)}
        out[name] = v
    return out


def desk(bars, base: dict) -> dict:
    """A: the whole live desk at v16, fixed sizes, rule on everywhere / off everywhere / off for QQQ only."""
    days = sorted({session_day(b.ts) for b in bars})
    out = {}
    with index_limit_as_live():
        for name, p in (("rule_on", base), ("rule_off_all", rule_off(base, ALL)), ("rule_off_qqq", rule_off(base, ["QQQ"]))):
            per_sym: dict = {s: {} for s in ALL}
            n = 0
            for _, yb in sorted(tt._by_year(bars).items()):
                for t in run_backtest(yb, p, start_equity=gt.START, symbols=list(ALL)).trades:
                    d = session_day(tt._ts(t.entry_ts))
                    per_sym[t.symbol][d] = per_sym[t.symbol].get(d, 0.0) + float(t.net_pnl)
                    n += 1
            total = [sum(per_sym[s].get(d, 0.0) for s in ALL) for d in days]
            out[name] = {"total": {**_summ(total, days), "trades": n},
                         "by_fund": {s: _summ([per_sym[s].get(d, 0.0) for d in days], days)["usd_a_year"] for s in ALL}}
    return out


def run(bars, base: dict, files=None) -> dict:
    bars = [b for b in bars if b.symbol in ALL]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    q = qqq([b for b in bars if b.symbol in ch.SYMS], base)
    a = desk(bars, base)
    on, off = q["rule_on"]["G1"], q["rule_off"]["G1"]
    supports = (off["usd_a_year"] > on["usd_a_year"]
                and off["worst_drop_pct"] >= on["worst_drop_pct"] * 1.10
                and off["years_up"] >= on["years_up"])
    return {"n_new": tc.n_new(files) + 2, "n_old": tc.n_old(files), "qqq": q, "desk": a,
            "qqq_change_supported": supports}


def trial_lines(r: dict, stamp: str) -> str:
    q, a = r["qqq"], r["desk"]
    rows = [{"key": "QUIET|QQQ_OFF", "net_usd_a_year": q["rule_off"]["G1"]["usd_a_year"],
             "vs_on": q["rule_on"]["G1"]["usd_a_year"], "passed": bool(r["qqq_change_supported"])},
            {"key": "QUIET|ALL_OFF", "net_usd_a_year": a["rule_off_all"]["total"]["usd_a_year"],
             "vs_on": a["rule_on"]["total"]["usd_a_year"], "passed": False}]
    return "".join(json.dumps({**x, "run": stamp, "stage": "quiet-rule-off"}, sort_keys=True) + "\n" for x in rows)


def report(r: dict, stamp: str) -> str:
    u = sw._usd
    q, a = r["qqq"], r["desk"]
    L = [f"# The quiet-market rule switched off ({stamp})", "",
         f"Design years 2016-2024; 2025-2026 untouched. Fresh trial count now {r['n_new']} (old count {r['n_old']}).", "",
         "## Q: QQQ only, with the overnight hold", "",
         "| | end balance | a year | worst drop | years up | day stops |", "|---|---|---|---|---|---|"]
    for ver, label in (("G1", "growing (today)"), ("F", "fixed option 2")):
        for k in ("rule_on", "rule_off"):
            v = q[k][ver]
            L.append(f"| {label}, rule {k[5:]} | {u(v['end_balance'])} | {u(v['usd_a_year'])} | "
                     f"{u(v['worst_drop_usd'])} ({v['worst_drop_pct']}%) | {v['years_up']}/9 | {v['day_stops']} |")
    for k in ("rule_on", "rule_off"):
        v = q[k]["pair_alone_200"]
        L.append(f"\nPair alone at $200, rule {k[5:]}: {u(v['usd_a_year'])} a year, worst drop {u(v['worst_drop_usd'])}, "
                 f"{v['years_up']}/9 years up, {v['trades']} trades.")
    L += ["", f"Supports the change (written-down rule): {'yes' if r['qqq_change_supported'] else 'no'}.", "",
          "## A: every fund, fixed sizes (research only)", "",
          "| | a year | worst drop | years up | trades |", "|---|---|---|---|---|"]
    for k, label in (("rule_on", "rule on everywhere"), ("rule_off_qqq", "off for QQQ only"), ("rule_off_all", "off everywhere")):
        v = a[k]["total"]
        L.append(f"| {label} | {u(v['usd_a_year'])} | {u(v['worst_drop_usd'])} | {v['years_up']}/9 | {v['trades']} |")
    L += ["", "By fund, a year (rule on / off everywhere): " + ", ".join(
        f"{s} {u(a['rule_on']['by_fund'][s])} / {u(a['rule_off_all']['by_fund'][s])}" for s in ALL)]
    return "\n".join(L) + "\n"
