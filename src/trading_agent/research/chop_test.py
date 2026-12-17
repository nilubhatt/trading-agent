"""History test of the choppy-day sit-out filter (chop.py), on the design years only.

Nil, Dec 17 2026: "it is important to sit out on a very volatile day unless we know it is not
volatile. It is just going one way." The plan below was written before any result
(knowledge-base/research/patterns/chop-filter-plan.md) and is not changed after a failure.

Part A, the day types themselves (no strategy): at 10:30 ET each ETF-day is ordinary, wild one-way
or wild choppy (chop.py's labels with the settings as written). For the rest of the day (10:30 to
15:55) we measure how efficient the move is, how often price crosses the middle of the day's range,
whether the day ends as a Brooks trend day (close in the outer 20% of the range), and whether the
morning's direction carried on. The same is measured on a random walk whose daily volatility jumps
around (so it has wild days, but nothing to tell them apart). The label means something only if the
real gap between one-way and choppy afternoons is clearly bigger than the random walk's.

Part B, the live setup (the signed settings, all eight ETFs, one $100,000 account per year with the
real engine, risk gate, sit-out rule, the five Dec 16 lessons, spread, fees and stop slippage), with
the filter off and in three versions:

- ``main``: wild = 1.5x the usual range by that time of day; choppy -> no entries;
- ``with_move``: as main, and on a wild one-way day only entries with the move;
- ``wider``: as main with wild at 1.25x.

Pass rules, per group and for the whole account (all four):

1. the version's net beats filter-off over the design years;
2. it is better (or the same) in at least 70% of the years in which it changed anything;
3. beat random: the trades it removed lost more than the same number of trades removed at random
   (from the filter-off run, same group) in at least 95% of 200 draws;
4. the probability of backtest overfitting across off + the three versions (daily P&L) is under 0.2.

Random-walk gate: on the random walk, the main version must NOT beat random (rule 3); if it does,
the test engine is fooling us. A pass earns paper trading only on Nil's signature (sign-params), and
the locked 2025-2026 years stay unread here.
"""

from __future__ import annotations

import copy
import random
import statistics
from datetime import date, datetime, timedelta, timezone

from .. import chop
from .. import params as params_mod
from ..backtest.simulator import run_backtest
from ..clock import ET, et_time, session_day
from ..models import Bar
from ..review.ladder import PBO_MAX, RANDOM_MIN_BEAT, WF_MIN_WIN, pbo
from ..universe import GROUPS, UNIVERSE
from .vault import assert_design

RANDOM_RUNS = 200
CHECK_BAR = 11  # the 10:25-10:30 bar: the day is labelled at 10:30
LAST_BAR = 77
VERSIONS: dict[str, dict] = {
    "off": {"chop_filter": False},
    "main": {"chop_filter": True},
    "with_move": {"chop_filter": True, "wild_trend_with_only": True},
    "wider": {"chop_filter": True, "wild_pace": 1.25},
}


# -- data helpers ------------------------------------------------------------------------------
def _sessions(bars) -> dict[str, dict[str, list]]:
    """symbol -> day -> 78 slots of bars (None where missing), regular hours only."""
    out: dict[str, dict[str, list]] = {}
    for b in bars:
        t = et_time(b.ts)
        k = chop.slot_of(t)
        if not 0 <= k <= LAST_BAR:
            continue
        out.setdefault(b.symbol, {}).setdefault(session_day(b.ts), [None] * (LAST_BAR + 1))[k] = b
    return out


def _cfg() -> dict:
    return {**{k: s.default for k, s in params_mod.SIT_OUT_PARAM_SPACE.items()}, "chop_filter": True}


