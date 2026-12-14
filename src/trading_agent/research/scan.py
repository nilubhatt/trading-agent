"""Run every registered pattern on the design years and decide which are candidates.

The rule for a candidate was written down before the first scan (knowledge-base/research/patterns/
README.md) and is the code below:

* at least 100 trades on that ETF over the design years;
* false-discovery-adjusted q of 0.05 or less, counting every test ever logged in TRIALS (so each
  new idea makes the bar higher for all of them);
* at least 2 basis points a trade after the round-trip spread, in the direction it would be traded;
* the same direction in both halves of the design years (2016-2020 and 2021-2024), each with a
  t-statistic of 1 or more;
* the same direction in at least two thirds of the design years that had 10 or more trades.

Returns are measured without stops, entry at the open of the bar after the signal, exit at the
stated slot (15:55 unless the rule says otherwise). A candidate then has to become a real strategy
with stops and sizing and pass the strategy lab's ladder; this scan only says where to look.
"""

from __future__ import annotations

import json
import math
from datetime import datetime, timezone

from ..universe import GROUPS
from . import calendar as cal
from . import hypotheses as hy
from .days import build_days, hhmm
from .vault import DESIGN_LAST_YEAR, assert_design

TRIALS = "knowledge-base/research/patterns/trials.jsonl"
FIRST_HALF_END = "2020-12-31"
MIN_N, MAX_Q, MIN_NET_BPS, MIN_HALF_T, MIN_YEAR_FRAC = 100, 0.05, 2.0, 1.0, 2 / 3


def _stats(xs: list[float]) -> dict:
    n = len(xs)
    if n < 2:
        return {"n": n, "mean": (xs[0] if xs else 0.0), "t": 0.0}
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    # two equal trades leave a rounding-size spread; treat that as no spread, not as huge evidence
    return {"n": n, "mean": m, "t": (m / (sd / math.sqrt(n)) if sd > 1e-9 * max(1.0, abs(m)) else 0.0)}


def p_value(t: float) -> float:
    return math.erfc(abs(t) / math.sqrt(2))


def bh_q(ps: list[float]) -> list[float]:
    """Benjamini-Hochberg adjusted q-values, in the input order."""
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    q = [1.0] * m
    best = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        best = min(best, ps[i] * m / rank)
        q[i] = best
    return q


def run_one(days, hyp, skip_macro: bool) -> list[dict]:
    rows = []
    for d in days:
        if not d.complete():
            continue
        if skip_macro and any(k in d.tags for k in hy.MACRO):
            continue
        sig = hyp.fn(d)
        if not sig:
            continue
        if isinstance(sig, list):  # several trades with their own prices: one result for the day
            g = sum(sd * (pb - pa) / pa * 1e4 for sd, _, _, pa, pb in sig)
            cost = sum(d.cost_bps(pa) for _, _, _, pa, _ in sig)
            rows.append({"day": d.day, "side": sig[0][0], "gross": g, "cost": cost, "entry": hhmm(sig[0][1]),
                         "trades": len(sig)})
            continue
        side, a, b = sig
        pa, pb = d.open_at(a), d.open_at(b)
        if not pa or not pb:
            continue
        rows.append({"day": d.day, "side": side, "gross": side * (pb - pa) / pa * 1e4, "cost": d.cost_bps(pa),
                     "entry": hhmm(a)})
    return rows


def judge(rows: list[dict], fixed_dir: bool = False) -> dict:
    g = [r["gross"] for r in rows]
    s = _stats(g)
    direction = 1 if (fixed_dir or s["mean"] >= 0) else -1
    cost = sum(r["cost"] for r in rows) / len(rows) if rows else 0.0
    h1 = _stats([r["gross"] for r in rows if r["day"] <= FIRST_HALF_END])
    h2 = _stats([r["gross"] for r in rows if r["day"] > FIRST_HALF_END])
    years: dict[str, list[float]] = {}
    for r in rows:
        years.setdefault(r["day"][:4], []).append(r["gross"])
    ymeans = {y: round(sum(v) / len(v), 2) for y, v in sorted(years.items())}
    counted = [y for y, v in years.items() if len(v) >= 10]
    agree = sum(1 for y in counted if ymeans[y] * direction > 0)
    return {"n": s["n"], "mean_gross_bps": round(s["mean"], 3), "t": round(s["t"], 3), "p": p_value(s["t"]),
            "cost_bps": round(cost, 3), "net_bps": round(direction * s["mean"] - cost, 3),
            "direction": "follow" if direction > 0 else "fade",
            "long_share": round(sum(1 for r in rows if r["side"] * direction > 0) / len(rows), 3) if rows else None,
            "half1": {"n": h1["n"], "mean": round(h1["mean"], 3), "t": round(h1["t"], 3)},
            "half2": {"n": h2["n"], "mean": round(h2["mean"], 3), "t": round(h2["t"], 3)},
            "years": ymeans, "years_agree": f"{agree}/{len(counted)}",
            "_agree": agree, "_counted": len(counted), "_dir": direction}


