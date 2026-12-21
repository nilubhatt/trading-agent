"""History test of the 50% pullback with a symmetric 1:1 bracket (strategies/half_pullback.py), design years only.

Candidate 4 on the senior expert's ranked list (knowledge-base/sme/ranked.md, Dec 21 2026). The rule, its two
steps, its two versions and the pass rules were written and committed before this test existed:
knowledge-base/strategies/half_pullback/README.md. Nothing here changes them after a result.

Step 1 (measurement, no engine): every order the rule places on SPY, QQQ and IWM, filled as a resting limit;
is the target (leg extreme + 1 cent, traded through) or the stop (leg start - 1 cent) hit first on later
5-minute bars? Brooks says about 60/40; a random walk gives about 50/50. Compared with the same measurement
on the random-walk bars (vol_shock_walk) by a two-proportion z test.

Step 2 (trading test): the live engine (settings v5), risk 0.05% of the account (Nil, Dec 18), fixed stop,
one fresh $100,000 account a year, with the market-order adaptation written in the README. The locked
2025-2026 years are not read.
"""

from __future__ import annotations

import json
import math
import random
import statistics
from datetime import date

from ..clock import session_day
from ..review.ladder import DSR_MIN, PBO_MAX, RANDOM_MIN_BEAT, WF_MIN_WIN, deflated_sharpe, pbo
from ..strategies import half_pullback  # noqa: F401  (registers half_pullback and half_pullback_close)
from ..strategies.half_pullback import LAST_BAR, LegScanner, MB
from . import trend_test as tt
from .chop_test import vol_shock_walk
from .vault import assert_design

FILE_PREFIX = "half-pullback"
SHORTCODE = "HPB"
TITLE = "50% pullback of a trend leg with a symmetric 1:1 bracket"
SYMBOLS = ["SPY", "QQQ", "IWM"]
VERSIONS = {"rule": "half_pullback", "close": "half_pullback_close"}
CONTROL = "close"                # same entries held to 15:55; feeds PBO, can never pass
MIN_TRADES = 300                 # the senior's minimum to judge it at all
MAX_FILLS = 2                    # step 1: at most 2 fills per ETF per day
STEP1_MIN_RATE = 0.55            # step 1: target-first rate must be above this (cost break-even plus margin)
STEP1_MIN_Z = 2.0                # ... and above the random-walk rate with z >= 2.0
FIRST_SLOT, LAST_SLOT_ENTRY, LAST_SLOT = 8, 67, 77   # random entries 10:10-15:05; 15:55 bar is 77
EQUITY = 100_000.0
ACCOUNT = tt._acct(EQUITY)       # risk 0.05% of the account
EXITS = tt.FIXED                 # stop never moves; no breakeven, trail, giveback or lock; no R target


# -- step 1: the 60/40 measurement ----------------------------------------------------------------
def resolve(slots: list, n: int, ev: dict) -> tuple[str, int]:
    """Outcome of a limit filled on bar n: 'target', 'stop' or 'neither' (open at 15:55), and its bar.
    The fill bar can only stop out (a bar above H cancels the order first); a later bar that touches
    both the stop and the target counts as a stop."""
    s, H, L = ev["side"], ev["H_c"], ev["L_c"]
    for i in range(n, LAST_BAR + 1):
        b = slots[i - 1]
        if b is None:
            continue
        m = MB(b, s)
        if m.low <= L - 1:
            return "stop", i
        if i > n and m.high >= H + 2:
            return "target", i
    return "neither", LAST_BAR


def measure(bars) -> dict:
    """Every qualifying order that fills on these bars, and which side of its bracket is hit first."""
    sessions = tt._sessions(bars)
    by_sym: dict[str, list[str]] = {}
    for sym, day in sessions:
        by_sym.setdefault(sym, []).append(day)
    rows, blocked = [], 0
    for sym in sorted(by_sym):
        sc = LegScanner()
        for day in sorted(by_sym[sym]):
            slots = sessions[(sym, day)]
            sc.start_day()
            fills, open_until = 0, 0
            for k, b in enumerate(slots):
                if b is None:
                    continue
                n = k + 1
                for ev in sc.on_bar(b):
                    if fills >= MAX_FILLS or n <= open_until:
                        blocked += 1            # one open position per ETF, 2 fills a day: order used up
                        continue
                    fills += 1
                    outcome, end = resolve(slots, n, ev)
                    open_until = end
                    rows.append({"sym": sym, "day": day, "side": ev["side"], "bar": n, "outcome": outcome})
    return summarize(rows, blocked)