def vol_shock_walk(symbols, start: date, n_days: int, seed: int = 17) -> list[Bar]:
    """A random walk whose daily volatility jumps (lognormal, about a third of days 1.5x+ wild).
    Directionless inside every day: wild days happen, but nothing separates trend from chop."""
    from ..backtest.synthetic import DAILY_VOL, START_PRICES, trading_days
    rng = random.Random(seed)
    px = {s: START_PRICES.get(s, 100.0) for s in symbols}
    out: list[Bar] = []
    for d in trading_days(start, n_days):
        for s in symbols:
            mult = min(4.0, rng.lognormvariate(0, 0.45))
            step = DAILY_VOL.get(s, 0.015) * mult / (78 * 20) ** 0.5
            p = px[s] * (1 + rng.gauss(0, DAILY_VOL.get(s, 0.015) * 0.3))
            for k in range(78):
                ts = (datetime(d.year, d.month, d.day, 9, 30, tzinfo=ET) + timedelta(minutes=5 * k)).astimezone(timezone.utc)
                path = [p]
                for _ in range(20):
                    p *= 1 + rng.gauss(0, step)
                    path.append(p)
                out.append(Bar(ts, s, round(path[0], 2), round(max(path), 2), round(min(path), 2), round(path[-1], 2), 1000))
            px[s] = p
    out.sort(key=lambda b: (b.ts, b.symbol))
    return out


# -- part A: what the morning label says about the afternoon -------------------------------------
def day_facts(bars, cfg: dict | None = None) -> dict:
    cfg = cfg or _cfg()
    rows = []
    for sym, days in _sessions(bars).items():
        prof = chop.RangeProfile()
        for day in sorted(days):
            slots = days[day]
            prof.start_day()
            for k, b in enumerate(slots):
                if b is not None:
                    prof.update(k, b.high, b.low)
            morning = [b for b in slots[:CHECK_BAR + 1] if b is not None]
            rest = [b for b in slots[CHECK_BAR + 1:] if b is not None]
            if len(morning) < CHECK_BAR + 1 or len(rest) < 50:
                continue
            ratio = prof.ratio(CHECK_BAR, int(cfg["lookback_days"]), int(cfg["min_history_days"]))
            if ratio is None:
                continue
            label, m = chop.classify(cfg, ratio, morning)
            hi, lo = max(b.high for b in morning + rest), min(b.low for b in morning + rest)
            rng = hi - lo
            closes = [morning[-1].close] + [b.close for b in rest]
            path = sum(abs(closes[i] - closes[i - 1]) for i in range(1, len(closes)))
            net = closes[-1] - closes[0]
            mhi, mlo = max(b.high for b in morning), min(b.low for b in morning)
            mid = (mhi + mlo) / 2
            crosses, side = 0, 0
            for c in closes:
                s = 1 if c > mid else (-1 if c < mid else 0)
                if s and side and s != side:
                    crosses += 1
                side = s or side
            way = 1 if morning[-1].close > morning[0].open else -1
            pos = (closes[-1] - lo) / rng if rng > 0 else 0.5
            rows.append({"sym": sym, "day": day, "label": label,
                         "rest_eff": abs(net) / path if path > 0 else 0.0, "rest_mid_crosses": crosses,
                         "trend_day": pos >= 0.8 or pos <= 0.2,
                         "carried_on": (net * way) > 0,
                         "rest_move_bps": net * way / closes[0] * 10_000})
    out = {}
    for lab in (chop.ORDINARY, chop.ONE_WAY, chop.CHOPPY):
        r = [x for x in rows if x["label"] == lab]
        if not r:
            out[lab] = {"days": 0}
            continue
        out[lab] = {"days": len(r), "rest_efficiency": round(statistics.fmean(x["rest_eff"] for x in r), 3),
                    "rest_mid_crosses": round(statistics.fmean(x["rest_mid_crosses"] for x in r), 2),
                    "ends_as_trend_day": round(sum(x["trend_day"] for x in r) / len(r), 3),
                    "carried_on": round(sum(x["carried_on"] for x in r) / len(r), 3),
                    "rest_move_bps": round(statistics.fmean(x["rest_move_bps"] for x in r), 1)}
    out["_rows"] = len(rows)
    return out


# -- part B: the live setup with and without the filter -------------------------------------------
def version_params(base: dict, over: dict) -> dict:
    p = copy.deepcopy(base)
    for g in p["groups"].values():
        g.setdefault("sit_out", {}).update(over)
    for s in (p.get("symbols") or {}).values():
        if "sit_out" in s:
            s["sit_out"].update(over)
    return p


def _by_year(bars) -> dict[str, list]:
    out: dict[str, list] = {}
    for b in bars:
        out.setdefault(session_day(b.ts)[:4], []).append(b)
    return out


