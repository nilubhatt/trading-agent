"""Combined desk: several strategies at once on one account, a kind-of-day selector picking which may
trade each ETF each day, judged as ONE portfolio (design years only).

Nil, Dec 16: "it will always be a mix of strategy that work on different instruments at different times";
Dec 18: "Then build it". The mix, selector and pass rules were written and committed first:
knowledge-base/strategies/combined_desk/README.md (desk v1) with its file config/desk/desk-v1.json.
Nothing here changes them after a result. A new mix is a new desk file and page, and runs with no code
change (``--config``).

Every run uses the live engine and its risk rules (risk gate, 1% day stop, 10% halt, sit-out rule, the
Dec 16 lessons, fill buffer, spread, fees, stop slippage), releases fed in history (scheduled FOMC days at
14:00 ET plus the weekly releases the engine knows), one fresh account a year. The selector is the
engine's own rule table (rulebook.py) on the feature "regime", set each morning to the kind of day
(day_kind.py), so the same table could later be signed for live use without new code.

Runs: the desk under each exit set; the same mix with no selector; each part alone; the desk minus one
part (what each part adds); the desk on a $10,000 account; the desk on the random walk. Never trades,
never writes settings or the signed rule table, never reads the locked 2025-2026 years.
"""

from __future__ import annotations

import copy
import json
import multiprocessing as mp
import os
import statistics
from datetime import date, datetime, timezone

from .. import perf
from ..backtest.simulator import run_backtest
from ..clock import session_day
from ..day_kind import KINDS, kinds_by_day, sessions_from_bars
from ..history_run import invariants
from ..lab import lab_params
from ..premarket import events_for
from ..review.ladder import DSR_MIN, PBO_MAX, RANDOM_MIN_BEAT, WF_MIN_WIN, pbo, sharpe
from ..strategies import registry
from ..universe import GROUPS, costs_for
from . import trend_test as tt
from .calendar import FOMC_SCHEDULED
from .chop_test import vol_shock_walk
from .vault import assert_design

CONFIG = "config/desk/desk-v1.json"
RW_DAYS = 750
_G: dict = {}   # shared with forked workers: bars by year, kinds, base params, config


# -- set-up ---------------------------------------------------------------------------------------
def load_config(text: str) -> dict:
    cfg = json.loads(text)
    for part in cfg["parts"]:
        if not registry.exists(part["strategy"]):
            raise ValueError(f"desk part {part['label']}: unknown strategy {part['strategy']!r}")
        if set(part["symbols"]) - set(cfg["symbols"]):
            raise ValueError(f"desk part {part['label']}: ETFs outside the desk")
    names = {p["strategy"] for p in cfg["parts"]}
    for row in cfg["selector"]:
        if row["kind"] not in KINDS:
            raise ValueError(f"selector: unknown kind {row['kind']!r}")
        if set(row["allow"]) - names:
            raise ValueError(f"selector row {row['kind']}: allows a strategy that is not in the mix")
    if set(cfg["symbols"]) - set(GROUPS[cfg["group"]]):
        raise ValueError("desk ETFs must all be in the desk's group")
    return cfg


def account_for(cfg: dict, equity: float) -> dict:
    a = {"risk_per_trade_usd": round(cfg["risk_pct"] * equity, 2), "max_trades_per_day": cfg["max_trades_per_day"]}
    if equity < 50_000:
        a["max_notional_per_trade"] = equity   # no borrowing on a small account
    return a


def desk_params(base: dict, cfg: dict, strategies: list[str], exits: dict, equity: float) -> dict:
    """``base`` with only ``strategies`` on (in memory, approval "human:lab"), each limited to its ETFs."""
    group = cfg["group"]
    p = lab_params(base, group, strategies[0], exits=exits)
    body = p["groups"][group]
    approval = body["strategies"][strategies[0]]["approval"]
    for name in strategies[1:]:
        cls = registry.get(name)
        sc = body["strategies"].setdefault(name, {"params": {}})
        sc["params"] = {**{k: s.default for k, s in cls.param_space.items()}, **sc.get("params", {})}
        sc["enabled"], sc["approval"] = True, dict(approval)
    for part in cfg["parts"]:
        if part["strategy"] not in strategies:
            continue
        for sym in cfg["symbols"]:
            if sym not in part["symbols"]:
                over = p.setdefault("symbols", {}).setdefault(sym, {})
                over.setdefault("strategies", {})[part["strategy"]] = {"enabled": False}
    p["account"] = {**p["account"], **account_for(cfg, equity)}
    return p


