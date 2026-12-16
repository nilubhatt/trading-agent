"""Tonight's end-to-end test on real past data (runs in AWS, never trades).

1. Load Alpaca 5-minute history since 2016 into S3 (``history.backfill``, resumable across runs).
2. Replay the whole account (all 8 ETFs, one $100k account, the real risk gate, sit-out rule and
   1%/10% stops) over every year, with the signed settings and rule table.
3. Check invariants on every trade: risk within the per-trade budget, flat by the close, no entries
   after a daily stop or the drawdown halt.
4. Replay a sample of past sessions from their journals and check the decisions come out identical.
5. Compare each group with random entries on the last two years, and write a performance summary
   (``perf``) to ``knowledge-base/test-results/`` for the sync to copy into GitHub.

The strategy is still the placeholder, so the figures test the machinery, not an edge.
"""

from __future__ import annotations

import json
import os
import random
import time
from datetime import date, datetime, timezone

from . import history, perf, replay, rulebook, signing
from . import params as params_mod
from .backtest.simulator import SimSession, run_backtest
from .clock import session_day
from .review import ladder
from .universe import GROUPS, UNIVERSE

RESULTS_DIR = "knowledge-base/test-results"
RESULTS_VERSION = 4  # bump when the results gain a part, so the next run redoes them


def invariants(res, params: dict) -> list[str]:
    budget = float(params["account"]["risk_per_trade_usd"])
    out: list[str] = []
    for t in res.trades:
        if t.initial_risk_usd > budget + 0.5:  # sizing buffer (Dec 14): no trade over the budget at the fill
            out.append(f"{t.symbol} {t.entry_ts}: risk ${t.initial_risk_usd:.2f} above the ${budget:.0f} budget")
        if str(t.entry_ts)[:10] != str(t.exit_ts)[:10]:
            out.append(f"{t.symbol} {t.entry_ts}: held overnight (exit {t.exit_ts})")
    halts = [e for e in res.guard_events if e.get("event") == "max_drawdown_halt"]
    if halts:
        h = str(halts[0]["ts"])
        late = [t for t in res.trades if str(t.entry_ts) > h]
        if late:
            out.append(f"{len(late)} trades entered after the drawdown halt on {h}")
    for e in res.guard_events:
        if e.get("event") == "daily_loss_halt":
            ts = str(e["ts"])
            after = [t for t in res.trades if str(t.entry_ts)[:10] == ts[:10] and str(t.entry_ts) > ts]
            if after:
                out.append(f"{len(after)} trades entered after the daily stop on {ts[:10]}")
    return out


def _sample_days(bars, n_days: int, warmup: int = 20, seed: int = 0) -> list[str]:
    days = sorted({session_day(b.ts) for b in bars})
    pool = days[warmup:]
    return sorted(random.Random(seed).sample(pool, min(n_days, len(pool))))


def _random_stats(v: dict) -> dict:
    import statistics
    nets, c = v["nets"], v.get("candidate_net", 0.0)
    return {"runs": len(nets), "candidate_net": c,
            "beaten_frac": round(sum(1 for n in nets if n < c) / len(nets), 4) if nets else 0.0,
            "random_median": round(statistics.median(nets), 2) if nets else None}


def replay_sample(bars, params: dict, n_days: int = 20, warmup: int = 20, seed: int = 0, rb=None,
                  only_days: list[str] | None = None) -> dict:
    days = sorted({session_day(b.ts) for b in bars})
    picks = sorted(only_days) if only_days is not None else _sample_days(bars, n_days, warmup, seed)
    by_day: dict[str, list] = {}
    for b in bars:
        by_day.setdefault(session_day(b.ts), []).append(b)
    out = {"sessions": 0, "identical": 0, "actions": 0, "mismatches": []}
    for d in picks:
        i = days.index(d)
        window = [b for dd in days[max(0, i - warmup):i + 1] for b in by_day[dd]]
        snap, events, n = SimSession.run_day_with_journal(window, params, rulebook=rb)
        chk = replay.check(snap, events)
        out["sessions"] += 1
        out["actions"] += n
        if chk["identical"]:
            out["identical"] += 1
        else:
            out["mismatches"].append({"day": d, "first": chk["mismatches"][:3]})
    out["days"] = picks
    return out