def run_versions(bars, base: dict, versions: dict[str, dict] | None = None) -> dict:
    """Each year a fresh $100k account. Returns version -> {"trades": [...], "rejections": count}."""
    versions = versions or VERSIONS
    years = _by_year(bars)
    out = {}
    for name, over in versions.items():
        p = params_mod.merged(version_params(base, over))
        trades, rej = [], 0
        for y in sorted(years):
            res = run_backtest(years[y], p)
            trades += [{"sym": t.symbol, "entry": t.entry_ts, "exit": t.exit_ts, "net": t.net_pnl,
                        "side": t.side, "strategy": t.strategy} for t in res.trades]
            rej += sum(1 for r in res.rejections if "wild" in str(r.get("why", "")))
        out[name] = {"trades": trades, "wild_rejections": rej}
    return out


def _group_of(sym: str) -> str:
    for g, syms in GROUPS.items():
        if sym in syms:
            return g
    return "?"


def _net(trades, group=None, year=None) -> float:
    return round(sum(t["net"] for t in trades if (group is None or _group_of(t["sym"]) == group)
                     and (year is None or t["entry"][:4] == year)), 2)


def _daily(trades, days, group=None) -> list[float]:
    d = dict.fromkeys(days, 0.0)
    for t in trades:
        if group is None or _group_of(t["sym"]) == group:
            k = t["exit"][:10]
            if k in d:
                d[k] += t["net"]
    return [d[k] for k in days]


def beat_random(off_trades, on_trades, group=None, runs: int = RANDOM_RUNS, seed: int = 5) -> dict:
    """The trades the filter removed vs the same number removed at random from the off run."""
    pool = [t for t in off_trades if group is None or _group_of(t["sym"]) == group]
    kept = {(t["sym"], t["entry"]) for t in on_trades}
    removed = [t for t in pool if (t["sym"], t["entry"]) not in kept]
    n = len(removed)
    if n == 0 or n >= len(pool):
        return {"removed": n, "removed_net": 0.0, "beat": None}
    rm = sum(t["net"] for t in removed)
    rng = random.Random(seed)
    draws = [sum(t["net"] for t in rng.sample(pool, n)) for _ in range(runs)]
    beat = sum(1 for d in draws if rm < d) / runs  # removing worse trades than chance
    return {"removed": n, "removed_net": round(rm, 2), "random_median": round(statistics.median(draws), 2),
            "beat": round(beat, 3)}


def judge(res: dict, days: list[str], group: str | None) -> dict:
    off = res["off"]["trades"]
    years = sorted({t["entry"][:4] for t in off})
    out = {"off_net": _net(off, group), "off_trades": sum(1 for t in off if group is None or _group_of(t["sym"]) == group)}
    series = [_daily(res[v]["trades"], days, group) for v in res]
    p = pbo(series)
    out["pbo"] = round(p, 3)
    for v in res:
        if v == "off":
            continue
        on = res[v]["trades"]
        by_year = {y: round(_net(on, group, y) - _net(off, group, y), 2) for y in years}
        changed = {y: d for y, d in by_year.items() if abs(d) > 0.005}
        good = sum(1 for d in changed.values() if d >= 0)
        br = beat_random(off, on, group)
        checks = {
            "beats_off": _net(on, group) > out["off_net"],
            "years": (good / len(changed) >= WF_MIN_WIN) if changed else False,
            "beat_random": br["beat"] is not None and br["beat"] >= RANDOM_MIN_BEAT,
            "pbo": p < PBO_MAX,
        }
        out[v] = {"net": _net(on, group), "delta": round(_net(on, group) - out["off_net"], 2),
                  "trades": sum(1 for t in on if group is None or _group_of(t["sym"]) == group),
                  "years_better": f"{good}/{len(changed)}", "by_year": by_year, "random": br,
                  "checks": checks, "passed": all(checks.values())}
    return out