def desk_rulebook(cfg: dict, strategies: list[str], selector: bool) -> dict | None:
    """The selector as rule-table rows on the feature "regime" (None = no selector: every part every day)."""
    if not selector:
        return None
    rows = []
    for r in cfg["selector"]:
        allow = [s for s in r["allow"] if s in strategies]
        row = {"id": f"kind-{r['kind']}", "status": "paper",
               "when": [{"feature": "regime", "op": "==", "value": r["kind"]}],
               "note": f"desk {cfg['name']}: {r['kind']} days"}
        row.update({"allow": allow} if allow else {"block": True})
        rows.append(row)
    off = {"rows": [{"id": "off", "status": "paper", "when": [], "block": True, "note": "not in the desk"}]}
    groups = {g: copy.deepcopy(off) for g in GROUPS if g != cfg["group"]}
    groups[cfg["group"]] = {"rows": rows}
    return {"version": 1, "feature_set_version": 1, "source": cfg["page"], "groups": groups}


def fomc_events(day: str, at: str = "14:00") -> list[dict]:
    """Scheduled FOMC decision days only (unscheduled moves were not known in advance)."""
    y, md = day[:4], day[5:]
    if md in FOMC_SCHEDULED.get(int(y), FOMC_SCHEDULED.get(y, ())):
        return [{"time": at, "name": "FOMC decision", "groups": ["equity_index"], "impact": "high"}]
    return []


def _day_start(kinds: dict, selector: bool, fomc_at: str):
    def start(engine, day):
        if selector:
            for s, k in kinds.get(day, {}).items():
                if s in engine.symbols:
                    engine.regime[s] = k
        engine.set_events(events_for(day, None) + fomc_events(day, fomc_at))
    return start


# -- one run --------------------------------------------------------------------------------------
def _trade_row(t) -> dict:
    ent, ext = tt._ts(t.entry_ts), tt._ts(t.exit_ts)
    return {"sym": t.symbol, "strategy": t.strategy, "day": session_day(ent), "exit_day": session_day(ext),
            "side": 1 if str(getattr(t.side, "value", t.side)).lower() in ("long", "buy") else -1,
            "qty": t.qty, "entry_price": t.entry_price, "exit_price": t.exit_price,
            "gross": t.gross_pnl, "net": t.net_pnl, "risk": t.initial_risk_usd,
            "hold_bars": max(1, round((ext - ent).total_seconds() / 300)), "exit_reason": t.exit_reason,
            "entry_ts": ent.isoformat(), "exit_ts": ext.isoformat()}


def bar_checks(trades, bar_at: dict) -> list[str]:
    """Every fill and exit inside its bar (spread, stop slippage and a cent allowed), no entry at or past
    its own stop, no stop-loss exit counted as a win."""
    out = []
    for t in trades:
        tag = f"{t['sym']} {t['entry_ts'][:16]} {t['strategy']}"
        for what, ts, px in (("entry", t["entry_ts"], t["entry_price"]), ("exit", t["exit_ts"], t["exit_price"])):
            b = bar_at.get((t["sym"], ts))
            if b is None:
                out.append(f"{tag}: no bar at the {what} time {ts}")
                continue
            c = costs_for(t["sym"])
            tol = c.half_spread + b.open * c.stop_slippage_bps / 10_000 + 0.011
            if not (b.low - tol <= px <= b.high + tol):
                out.append(f"{tag}: {what} {px:.2f} outside the bar {b.low:.2f}-{b.high:.2f}")
        if t["risk"] <= 0:
            out.append(f"{tag}: filled at or past its own stop (risk ${t['risk']:.2f})")
        if t["exit_reason"] == "stop loss" and t["net"] > 0:
            out.append(f"{tag}: stop-loss exit counted as a win (${t['net']:.2f})")
    return out


