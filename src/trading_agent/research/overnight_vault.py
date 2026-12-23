"""The one run of the overnight hold on the locked years (2025-01-02 to 2026-12-21).

Plan fixed before the run: knowledge-base/research/patterns/vault-plan-overnight-hold.md. Judged: MAIN, selling at the
open ($5,000 a fund, SPY, QQQ, IWM). Beside it, not judged: CR1, CR2 and NOSELL (never sell at the open). Started
through the vault workflow with leads "ONH|SPY,ONH|QQQ,ONH|IWM"; logged as started before any result, refused after.
"""

from __future__ import annotations

from ..clock import session_day
from . import crash_hold_test as ch
from . import fresh_list1_test as fl
from . import overnight_sizing_test as ons
from . import qqq_pair_vault as qv
from . import swing_trend_test as sw
from .vault import VaultLocked, log_runs, read_log

LEAD = "ONH|SPY+QQQ+IWM"
START, END = "2025-01-02", "2026-12-21"
LOOKBACK_FROM = "2023-01-01"
DESIGN = {"sharpe": 1.35, "worst_drop": -1424.0}
VERSIONS = ["base", "CR1", "CR2", "NOSELL"]
NAMES = {"base": "MAIN sell at the open (judged)", "CR1": "Hold to 15:55 after a bad night",
         "CR2": "Wait for half the fall back, with a stop", "NOSELL": "Never sell at the open (out at 15:55)"}


def _block(tr, days, years, pair_dl) -> dict:
    dl = fl.daily_list(tr, days)
    n = ons.nights(tr)
    alone = ons.series_stats(dl, days, years)
    mix = ons.series_stats([a + b for a, b in zip(dl, pair_dl)], days, years)
    return {"alone": alone, "mix": mix, "trades": len(tr),
            "worst_nights": [(d, round(v, 2)) for d, v in sorted(n.items(), key=lambda kv: kv[1])[:5]],
            "nights_over_1pct": sum(1 for v in n.values() if v < -0.01 * ons.EQUITY)}


def evaluate(bars, base: dict, start: str, end: str) -> dict:
    bars = [b for b in bars if b.symbol in ch.SYMS and session_day(b.ts) <= end]
    ser = fl._ser(bars)
    days = sorted({r["day"] for rows in ser.values() for r in rows if r["day"] >= start})
    years = sorted({d[:4] for d in days})
    pdd = ons.pair_daily([b for b in bars if b.symbol == "QQQ"], base, days)
    pair_dl = [pdd[k] for k in days]
    out = {"window": [days[0], days[-1]] if days else [start, end], "sessions": len(days), "years": years,
           "pair": ons.series_stats(pair_dl, days, years), "spy": qv._spy(bars, days), "design": DESIGN, "versions": {}}
    for v in VERSIONS:
        tr = [t for t in ch.trades(ser, v) if t["day"] >= start and t["exit_day"] <= end]
        out["versions"][v] = _block(tr, days, years, pair_dl)
    m = out["versions"]["base"]
    a = m["alone"]
    if a["net"] <= 0 or m["nights_over_1pct"] > 0 or a["hit_10pct"]:
        verdict = "failed"
    elif a["sharpe"] >= DESIGN["sharpe"] / 2 and a["worst_drop"] >= 1.5 * DESIGN["worst_drop"]:
        verdict = "held up"
    else:
        verdict = "unclear"
    out["verdict"] = verdict
    return out


def run(bars, files, base: dict) -> dict:
    if any(r.get("candidate") == LEAD and r.get("status") == "result" for r in read_log(files)):
        raise VaultLocked(f"{LEAD} already had its one vault run")
    log_runs(files, [{"candidate": LEAD, "status": "started"}])
    res = evaluate(bars, base, START, END)
    a = res["versions"]["base"]["alone"]
    log_runs(files, [{"candidate": LEAD, "status": "result", "verdict": res["verdict"],
                      "trades": res["versions"]["base"]["trades"], "net_usd": a["net"], "passed": res["verdict"] == "held up"}])
    return res


def report(r: dict, stamp: str, title: str = "Overnight hold: the one run on the locked years") -> str:
    u = sw._usd
    L = [f"# {title} ({stamp})", "",
         f"Sessions {r['window'][0]} to {r['window'][1]} ({r['sessions']}). Plan fixed before the run: "
         "knowledge-base/research/patterns/vault-plan-overnight-hold.md. $5,000 a fund in SPY, QQQ and IWM, spread and "
         "fees. This is owning the market overnight (it failed the random-entry check on 2016-2024). Nothing live changes.", "",
         f"## Verdict for MAIN (sell at the open): {r['verdict'].upper()}", "",
         f"Design years for comparison: Sharpe {r['design']['sharpe']:.2f}, worst drop {u(r['design']['worst_drop'])}.", "",
         "| Version | Net | $ a year | Worst drop | Sharpe | Nights over 1% | 10% stop | With the pair: net | Worst drop | Days over 1% |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for v, x in r["versions"].items():
        a, m = x["alone"], x["mix"]
        L.append(f"| {NAMES[v]} | {u(a['net'])} | {u(a['per_year'])} | {u(a['worst_drop'])} | {a['sharpe']:.2f} | "
                 f"{x['nights_over_1pct']} | {a['hit_10pct'] or 'never'} | {u(m['net'])} | {u(m['worst_drop'])} | {m['days_over_1pct']} |")
    p = r["pair"]
    L += ["", f"QQQ pair alone (live version): {u(p['net'])}, worst drop {u(p['worst_drop'])}.",
          f"SPY bought and held with $100,000, same days: {u(r['spy'].get('net', 0))}, worst drop {u(r['spy'].get('worst_drop', 0))}.", "",
          "| Year | " + " | ".join(NAMES[v] for v in r["versions"]) + " | SPY held |", "|---|" + "---|" * (len(r["versions"]) + 1)]
    for y in r["years"]:
        L.append(f"| {y} | " + " | ".join(u(x["alone"]["by_year"].get(y, 0)) for x in r["versions"].values())
                 + f" | {u(r['spy'].get('by_year', {}).get(y, 0))} |")
    L += ["", "Five worst nights:"]
    for v, x in r["versions"].items():
        L.append(f"- {NAMES[v]}: " + ", ".join(f"{d} {u(n)}" for d, n in x["worst_nights"]))
    return "\n".join(L) + "\n"


BREAKDOWN_LEAD = "ONHB|SPY+QQQ+IWM"


def breakdown(bars, files) -> dict:
    """Weekend and holiday holds against single nights for MAIN on the locked years: the same trades as the one run,
    broken out for reporting. No new version and nothing chosen; logged as a reporting replay."""
    from . import sizes_stops_test as ss
    if not any(r.get("candidate") == LEAD and r.get("status") == "result" for r in read_log(files)):
        raise VaultLocked("the breakdown only reports trades of a run already made")
    log_runs(files, [{"candidate": BREAKDOWN_LEAD, "status": "reporting replay of " + LEAD + " MAIN (same trades)"}])
    bars = [b for b in bars if b.symbol in ch.SYMS and session_day(b.ts) <= END]
    ser = fl._ser(bars)
    tr = [t for t in ch.trades(ser, "base") if t["day"] >= START and t["exit_day"] <= END]
    return {"window": [START, END], "trades": len(tr), "net": round(sum(t["net"] for t in tr), 2),
            "weekends": ss.weekends(tr)}