def summarize(rows: list[dict], blocked: int = 0) -> dict:
    def count(rs):
        t = sum(1 for r in rs if r["outcome"] == "target")
        s = sum(1 for r in rs if r["outcome"] == "stop")
        u = sum(1 for r in rs if r["outcome"] == "neither")
        return {"fills": len(rs), "target": t, "stop": s, "neither": u,
                "rate": round(t / (t + s), 4) if t + s else None}
    out = count(rows)
    out["blocked"] = blocked
    out["by_etf"] = {sym: count([r for r in rows if r["sym"] == sym]) for sym in sorted({r["sym"] for r in rows})}
    out["by_side"] = {("long" if s > 0 else "short"): count([r for r in rows if r["side"] == s]) for s in (1, -1)}
    out["by_year"] = {y: count([r for r in rows if r["day"][:4] == y]) for y in sorted({r["day"][:4] for r in rows})}
    return out


def two_prop_z(x1: int, n1: int, x2: int, n2: int) -> float | None:
    if n1 <= 0 or n2 <= 0:
        return None
    p = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    return None if se == 0 else (x1 / n1 - x2 / n2) / se


def step1(bars, rw_bars) -> dict:
    real, rw = measure(bars), measure(rw_bars)
    n1, n2 = real["target"] + real["stop"], rw["target"] + rw["stop"]
    z = two_prop_z(real["target"], n1, rw["target"], n2)
    ok = real["rate"] is not None and real["rate"] > STEP1_MIN_RATE and z is not None and z >= STEP1_MIN_Z
    return {"real": real, "random_walk": rw, "z": None if z is None else round(z, 3), "passed": ok}


# -- step 2: the trading test --------------------------------------------------------------------
def random_entries(trades, sessions, runs: int = tt.RANDOM_RUNS, seed: int = 11) -> dict:
    cand = round(sum(t["net"] for t in trades), 2)
    keys = [k for k, s in sessions.items() if all(x is not None for x in s[FIRST_SLOT:LAST_SLOT + 1])]
    if not trades or not keys:
        return {"runs": 0, "beat": None, "candidate_net": cand}
    rng = random.Random(seed)
    nets = []
    for _ in range(runs):
        tot = 0.0
        for t in trades:
            s = sessions[rng.choice(keys)]
            k = rng.randint(FIRST_SLOT, LAST_SLOT_ENTRY)
            px_in = s[k].open
            j = k + t["hold_bars"]
            px_out = s[j].open if j <= LAST_SLOT else s[LAST_SLOT].close
            shares = t["qty"] * t["entry_price"] / px_in
            tot += rng.choice((1, -1)) * (px_out - px_in) * shares - (t["gross"] - t["net"])
        nets.append(tot)
    return {"runs": len(nets), "beat": round(sum(1 for n in nets if n < cand) / len(nets), 3),
            "candidate_net": cand, "random_median": round(statistics.median(nets), 2)}


def facts(trades) -> dict:
    if not trades:
        return {}
    wins = [t["net"] for t in trades if t["net"] > 0]
    losses = [t["net"] for t in trades if t["net"] <= 0]
    costs = [t["gross"] - t["net"] for t in trades]
    risks = [t["risk"] for t in trades if t["risk"]]
    by_sym = {}
    for t in trades:
        by_sym[t["sym"]] = round(by_sym.get(t["sym"], 0.0) + t["net"], 2)
    reasons = {}
    for t in trades:
        r = str(t["exit_reason"]).split(" (")[0]
        reasons[r] = reasons.get(r, 0) + 1
    return {"avg_win": round(statistics.fmean(wins), 2) if wins else 0.0,
            "avg_loss": round(statistics.fmean(losses), 2) if losses else 0.0,
            "avg_cost": round(statistics.fmean(costs), 2),
            "cost_share_of_risk": round(statistics.fmean(costs) / statistics.fmean(risks), 3) if risks else None,
            "by_etf": by_sym, "exit_reasons": reasons}