def reasons_against(r: dict) -> list[str]:
    out = []
    if r["n"] < MIN_N:
        out.append(f"only {r['n']} trades")
    if r["q"] > MAX_Q:
        out.append(f"q {r['q']:.2f} (could be luck)")
    if r["net_bps"] < MIN_NET_BPS:
        out.append(f"{r['net_bps']:.1f} bps a trade after spread")
    d = r["_dir"]
    for k, name in (("half1", "2016-2020"), ("half2", "2021-2024")):
        if r[k]["mean"] * d <= 0 or abs(r[k]["t"]) < MIN_HALF_T:
            out.append(f"weak or reversed in {name}")
    if r["_counted"] == 0 or r["_agree"] / r["_counted"] < MIN_YEAR_FRAC:
        out.append(f"same direction in {r['years_agree']} years")
    return out


def read_trials(files) -> list[dict]:
    text = files.read(TRIALS) if files else None
    return [json.loads(x) for x in (text or "").splitlines() if x.strip()]


def scan(bars, files=None, symbols: list[str] | None = None, run_id: str | None = None, log=print,
         only: str | None = None, days: dict | None = None, ordinary: bool = False) -> dict:
    """``only``: comma-separated id prefixes (e.g. "B" for the Brooks rules). Tests not run here
    still count in the luck check from the trial log. ``days``: sessions already built from these
    bars (the scalp tests pass days carrying 1-minute bars). ``ordinary``: judge every rule on ordinary
    sessions only (big-news sessions flagged by research/ordinary.py left out); these are separate
    counted tests with "~ord" in their id."""
    run_id = run_id or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H%MZ")
    by_sym = days if days is not None else build_days(bars)
    all_days = sorted({d.day for v in by_sym.values() for d in v})
    assert_design(all_days)  # the vault never reaches the scan
    tags, notes = cal.build(all_days, files)
    for v in by_sym.values():
        for d in v:
            d.tags = tags.get(d.day, {})
    symbols = symbols or sorted(by_sym)
    results = []
    prefixes = tuple(only.split(",")) if only else None
    flagged = {}
    if ordinary:
        from . import ordinary as od
        flagged = od.flags(by_sym)
    for vid, h, skip in hy.variants():
        if prefixes and not vid.startswith(prefixes):
            continue
        vkey = vid + ("~ord" if ordinary else "")
        for sym in symbols:
            sd = by_sym.get(sym, [])
            if ordinary:
                fl = flagged.get(sym, {})
                sd = [d for d in sd if d.day not in fl]
            rows = run_one(sd, h, skip)
            if not rows:
                continue
            j = judge(rows, h.fixed_dir)
            results.append({"key": f"{vkey}|{sym}", "variant": vkey, "hypothesis": h.id, "symbol": sym,
                            "skip_macro": skip, "words": h.words, "source": h.source, **j})
        log(f"{vid} done")
    # false-discovery control over every test ever logged (a re-run of the same test replaces it)
    prior = {t["key"]: t["p"] for t in read_trials(files) if t.get("stage") == 1}
    for r in results:
        prior.pop(r["key"], None)
    ps = [r["p"] for r in results] + list(prior.values())
    qs = bh_q(ps)
    for r, q in zip(results, qs):
        r["q"] = round(q, 5)
        r["reasons"] = reasons_against(r)
        r["candidate"] = not r["reasons"]
    for r in results:
        for k in ("_agree", "_counted", "_dir"):
            r.pop(k, None)
    flag_note = None
    if ordinary:
        flag_note = {s: len(flagged.get(s, {})) for s in symbols}
    return {"run": run_id, "stage": 1, "design_years": f"{all_days[0]} to {all_days[-1]}",
            "ordinary_only": ordinary, "flagged_sessions": flag_note,
            "design_last_year": DESIGN_LAST_YEAR, "tests_this_run": len(results),
            "tests_counted": len(ps), "event_sources": notes,
            "event_counts": _event_counts(tags), "results": results}


def _event_counts(tags: dict) -> dict:
    c: dict[str, int] = {}
    for t in tags.values():
        for k in t:
            c[k] = c.get(k, 0) + 1
    return dict(sorted(c.items()))