def run_job(job: dict) -> dict:
    """One configuration over every year in ``_G`` (or the random walk). Runs in a worker."""
    cfg, base = _G["cfg"], _G["base"]
    by_year = _G["rw_by_year"] if job.get("walk") else _G["by_year"]
    kinds = _G["rw_kinds"] if job.get("walk") else _G["kinds"]
    exits = cfg["exit_sets"][job["exits"]]
    p = desk_params(base, cfg, job["strategies"], exits, job["equity"])
    rb = desk_rulebook(cfg, job["strategies"], job["selector"])
    start = _day_start(kinds, job["selector"], cfg.get("fomc_time_et", "14:00"))
    trades, problems, spy_bh, guard = [], [], {}, {"daily_stops": 0, "halts": 0}
    for y, yb in sorted(by_year.items()):
        res = run_backtest(yb, p, start_equity=job["equity"], symbols=cfg["symbols"], rulebook=rb, on_day_start=start)
        rows = [_trade_row(t) for t in res.trades]
        bar_at = {(b.symbol, tt._ts(b.ts).isoformat()): b for b in yb}
        problems += [f"{y}: {x}" for x in invariants(res, p)] + [f"{y}: {x}" for x in bar_checks(rows, bar_at)]
        trades += rows
        spy_bh[y] = perf._hold(res.daily, "SPY", job["equity"])
        guard["daily_stops"] += sum(1 for e in res.guard_events if e.get("event") == "daily_loss_halt")
        guard["halts"] += sum(1 for e in res.guard_events if e.get("event") == "max_drawdown_halt")
    print(f"  done {job['name']}: {len(trades)} trades, net {sum(t['net'] for t in trades):,.0f}", flush=True)
    return {"name": job["name"], "trades": trades, "problems": problems, "spy_bh": spy_bh, "guard": guard}


def jobs_for(cfg: dict) -> list[dict]:
    names = [p["strategy"] for p in cfg["parts"]]
    eq, small = float(cfg["equity"]), float(cfg["small_account"])
    jobs = []
    for e in cfg["exit_sets"]:
        jobs.append({"name": f"desk_{e}", "strategies": names, "exits": e, "selector": True, "equity": eq})
        jobs.append({"name": f"mix_{e}", "strategies": names, "exits": e, "selector": False, "equity": eq})
        for part in cfg["parts"]:
            jobs.append({"name": f"part_{part['label']}_{e}", "strategies": [part["strategy"]], "exits": e,
                         "selector": False, "equity": eq})
            if len(names) > 1:
                jobs.append({"name": f"loo_{part['label']}_{e}", "selector": True, "exits": e, "equity": eq,
                             "strategies": [n for n in names if n != part["strategy"]]})
        jobs.append({"name": f"small_{e}", "strategies": names, "exits": e, "selector": True, "equity": small})
        jobs.append({"name": f"walk_{e}", "strategies": names, "exits": e, "selector": True, "equity": eq, "walk": True})
    return jobs


def _run_all(jobs: list[dict], workers: int | None) -> dict[str, dict]:
    n = max(1, min(len(jobs), workers or os.cpu_count() or 1))
    if n == 1 or "fork" not in mp.get_all_start_methods():
        return {j["name"]: run_job(j) for j in jobs}
    with mp.get_context("fork").Pool(n) as pool:
        return {r["name"]: r for r in pool.imap_unordered(run_job, jobs)}


# -- judging --------------------------------------------------------------------------------------
def summary(trades: list[dict], days: list[str], equity: float) -> dict:
    years = sorted({d[:4] for d in days})
    by_year = {y: round(sum(t["net"] for t in trades if t["exit_day"][:4] == y), 2) for y in years}
    net = round(sum(t["net"] for t in trades), 2)
    by_strat: dict[str, dict] = {}
    for t in trades:
        s = by_strat.setdefault(t["strategy"], {"trades": 0, "net": 0.0})
        s["trades"] += 1
        s["net"] = round(s["net"] + t["net"], 2)
    wins = [t for t in trades if t["net"] > 0]
    return {"net": net, "trades": len(trades), "win_rate": round(len(wins) / len(trades), 3) if trades else 0.0,
            "by_year": by_year, "years_up": f"{sum(1 for v in by_year.values() if v > 0)}/{len(years)}",
            "sharpe": round(sharpe([x / equity for x in tt._daily(trades, days)]), 4), "by_strategy": by_strat}


def by_kind(trades: list[dict], kinds: dict) -> dict:
    out: dict[str, dict] = {}
    for t in trades:
        k = kinds.get(t["day"], {}).get(t["sym"], "none")
        o = out.setdefault(k, {"trades": 0, "net": 0.0})
        o["trades"] += 1
        o["net"] = round(o["net"] + t["net"], 2)
    return out


