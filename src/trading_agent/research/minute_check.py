"""1-minute re-check of short-hold leads (Dec 14).

The climax-range fade (Q60) holds 3-4 minutes, so on 5-minute bars the order of fill, stop and target
inside one bar decides much of the result. This replays the same signals minute by minute on the days
that have 1-minute bars and compares the two engines. It is a re-check of trials already counted,
not a new trial: same rule, same signals, finer prices."""
from __future__ import annotations

from collections import defaultdict

from . import brooks_more as bm
from .hypotheses import variants
from .ladder import _trades


def _stats(tr) -> dict:
    n = len(tr)
    if not n:
        return {"n": 0, "net_bps": 0.0, "win": 0.0, "years": {}}
    yrs = defaultdict(float)
    for day, _, _, _, b in tr:
        yrs[str(day)[:4]] += b
    return {"n": n, "net_bps": sum(t[4] for t in tr) / n, "win": sum(1 for t in tr if t[4] > 0) / n,
            "years": dict(sorted(yrs.items()))}


def compare(by_sym: dict, leads: list[str]) -> list[dict]:
    """leads like 'Q60f_5|SPY'. Only days with 1-minute bars are used, for both engines."""
    hyps = {vid: h for vid, h, _ in variants()}
    out = []
    for lead in leads:
        vid, sym = lead.split("|")[:2]
        h = hyps[vid]
        days = [d for d in by_sym.get(sym, []) if d._tf.get("m1")]
        bm.MINUTE["on"] = False
        five = _trades(days, h)
        bm.MINUTE["on"] = True
        try:
            one = _trades(days, h)
        finally:
            bm.MINUTE["on"] = False
        out.append({"lead": lead, "days": len(days), "all_days": len(by_sym.get(sym, [])),
                    "five": _stats(five), "one": _stats(one)})
    return out


def report(rows: list[dict], stamp: str) -> str:
    L = [f"# 1-minute re-check of short-hold leads ({stamp})", "",
         "Same signals as the 5-minute tests, replayed minute by minute on design years 2016-2024 "
         "(vault untouched). In the fill minute only the stop is checked, and a minute that touches "
         "both stop and target counts as the stop. Costs as in the lab. Not a new trial.", "",
         "| Lead | Days with 1-min bars | 5-min: trades, net bps, win | 1-min: trades, net bps, win | "
         "1-min years up |", "|---|---|---|---|---|"]
    for r in rows:
        f, o = r["five"], r["one"]
        up = sum(1 for v in o["years"].values() if v > 0)
        L.append(f"| {r['lead']} | {r['days']} of {r['all_days']} | {f['n']}, {f['net_bps']:.1f}, "
                 f"{100 * f['win']:.0f}% | {o['n']}, {o['net_bps']:.1f}, {100 * o['win']:.0f}% | "
                 f"{up}/{len(o['years'])} |")
    L += ["", "## By year, 1-minute engine (net bps summed)", ""]
    for r in rows:
        L.append(f"- {r['lead']}: " + ", ".join(f"{y} {v:+.0f}" for y, v in r["one"]["years"].items()))
    return "\n".join(L) + "\n"