def log_trials(files, res: dict) -> None:
    old = [t for t in read_trials(files) if not (t.get("stage") == 1 and t["key"] in {r["key"] for r in res["results"]})]
    new = [{"key": r["key"], "stage": 1, "run": res["run"], "n": r["n"], "t": r["t"], "p": r["p"],
            "mean_gross_bps": r["mean_gross_bps"]} for r in res["results"]]
    files.write(TRIALS, "".join(json.dumps(x, sort_keys=True) + "\n" for x in old + new), "Pattern trials")


# -- report -----------------------------------------------------------------------------------------
def _grp(sym: str) -> str:
    return next((g for g, s in GROUPS.items() if sym in s), "?")


def report(res: dict) -> str:
    R = res["results"]
    cands = [r for r in R if r["candidate"]]
    L = [f"# Chart-only pattern scan (stage 1), run {res['run']}", "",
         f"Design years only: {res['design_years']}. The vault (2025 onward) was not read.",
         f"Tests in this run: {res['tests_this_run']}; tests counted for the luck check: {res['tests_counted']}.",
         "Returns are per trade in basis points, no stops, entered at the open of the bar after the "
         "signal and closed at 15:55 unless the rule says otherwise; spread is taken off. Brooks full-form "
         "tests (ids with f_) use his stop entry, stop and 2x target, and count each day's trades as one result.", ""]
    if res.get("ordinary_only"):
        fs = res.get("flagged_sessions") or {}
        L += ["**Ordinary sessions only** (Nil, Dec 14): big-news sessions (news-shock windows, SPY price shocks "
              "known by the open, big report days for the ETF's largest holdings; rule in "
              "src/trading_agent/research/ordinary.py, written before any results) are left out. Sessions left out: "
              + ", ".join(f"{k} {v}" for k, v in sorted(fs.items())) + ".", ""]
    L += ["## Verdict", ""]
    if cands:
        L.append(f"{len(cands)} test(s) met every rule and go on to become strategies for the lab ladder:")
        L.append("")
        L += ["| Test | ETF | Way | Trades | Net bps/trade | t | q | Halves (t) | Years same way |",
              "|---|---|---|---|---|---|---|---|---|"]
        for r in sorted(cands, key=lambda r: -abs(r["t"])):
            L.append(f"| {r['variant']} | {r['symbol']} | {r['direction']} | {r['n']} | {r['net_bps']:.1f} | "
                     f"{r['t']:.2f} | {r['q']:.3f} | {r['half1']['t']:.1f} / {r['half2']['t']:.1f} | {r['years_agree']} |")
    else:
        L.append("**No test met every rule.** Nothing here is ready to become a strategy on this evidence.")
    L.append("")
    # by timeframe
    L += ["## By timeframe", "", "| Bars | Tests | q under 0.05 | Candidates | Best (t) |", "|---|---|---|---|---|"]
    for tf in ("5", "15", "60", "other"):
        sub = [r for r in R if (r["hypothesis"].endswith("_" + tf) if tf != "other"
                                else not any(r["hypothesis"].endswith(x) for x in ("_5", "_15", "_60")))]
        if not sub:
            continue
        best = max(sub, key=lambda r: abs(r["t"]))
        L.append(f"| {tf} min | {len(sub)} | {sum(1 for r in sub if r['q'] <= MAX_Q)} | "
                 f"{sum(1 for r in sub if r['candidate'])} | {best['variant']} {best['symbol']} ({best['t']:.2f}) |")
    L.append("")
    L += ["## Strongest 25 results (candidate or not)", "",
          "| Test | ETF | Way | Trades | Gross bps | Net bps | t | q | Halves (t) | Years | Why not |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(R, key=lambda r: -abs(r["t"]))[:25]:
        L.append(f"| {r['variant']} | {r['symbol']} | {r['direction']} | {r['n']} | {r['mean_gross_bps']:.1f} | "
                 f"{r['net_bps']:.1f} | {r['t']:.2f} | {r['q']:.3f} | {r['half1']['t']:.1f} / {r['half2']['t']:.1f} | "
                 f"{r['years_agree']} | {'; '.join(r['reasons']) or 'candidate'} |")
    L.append("")
    L += ["## The rules tested", ""]
    seen = set()
    for r in R:
        if r["hypothesis"] in seen:
            continue
        seen.add(r["hypothesis"])
        extra = " Also run with FOMC, CPI and jobs days skipped (-nomacro)." if not r["hypothesis"].startswith(("B", "I", "N", "O", "Q", "S")) else ""
        L.append(f"- **{r['hypothesis']}**: {r['words']} ({r['source']}).{extra}")
    L.append("")
    L += ["## Event tags available", ""]
    for k, v in res["event_sources"].items():
        L.append(f"- {k}: {v}")
    L.append("- Counts by tag (design years): " + ", ".join(f"{k} {v}" for k, v in res["event_counts"].items()))
    L.append("")
    return "\n".join(L) + "\n"