def run(bars, base: dict, cfg: dict, files=None, workers: int | None = None, rw_days: int = RW_DAYS) -> dict:
    syms = cfg["symbols"]
    bars = [b for b in bars if b.symbol in syms]
    days = sorted({session_day(b.ts) for b in bars})
    assert_design(days)
    sessions = tt._sessions(bars)
    kinds = kinds_by_day(sessions_from_bars(bars), syms)
    rw = vol_shock_walk(syms, date(2001, 1, 2), rw_days)
    rw_sessions = tt._sessions(rw)
    _G.update(cfg=cfg, base=base, by_year=tt._by_year(bars), kinds=kinds,
              rw_by_year=tt._by_year(rw), rw_kinds=kinds_by_day(sessions_from_bars(rw), syms))
    jobs = jobs_for(cfg)
    print(f"combined desk {cfg['name']}: {len(jobs)} runs on {len(days)} design days", flush=True)
    out = _run_all(jobs, workers)
    eq = float(cfg["equity"])
    s = {k: summary(v["trades"], days if not k.startswith("walk_") else
                    sorted({session_day(b.ts) for b in rw}), eq if not k.startswith("small_") else float(cfg["small_account"]))
         for k, v in out.items()}
    exit_sets = list(cfg["exit_sets"])
    family = [f"{w}_{e}" for e in exit_sets for w in ("desk", "mix")]
    p = pbo([tt._daily(out[k]["trades"], days) for k in family])
    n_trials = tt._n_trials(files) + len(family)
    verdict = {}
    for e in exit_sets:
        k = f"desk_{e}"
        v = tt.judge(out[k]["trades"], days, sessions, n_trials, p)
        net = v["net"]
        best = max((f"part_{pt['label']}_{e}" for pt in cfg["parts"]), key=lambda x: s[x]["net"])
        best_sh = max(s[f"part_{pt['label']}_{e}"]["sharpe"] for pt in cfg["parts"])
        rr = tt.random_entries(out[f"walk_{e}"]["trades"], rw_sessions)
        v["checks"]["no_year_over_half"] = net > 0 and max(v["by_year"].values()) <= 0.5 * net
        v["checks"]["random_walk_gate"] = not (rr["beat"] is not None and rr["beat"] >= RANDOM_MIN_BEAT)
        v["checks"]["mix_adds"] = net >= s[best]["net"] and s[k]["sharpe"] >= best_sh
        v["checks"]["clean"] = not out[k]["problems"]
        v["passed"] = all(v["checks"].values())
        v.update(best_part=best, best_part_net=s[best]["net"], best_part_sharpe=best_sh, sharpe=s[k]["sharpe"],
                 walk={"trades": s[f"walk_{e}"]["trades"], "net": s[f"walk_{e}"]["net"], "random": rr},
                 spy_buy_and_hold=out[k]["spy_bh"], guard=out[k]["guard"],
                 by_kind=by_kind(out[k]["trades"], kinds), problems=out[k]["problems"][:20],
                 problem_count=len(out[k]["problems"]))
        verdict[k] = v
    kind_days: dict[str, int] = {}
    for d in kinds.values():
        for k in d.values():
            kind_days[k] = kind_days.get(k, 0) + 1
    return {"config": cfg, "years": sorted({d[:4] for d in days}), "pbo": round(p, 3), "n_trials": n_trials,
            "family": family, "verdict": verdict, "runs": s, "kind_days": kind_days,
            "problems": {k: len(v["problems"]) for k, v in out.items()},
            "ran_at": datetime.now(timezone.utc).isoformat(timespec="minutes")}


def trial_lines(r: dict, stamp: str) -> str:
    syms = "+".join(r["config"]["symbols"])
    return "".join(json.dumps({"key": f"DESK_{r['config']['name']}_{k}|{syms}", "run": stamp, "stage": "live-engine",
                               "n": r["runs"][k]["trades"], "net_usd": r["runs"][k]["net"],
                               "passed": r["verdict"].get(k, {}).get("passed", False)}, sort_keys=True) + "\n"
                   for k in r["family"])


# -- report ---------------------------------------------------------------------------------------
def _usd(x) -> str:
    return "n/a" if x is None else f"${x:,.0f}"