def _settings(files):
    """The live settings and rule table. This job never trades or writes settings, so in AWS it runs
    without the signing key and reads the files unverified (said so in the results)."""
    import os
    if os.environ.get("PARAMS_SIGNING_KEY"):
        p, _ = signing.read_verified(files)
        p = p or params_mod.default_params()
        rb, note = rulebook.read_verified(files, p)
        return p, rb, note
    raw = files.read("config/params.json")
    p = json.loads(raw) if raw else params_mod.default_params()
    rraw = files.read(rulebook.RULEBOOK_PATH)
    rb = json.loads(rraw) if rraw else rulebook.default_rulebook(p)
    rulebook.validate(rb, p)
    return p, rb, "settings and rule table read without a signature check (this job has no signing key)"


STATUS_PATH = f"{RESULTS_DIR}/status.json"


def _status(files, **kw) -> None:
    kw["at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    files.write(STATUS_PATH, json.dumps(kw, default=str, indent=1), f"past-data test: {kw.get('step')}")


def run(files, broker, today: date | None = None, **kw) -> dict:
    """Same as ``_run``, but leaves a progress file (and any error) where the sync copies it."""
    import traceback
    _status(files, step="started")
    try:
        out = _run(files, broker, today, **kw)
        _status(files, step="finished" if out["status"] in ("written", "already written") else out["status"], result=out)
        return out
    except Exception as e:
        _status(files, step="failed", error=f"{type(e).__name__}: {e}", trace=traceback.format_exc()[-3000:])
        raise


def _news_counts(files, budget_s: float) -> dict:
    """Research only (never trades): add GDELT daily article counts to the events file in S3, resuming
    from what earlier runs got. Runs only inside AWS Lambda; the pattern-research job merges it."""
    if not os.environ.get("AWS_LAMBDA_FUNCTION_NAME") or budget_s < 30:
        return {"status": "skipped"}
    from .research import calendar as cal
    from .research import sources
    path = f"{cal.EVENTS_DIR}/news-attention.json"
    try:
        prev = files.read(path)
        gd = sources.fetch_gdelt(existing=json.loads(prev) if prev else None, budget_s=budget_s)
        files.write(path, json.dumps(gd, indent=0, sort_keys=True), "News counts (GDELT)")
        return {"days": sum(len(v) for v in gd["daily"].values()),
                "refused": sum(1 for e in gd["errors"] if "not asked" not in e)}
    except Exception as e:  # noqa: BLE001 - research data must never break the nightly job
        return {"status": "error", "error": type(e).__name__}


def _lock_off(params: dict) -> dict:
    """The live settings with the Dec 16 profit lock switched off (for the comparison only)."""
    import copy
    p = copy.deepcopy(params)
    for g in (p.get("groups") or {}).values():
        g.setdefault("exits", {})["lock_from_r"] = 0.0
    return p


def _run(files, broker, today: date | None = None, first_year: int = history.FIRST_YEAR, budget_s: float = 780,
        random_runs: int = 100, sample_days: int = 20, backfill_budget_s: float | None = None) -> dict:
    """One AWS run has 15 minutes and the whole job takes longer, so it goes in steps saved to a
    work file as they finish: account replay, sample-session replays (a few days at a time), then
    random entries for each group (a batch at a time). Each run picks up where the last stopped,
    and always does at least one piece, so the job finishes over a few scheduled runs."""
    t0 = time.monotonic()
    left = lambda: budget_s - (time.monotonic() - t0)  # noqa: E731
    today = today or datetime.now(timezone.utc).date()
    syms = list(UNIVERSE)
    bf = history.backfill(broker, files, syms, first_year, today.year, today=today,
                          time_budget_s=backfill_budget_s if backfill_budget_s is not None else budget_s * 0.6)
    if bf["remaining"]:
        return {"status": "loading history", "stored": len(bf["stored"]), "remaining": len(bf["remaining"])}
    stamp = today.isoformat()
    md_path, js_path = f"{RESULTS_DIR}/history-{stamp}.md", f"{RESULTS_DIR}/history-{stamp}.json"
    prev = files.read(js_path)
    if prev is not None and json.loads(prev).get("version") == RESULTS_VERSION:
        # tonight's results are done: a few minutes of daily news counts (GDELT refuses GitHub's
        # servers), then the rest of the run on 1-minute bars (scalp tests)
        news = _news_counts(files, min(240.0, max(0.0, left() - 300)))
        mb = history.backfill(broker, files, list(history.MINUTE_SYMBOLS), first_year, today.year, today=today,
                              time_budget_s=max(30.0, left() - 120), tf="1min")
        from .research import quiver
        try:
            qv = quiver.refresh(files, os.environ.get("QUIVER_API_KEY"), stamp)
        except Exception as e:  # noqa: BLE001 - research data must never break the nightly job
            qv = {"status": "error", "error": type(e).__name__}
        return {"status": "already written", "json": js_path, "congress_trades": qv, "news_counts": news,
                "minute_bars": {"stored": len(mb["stored"]), "remaining": len(mb["remaining"])}}
    work_path = f"{RESULTS_DIR}/work-{stamp}-v{RESULTS_VERSION}.json"
    work = json.loads(files.read(work_path) or "{}")
    save = lambda: files.write(work_path, json.dumps(work, default=str), f"past-data test work {stamp}")  # noqa: E731
    params, rb, note = _settings(files)
    _status(files, step="loading bars", done=sorted(work), elapsed_s=round(time.monotonic() - t0))
    bars = history.load(files, syms, first_year, today.year)
    did = 0
    if "summary" not in work:
        _status(files, step="replaying the whole account", bars=len(bars), elapsed_s=round(time.monotonic() - t0))
        res = run_backtest(bars, params, rulebook=rb)
        work["summary"] = perf.summarize(res, syms)
        work["invariants"] = invariants(res, params)
        save()
        did += 1
    # each year as a fresh $100,000 account: the drawdown halt ends the whole-period run for good
    fresh = work.setdefault("fresh_years", {})
    years = sorted({session_day(b.ts)[:4] for b in bars})
    if len(fresh) < len(years):
        _status(files, step="each year as a fresh account", done=len(fresh), of=len(years),
                elapsed_s=round(time.monotonic() - t0))
    for y in years:
        if y in fresh:
            continue
        if did and left() < 60:
            return {"status": "in progress", "step": "each year as a fresh account", "done": len(fresh), "of": len(years)}
        yr = run_backtest([b for b in bars if session_day(b.ts)[:4] == y], params, rulebook=rb)
        ys = perf.summarize(yr, syms)
        fresh[y] = {"net": ys["portfolio"]["net"], "spy_buy_and_hold": ys["portfolio"]["spy_buy_and_hold"],
                    "max_drawdown_usd": ys["portfolio"]["max_drawdown_usd"], "trades": ys["trades"]["count"],
                    "win_rate": ys["trades"]["win_rate"], "flat_days": ys["portfolio"]["flat_days"],
                    "days": ys["portfolio"]["days"], "daily_loss_stops": ys["guard"]["daily_loss_stops"],
                    "drawdown_halt_on": ys["guard"]["drawdown_halt_on"],
                    "groups": {g: v["net"] for g, v in ys["groups"].items()}}
        save()
        did += 1
    # Dec 16 lesson 2 (give-back): the same years with the profit lock off, to compare
    off = work.setdefault("fresh_years_lock_off", {})
    p_off = _lock_off(params)
    for y in years:
        if y in off:
            continue
        if did and left() < 60:
            return {"status": "in progress", "step": "profit lock comparison", "done": len(off), "of": len(years)}
        yr = run_backtest([b for b in bars if session_day(b.ts)[:4] == y], p_off, rulebook=rb)
        ys = perf.summarize(yr, syms)
        off[y] = {"net": ys["portfolio"]["net"], "max_drawdown_usd": ys["portfolio"]["max_drawdown_usd"],
                  "trades": ys["trades"]["count"], "win_rate": ys["trades"]["win_rate"]}
        save()
        did += 1
    # sample sessions, a few at a time
    rep = work.setdefault("replay", {"sessions": 0, "identical": 0, "actions": 0, "mismatches": [], "days": []})
    picks = _sample_days(bars, sample_days)
    todo = [d for d in picks if d not in rep["days"]]
    if todo:
        _status(files, step="sample replays", done=len(rep["days"]), of=len(picks), elapsed_s=round(time.monotonic() - t0))
    for d in todo:
        if did and left() < 60:
            break
        one = replay_sample(bars, params, rb=rb, only_days=[d])
        for k in ("sessions", "identical", "actions"):
            rep[k] += one[k]
        rep["mismatches"] += one["mismatches"]
        rep["days"].append(d)
        save()
        did += 1
    if len(rep["days"]) < len(picks):
        return {"status": "in progress", "step": "sample replays", "done": len(rep["days"]), "of": len(picks)}
    # random entries, one group and a batch of runs at a time
    rnd = work.setdefault("random", {})
    recent = None
    for g, members in GROUPS.items():
        gsyms = [s for s in members if s in syms]
        cur = rnd.setdefault(g, {"nets": [], "batches": 0})
        while len(cur["nets"]) < random_runs:
            if did and left() < 60:
                return {"status": "in progress", "step": f"random entries ({g})", "done": len(cur["nets"]),
                        "of": random_runs}
            recent = recent if recent is not None else ladder._last_days(bars, 2.0)
            gb = [b for b in recent if b.symbol in gsyms]
            if "candidate_net" not in cur:
                cand = run_backtest(gb, params, symbols=gsyms, rulebook=rb)
                cur["candidate_net"] = round(sum(t.net_pnl for t in cand.trades), 2)
                cur["tpd"] = len(cand.trades) / max(1, len({x["day"] for x in cand.daily})) / max(1, len(gsyms))
            _status(files, step=f"random entries ({g})", done=len(cur["nets"]), of=random_runs,
                    elapsed_s=round(time.monotonic() - t0))
            b = ladder.random_entry_benchmark(gb, params, gsyms, cur["candidate_net"],
                                              runs=random_runs - len(cur["nets"]), seed=7 + cur["batches"],
                                              trades_per_symbol_day=cur["tpd"], time_budget_s=max(1.0, left() - 60))
            cur["nets"] += b["nets"]
            cur["batches"] += 1
            save()
            did += 1
    summary, inv = work["summary"], work["invariants"]
    rep["days"] = sorted(rep["days"])
    rnd = {g: _random_stats(v) for g, v in rnd.items()}
    fresh = work["fresh_years"]
    data = {"version": RESULTS_VERSION, "fresh_years": fresh,
            "written_at": datetime.now(timezone.utc).isoformat(), "rulebook": {"version": rb.get("version"), "note": note},
            "bars": len(bars), "summary": summary, "invariants": inv, "replay": rep, "random_entry": rnd}
    won = sum(1 for v in fresh.values() if v["net"] > 0)
    beat = sum(1 for v in fresh.values() if v["spy_buy_and_hold"] is not None and v["net"] > v["spy_buy_and_hold"])
    extra = ["## Each year as a fresh $100,000 account", "",
             "The 10% drawdown halt ends the whole-period run for good, as it would live, so each year is also "
             "replayed on its own from a fresh account. This is where every year gets tested.", "",
             f"Years with a profit: {won} of {len(fresh)}. Years that beat SPY buy-and-hold: {beat} of {len(fresh)}.", "",
             "| Year | Net | SPY buy-and-hold | Equity index | Sectors | Commodities | Trades | Win rate | Days sat out | "
             "1% day stops | 10% halt | Largest drop |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for y, v in sorted(fresh.items()):
        gr = v.get("groups", {})
        extra.append(f"| {y} | {perf._m(v['net'])} | {perf._m(v['spy_buy_and_hold'])} | "
                     f"{perf._m(gr.get('equity_index'))} | {perf._m(gr.get('sectors'))} | {perf._m(gr.get('commodities'))} | "
                     f"{v['trades']} | {perf._pct(v['win_rate'])} | {v['flat_days']} of {v['days']} | "
                     f"{v['daily_loss_stops']} | {str(v['drawdown_halt_on'])[:10] if v['drawdown_halt_on'] else 'no'} | "
                     f"{perf._m(v['max_drawdown_usd'])} |")
    off = work.get("fresh_years_lock_off", {})
    if off:
        on_net = sum(v["net"] for y, v in fresh.items() if y in off)
        off_net = sum(v["net"] for y, v in off.items())
        better = sum(1 for y, v in off.items() if y in fresh and fresh[y]["net"] > v["net"])
        extra += ["", "## Profit lock (Dec 16 lesson): on vs off", "",
                  "With the lock on, once the best open profit reaches 1x the risk budget the stop keeps half of it. "
                  "Same years, same settings otherwise, each year a fresh account.", "",
                  f"Total net with the lock: {perf._m(on_net)}; without: {perf._m(off_net)}. "
                  f"The lock did better in {better} of {len(off)} years.", "",
                  "| Year | Net, lock on | Net, lock off | Largest drop, on | Largest drop, off | Win rate, on | Win rate, off |",
                  "|---|---|---|---|---|---|---|"]
        for y, v in sorted(off.items()):
            f = fresh.get(y, {})
            extra.append(f"| {y} | {perf._m(f.get('net'))} | {perf._m(v['net'])} | {perf._m(f.get('max_drawdown_usd'))} | "
                         f"{perf._m(v['max_drawdown_usd'])} | {perf._pct(f.get('win_rate'))} | {perf._pct(v['win_rate'])} |")
        data["fresh_years_lock_off"] = off
    extra += ["", "## Invariants (checked on every trade)", "",
             ("- All held: every trade risked no more than the per-trade budget, closed the same day, and no trade "
              "started after a daily stop or the drawdown halt." if not inv else
              f"- {len(inv)} problems found. First ones: " + "; ".join(inv[:5])), "",
             "## Replay check (past sessions rebuilt from their logged inputs)", "",
             f"- {rep['identical']} of {rep['sessions']} sample sessions came out identical "
             f"({rep['actions']} decisions compared). Days: {', '.join(rep['days'])}.", "",
             "## Random entries (last two years, same stops, sizing and risk gate)", "",
             "| Group | Strategy net | Random median | Share of random runs beaten | Runs |", "|---|---|---|---|---|"]
    for g, b in rnd.items():
        extra.append(f"| {g} | ${b['candidate_net']:,.0f} | "
                     f"{perf._m(b['random_median'])} | "
                     f"{b['beaten_frac']:.0%} | {b['runs']} |")
    extra += ["", "A change only goes live if it beats random entries in at least 95% of runs, wins in at least "
              "70% of years, and passes the overfitting checks (see knowledge-base/rules/decision-loop.md)."]
    md = "\n".join(perf.markdown(summary, f"Past-data test, {stamp}", extra)) + "\n"
    files.write(js_path, json.dumps(data, indent=1, default=str), f"history test {stamp}")
    files.write(md_path, md, f"history test {stamp}")
    files.write(f"{RESULTS_DIR}/latest.md", md, f"history test {stamp}")
    return {"status": "written", "markdown": md_path, "json": js_path, "invariants": len(inv),
            "replay": f"{rep['identical']}/{rep['sessions']}", "net": summary["portfolio"]["net"]}