def judge(trades, days, sessions, n_trials: int, pbo_value: float) -> dict:
    years = sorted({d[:4] for d in days})
    by_year = {y: round(sum(t["net"] for t in trades if t["exit_day"][:4] == y), 2) for y in years}
    up = sum(1 for v in by_year.values() if v > 0)
    net = round(sum(t["net"] for t in trades), 2)
    rnd = random_entries(trades, sessions)
    dsr = deflated_sharpe([x / EQUITY for x in tt._daily(trades, days)], n_trials)
    beat_ok = rnd["beat"] is not None and rnd["beat"] >= RANDOM_MIN_BEAT
    checks = {"net": net > 0, "years": bool(years) and up / len(years) >= WF_MIN_WIN,
              "beat_random": beat_ok, "pbo": pbo_value < PBO_MAX, "deflated_sharpe": dsr >= DSR_MIN,
              "min_trades": len(trades) >= MIN_TRADES}
    wins = sum(1 for t in trades if t["net"] > 0)
    return {"net": net, "trades": len(trades), "win_rate": round(wins / len(trades), 3) if trades else 0.0,
            "avg_trade": round(net / len(trades), 2) if trades else 0.0, "by_year": by_year,
            "years_up": f"{up}/{len(years)}", "random": rnd, "deflated_sharpe": round(dsr, 3),
            "checks": checks, "desk_bar": net > 0 and beat_ok, "facts": facts(trades)}


def run(bars, base: dict, files=None, rw_days: int = 750) -> dict:
    bars = [b for b in bars if b.symbol in SYMBOLS]
    days = sorted({session_day(b.ts) for b in bars})
    assert_design(days)
    sessions = tt._sessions(bars)
    rw_bars = vol_shock_walk(SYMBOLS, date(2001, 1, 2), rw_days)
    s1 = step1(bars, rw_bars)
    res = {v: tt.run_version(bars, base, s, EXITS, account=ACCOUNT) for v, s in VERSIONS.items()}
    n_trials = tt._n_trials(files) + len(VERSIONS)
    p = pbo([tt._daily(res[v], days) for v in VERSIONS])
    verdict = {v: judge(res[v], days, sessions, n_trials, p) for v in VERSIONS}
    rw_sessions = tt._sessions(rw_bars)
    gate = {}
    for v, s in VERSIONS.items():
        t = tt.run_version(rw_bars, base, s, EXITS, account=ACCOUNT)
        rr = random_entries(t, rw_sessions)
        gate[v] = {"trades": len(t), "net": round(sum(x["net"] for x in t), 2), "random": rr,
                   "ok": not (rr["beat"] is not None and rr["beat"] >= RANDOM_MIN_BEAT)}
        verdict[v]["checks"]["random_walk_gate"] = gate[v]["ok"]
        verdict[v]["checks"]["step1"] = s1["passed"]
        verdict[v]["passed"] = v != CONTROL and all(verdict[v]["checks"].values())
    return {"years": sorted({d[:4] for d in days}), "pbo": round(p, 3), "n_trials": n_trials,
            "step1": s1, "verdict": verdict, "random_walk": gate, "desk_bar": verdict["rule"]["desk_bar"]}


def trial_lines(r: dict, stamp: str) -> str:
    out = []
    for v, x in r["verdict"].items():
        out.append(json.dumps({"key": f"{SHORTCODE}_{v}|SPY+QQQ+IWM", "run": stamp, "stage": "live-engine",
                               "n": x["trades"], "net_usd": x["net"], "passed": x["passed"],
                               "step1_rate": r["step1"]["real"]["rate"], "step1_passed": r["step1"]["passed"]},
                              sort_keys=True))
    return "\n".join(out) + "\n"


def _usd(x) -> str:
    return f"-${abs(x):,.0f}" if x < 0 else f"${x:,.0f}"


def _pct(x) -> str:
    return "-" if x is None else f"{x:.1%}"