def report(r: dict, stamp: str) -> str:
    cfg, v, runs = r["config"], r["verdict"], r["runs"]
    passed = [k for k in v if v[k]["passed"]]
    L = [f"# Combined desk {cfg['name']}: history test ({stamp})", "",
         f"Design years {r['years'][0]}-{r['years'][-1]} (2025-2026 locked, not read). Live engine with settings v5 and "
         f"its risk rules, risk {cfg['risk_pct'] * 100:.2f}% of the account, one fresh ${cfg['equity']:,.0f} account a year, "
         "spread, fees and stop slippage counted, scheduled FOMC days and weekly releases fed in. Mix, selector and "
         f"pass rules written first: {cfg['page']}.", "", "## Verdict", "",
         f"PASSED: {', '.join(passed)}." if passed else "FAILED: no desk version passed every check. Final for this mix and selector.",
         "", f"PBO across {', '.join(r['family'])}: {r['pbo']:.2f} (needs under {PBO_MAX}). "
         f"Trials counted for deflated Sharpe: {r['n_trials']}.", "",
         "| Check | " + " | ".join(v) + " |", "|---|" + "---|" * len(v)]
    for c in next(iter(v.values()))["checks"]:
        L.append(f"| {c} | " + " | ".join("pass" if v[k]["checks"][c] else "FAIL" for k in v) + " |")
    L += ["", "| | " + " | ".join(v) + " |", "|---|" + "---|" * len(v)]
    rows = [("Net", lambda x: _usd(x["net"])), ("Trades", lambda x: str(x["trades"])),
            ("Win rate", lambda x: f"{x['win_rate']:.0%}"), ("Years up", lambda x: x["years_up"]),
            ("Beat random", lambda x: f"{x['random']['beat']:.0%}" if x["random"]["beat"] is not None else "n/a"),
            ("Deflated Sharpe", lambda x: f"{x['deflated_sharpe']:.2f} (needs {DSR_MIN})"),
            ("Best part alone", lambda x: f"{x['best_part']} {_usd(x['best_part_net'])}"),
            ("Random walk", lambda x: f"{x['walk']['trades']} trades, {_usd(x['walk']['net'])}, beat random "
             f"{x['walk']['random']['beat'] if x['walk']['random']['beat'] is not None else 'n/a'}"),
            ("Day stops / halts", lambda x: f"{x['guard']['daily_stops']} / {x['guard']['halts']}"),
            ("Bar and invariant problems", lambda x: str(x["problem_count"]))]
    for name, fn in rows:
        L.append(f"| {name} | " + " | ".join(fn(v[k]) for k in v) + " |")
    L += ["", "## Net by year vs SPY buy-and-hold (fresh account each year)", "",
          "| Year | " + " | ".join(v) + " | SPY buy-and-hold |", "|---|" + "---|" * (len(v) + 1)]
    first = next(iter(v.values()))
    for y in r["years"]:
        L.append(f"| {y} | " + " | ".join(_usd(v[k]["by_year"].get(y)) for k in v) + f" | {_usd(first['spy_buy_and_hold'].get(y))} |")
    L += ["", "## Every run (net, trades, years up, daily Sharpe)", "", "| Run | Net | Trades | Years up | Sharpe |",
          "|---|---|---|---|---|"]
    for k in sorted(runs):
        x = runs[k]
        L.append(f"| {k} | {_usd(x['net'])} | {x['trades']} | {x['years_up']} | {x['sharpe']:.3f} |")
    for k in v:
        L += ["", f"## Inside {k}: each part's own trades", "", "| Part | Trades | Net |", "|---|---|---|"]
        for st, x in sorted(runs[k]["by_strategy"].items()):
            L.append(f"| {st} | {x['trades']} | {_usd(x['net'])} |")
        L += ["", f"By kind of day ({k}):", ""]
        for kd, x in sorted(v[k]["by_kind"].items()):
            L.append(f"- {kd}: {x['trades']} trades, {_usd(x['net'])}")
    L += ["", "## Kind-of-day counts (ETF-days)", ""] + [f"- {k}: {n}" for k, n in sorted(r["kind_days"].items())]
    probs = {k: n for k, n in r["problems"].items() if n}
    L += ["", "## Problems found by the bar and invariant checks", "",
          ("None." if not probs else ", ".join(f"{k}: {n}" for k, n in sorted(probs.items())))]
    for k in v:
        L += [f"- {x}" for x in v[k]["problems"]]
    return "\n".join(L) + "\n"