def run(bars, base: dict, rw_days: int = 750) -> dict:
    assert_design(sorted({session_day(b.ts) for b in bars}))
    res = run_versions(bars, base)
    days = sorted({session_day(b.ts) for b in bars})
    verdict = {"all": judge(res, days, None)}
    for g in GROUPS:
        verdict[g] = judge(res, days, g)
    rw_bars = vol_shock_walk(list(UNIVERSE), date(2001, 1, 2), rw_days)
    rw = run_versions(rw_bars, base, {"off": VERSIONS["off"], "main": VERSIONS["main"]})
    rw_br = beat_random(rw["off"]["trades"], rw["main"]["trades"])
    return {"facts": day_facts(bars), "facts_random_walk": day_facts(rw_bars), "verdict": verdict,
            "wild_rejections": {v: res[v]["wild_rejections"] for v in res},
            "random_walk": {"off_net": _net(rw["off"]["trades"]), "main_net": _net(rw["main"]["trades"]),
                            "random": rw_br,
                            "gate_ok": not (rw_br["beat"] is not None and rw_br["beat"] >= RANDOM_MIN_BEAT)},
            "years": sorted({d[:4] for d in days})}


# -- report ---------------------------------------------------------------------------------------
def _usd(x) -> str:
    return f"-${abs(x):,.0f}" if x < 0 else f"${x:,.0f}"


def report(r: dict, stamp: str) -> str:
    v = r["verdict"]
    L = [f"# Choppy-day sit-out filter: history test ({stamp})", "",
         f"Design years {r['years'][0]}-{r['years'][-1]} (the locked 2025-2026 years were not read). "
         "Live setup as signed (settings v5), one fresh $100,000 account a year, spread, fees and stop "
         "slippage counted. Plan and pass rules: knowledge-base/research/patterns/chop-filter-plan.md.", ""]
    passed = [ver for ver in ("main", "with_move", "wider") if v["all"][ver]["passed"]]
    rwok = r["random_walk"]["gate_ok"]
    L += ["## Verdict", "",
          (f"PASSED: {', '.join(passed)} (whole account, every check)." if passed and rwok else
           "No version passed every check for the whole account." if rwok else
           "Random-walk gate FAILED: the filter 'helps' on a random walk too, so the result can't be trusted."), ""]
    L += ["## Whole account and per group", "",
          "| Group | Off net | Version | Net | Change | Years better | Removed trades | Beat random | PBO | Pass |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for g in ["all", *GROUPS]:
        j = v[g]
        for ver in ("main", "with_move", "wider"):
            x = j[ver]
            br = x["random"]
            L.append(f"| {g} | {_usd(j['off_net'])} ({j['off_trades']} tr) | {ver} | {_usd(x['net'])} | {_usd(x['delta'])} | "
                     f"{x['years_better']} | {br['removed']} ({_usd(br['removed_net'])}) | "
                     f"{'-' if br['beat'] is None else f'{br['beat']:.0%}'} | {j['pbo']:.2f} | {'yes' if x['passed'] else 'no'} |")
    L += ["", "## Change by year (whole account, main version)", "", "| Year | Change |", "|---|---|"]
    for y, d in v["all"]["main"]["by_year"].items():
        L.append(f"| {y} | {_usd(d)} |")
    L += ["", "## What the 10:30 label says about the rest of the day", "",
          "| Data | Day type | Days | Rest-of-day efficiency | Middle crossings | Ends as trend day | Morning direction carried on | Move with morning (bps) |",
          "|---|---|---|---|---|---|---|---|"]
    for name, f in (("real", r["facts"]), ("random walk", r["facts_random_walk"])):
        for lab in (chop.ORDINARY, chop.ONE_WAY, chop.CHOPPY):
            x = f.get(lab, {})
            if not x.get("days"):
                L.append(f"| {name} | {lab} | 0 | | | | | |")
                continue
            L.append(f"| {name} | {lab} | {x['days']} | {x['rest_efficiency']:.2f} | {x['rest_mid_crosses']:.1f} | "
                     f"{x['ends_as_trend_day']:.0%} | {x['carried_on']:.0%} | {x['rest_move_bps']:.1f} |")
    rw = r["random_walk"]
    L += ["", "## Random-walk gate", "",
          f"On a random walk with jumping daily volatility ({_usd(rw['off_net'])} filter off, {_usd(rw['main_net'])} main), "
          f"the main version removed {rw['random']['removed']} trades and beat random removals "
          f"{'-' if rw['random']['beat'] is None else f'{rw['random']['beat']:.0%}'} of the time: "
          f"{'no false edge (good)' if rw['gate_ok'] else 'a false edge, so the engine is fooling us'}.", "",
          f"Entries the filter turned away (whole run): {r['wild_rejections']}.", ""]
    return "\n".join(L) + "\n"