def report(r: dict, stamp: str) -> str:
    v = r["verdict"]
    s1 = r["step1"]
    passed = [k for k in VERSIONS if v[k]["passed"]]
    if not s1["passed"]:
        head = ("FAILED at step 1: the 50% pullback did not win often enough against the random walk "
                f"(needs a target-first rate above {STEP1_MIN_RATE:.0%} and z >= {STEP1_MIN_Z}). Step 2's numbers "
                "are below for the record and cannot pass. The rule stays off and the 50%-pullback idea is closed; no re-tuning.")
    elif passed:
        head = f"PASSED: {', '.join(passed)}."
    else:
        head = "FAILED at step 2: step 1 passed, but the rule version did not pass every trading check. The rule stays off; no re-tuning."
    L = [f"# {TITLE}: history test ({stamp})", "",
         f"SPY, QQQ, IWM, design years {r['years'][0]}-{r['years'][-1]} (2025-2026 locked, not read). Step 1 measures "
         "the resting-limit orders without the engine; step 2 runs the live engine with settings v5, risk 0.05% of the "
         "account ($50 on $100,000), fixed stop, one fresh $100,000 account a year, spread, fees and stop slippage "
         "counted. Rule, steps and pass rules written first: knowledge-base/strategies/half_pullback/README.md. "
         "Candidate 4 on knowledge-base/sme/ranked.md.", "",
         "## Verdict", "", head, "",
         f"desk_bar (rule version net > 0 and beat random >= 95%; the combined desk's joining test, not a pass rule): "
         f"{'yes' if r['desk_bar'] else 'no'}.", "",
         "## Step 1: target first or stop first (Brooks: about 60/40)", "",
         f"Target-first rate on real bars {_pct(s1['real']['rate'])} vs random walk {_pct(s1['random_walk']['rate'])}; "
         f"z = {'-' if s1['z'] is None else s1['z']} (needs a rate above {STEP1_MIN_RATE:.0%} and z >= {STEP1_MIN_Z}). "
         f"Step 1 {'passed' if s1['passed'] else 'FAILED'}.", "",
         "| Bars | Fills | Target first | Stop first | Open at 15:55 | Target-first rate | Orders used up while a position was open or after 2 fills |",
         "|---|---|---|---|---|---|---|"]
    for name, x in (("real", s1["real"]), ("random walk", s1["random_walk"])):
        L.append(f"| {name} | {x['fills']} | {x['target']} | {x['stop']} | {x['neither']} | {_pct(x['rate'])} | {x['blocked']} |")
    L += ["", "| Real bars by | Fills | Target | Stop | Open | Rate |", "|---|---|---|---|---|---|"]
    for group in ("by_etf", "by_side", "by_year"):
        for k, x in s1["real"][group].items():
            L.append(f"| {k} | {x['fills']} | {x['target']} | {x['stop']} | {x['neither']} | {_pct(x['rate'])} |")
    L += ["", "## Step 2: trading test", "",
          f"PBO across the 2 versions: {r['pbo']:.2f} (needs under {PBO_MAX}). Only the rule version can pass; close is "
          f"the control (same entries held to 15:55). Needs at least {MIN_TRADES} trades. Trials counted for deflated "
          f"Sharpe: {r['n_trials']}.", "",
          "| Version | Net | Trades | Win rate | Avg trade | Years up | Beat random | Deflated Sharpe | Random-walk gate | Step 1 | Pass |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in VERSIONS:
        x = v[k]
        b = x["random"]["beat"]
        L.append(f"| {k} | {_usd(x['net'])} | {x['trades']} | {x['win_rate']:.0%} | {_usd(x['avg_trade'])} | {x['years_up']} | "
                 f"{'-' if b is None else f'{b:.0%}'} | {x['deflated_sharpe']:.2f} | "
                 f"{'ok' if x['checks']['random_walk_gate'] else 'FAIL'} | {'ok' if x['checks']['step1'] else 'FAIL'} | "
                 f"{'yes' if x['passed'] else 'no'} |")
    L += ["", "## Net by year", "", "| Year | " + " | ".join(VERSIONS) + " |", "|---|" + "---|" * len(VERSIONS)]
    for y in r["years"]:
        L.append(f"| {y} | " + " | ".join(_usd(v[k]["by_year"].get(y, 0)) for k in VERSIONS) + " |")
    L += ["", "## Facts", "", "| Version | Avg win | Avg loss | Avg cost | Cost / risk | Net by ETF | Exits |", "|---|---|---|---|---|---|---|"]
    for k in VERSIONS:
        f = v[k]["facts"]
        if not f:
            L.append(f"| {k} | - | - | - | - | - | - |")
            continue
        etf = ", ".join(f"{s} {_usd(n)}" for s, n in sorted(f["by_etf"].items()))
        ex = ", ".join(f"{r_} {n}" for r_, n in sorted(f["exit_reasons"].items(), key=lambda z: -z[1]))
        cs = "-" if f["cost_share_of_risk"] is None else f"{f['cost_share_of_risk']:.0%}"
        L.append(f"| {k} | {_usd(f['avg_win'])} | {_usd(f['avg_loss'])} | {_usd(f['avg_cost'])} | {cs} | {etf} | {ex} |")
    L += ["", "## Random-walk gate", "", "| Version | Trades | Net | Beat random | OK |", "|---|---|---|---|---|"]
    for k, g in r["random_walk"].items():
        b = g["random"]["beat"]
        L.append(f"| {k} | {g['trades']} | {_usd(g['net'])} | {'-' if b is None else f'{b:.0%}'} | {'yes' if g['ok'] else 'no'} |")
    return "\n".join(L) + "\n"
