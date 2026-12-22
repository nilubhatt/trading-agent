"""Replay check for the live qqq_pair strategy: does the live code give the test's entries?

Not a new test of the rule (no trial is logged, nothing is judged). It runs the QQQ pair's research entries
(research/qqq_pair_test.py: NB via the engine, BH from the Brooks scan, combined one position at a time) and
the live strategy (strategies/qqq_pair.py) through the backtest engine on the same 5-minute bars, and
compares the entries trade by trade: day, entry bar, side and part. Design years only (2025-2026 locked).
Run with ``research cand --rules qqq_pair_replay``.
"""

from __future__ import annotations

from ..clock import session_day
from . import exits_round_test as xr
from . import qqq_pair_test as qp
from . import trend_test as tt
from .days import build_days
from .vault import assert_design

FILE_PREFIX = "qqq-pair-replay"
SYM = "QQQ"


def live_trades(bars, base: dict) -> list[dict]:
    from . import early_extreme_test as et
    acct = {**et.ACCOUNT, "risk_per_trade_usd": 100}   # live: $100 budget x risk_mult 0.5 = $50, as tested
    out = []
    for t in tt.run_version(bars, base, "qqq_pair", et.EXITS, account=acct, symbols=[SYM]):
        out.append({"day": t["day"], "slot": xr._slot(t["entry_ts"]), "side": t["side"], "net": t["net"],
                    "risk": t["risk"], "exit": t["exit_reason"], "hold": t["hold_bars"]})
    return out


def research_trades(bars, base: dict) -> list[dict]:
    days_by_sym = build_days(bars)
    idx = {(d.symbol, d.day): d for ds in days_by_sym.values() for d in ds}
    nb, bh = qp._entries(bars, base, days_by_sym)
    pair, _ = qp.combine(nb, bh, idx)
    return [{"day": t["exit_day"], "slot": t["slot"], "side": t["side"], "part": t["part"], "net": t["net"]} for t in pair]


def _compare(live: list[dict], res: list[dict]) -> dict:
    key = lambda t: (t["day"], t["slot"], t["side"])  # noqa: E731
    lk, rk = {key(t): t for t in live}, {key(t): t for t in res}
    both = sorted(set(lk) & set(rk))
    only_res, only_live = sorted(set(rk) - set(lk)), sorted(set(lk) - set(rk))
    by_part, miss_part = {}, {}
    for k in both:
        by_part[rk[k]["part"]] = by_part.get(rk[k]["part"], 0) + 1
    for k in only_res:
        miss_part[rk[k]["part"]] = miss_part.get(rk[k]["part"], 0) + 1
    same_days = sorted({k[0] for k in both})
    return {"live_trades": len(live), "matched": len(both), "matched_by_part": by_part,
            "test_only": len(only_res), "test_only_by_part": miss_part, "live_only": len(only_live),
            "match_share": round(len(both) / len(rk), 3) if rk else None,
            "examples_test_only": [list(k) + [rk[k]["part"]] for k in only_res[:12]],
            "examples_live_only": [list(k) for k in only_live[:12]],
            "sample_matched_days": same_days[:: max(1, len(same_days) // 10)][:10],
            "live_net": round(sum(t["net"] for t in live), 2), "live_exits": _count(t["exit"] for t in live)}


def run(bars, base: dict, files=None) -> dict:
    import copy
    bars = [b for b in bars if b.symbol == SYM]
    days = sorted({session_day(b.ts) for b in bars})
    assert_design(days)
    res = research_trades(bars, base)
    live = live_trades(bars, base)
    quiet_off = copy.deepcopy(base)   # the test's BH entries never saw the sit-out (quiet market) filter
    for g in quiet_off.get("groups", {}).values():
        g.setdefault("sit_out", {})["enabled"] = False
    live_free = live_trades(bars, quiet_off)
    years = sorted({d[:4] for d in days})
    net = lambda ts, y: round(sum(t["net"] for t in ts if t["day"][:4] == y), 2)  # noqa: E731
    return {"years": years, "test_trades": len(res), "test_net": round(sum(t["net"] for t in res), 2),
            "as_signed": _compare(live, res), "quiet_filter_off": _compare(live_free, res),
            "per_year": {y: {"live": net(live, y), "live_quiet_off": net(live_free, y), "test": net(res, y)}
                         for y in years}}


def _count(xs) -> dict:
    out: dict = {}
    for x in xs:
        k = str(x).split(" (")[0]
        out[k] = out.get(k, 0) + 1
    return out


def trial_lines(r: dict, stamp: str) -> str:
    return ""   # a replay of a rule already counted, not a new trial


def report(r: dict, stamp: str) -> str:
    u = xr._usd

    def part(name, c):
        share = "-" if c["match_share"] is None else format(c["match_share"], ".1%")
        return [f"## {name}", "",
                f"- Live-code trades: {c['live_trades']}. Same day, entry bar and side as the test: {c['matched']} "
                f"({share} of the test's), by part {c['matched_by_part']}.",
                f"- In the test only: {c['test_only']} (by part {c['test_only_by_part']}); in the live code only: {c['live_only']}.",
                f"- Net: {u(c['live_net'])}. Exits: {c['live_exits']}.",
                "- Test only, examples (day, bar, side, part): " + "; ".join(str(x) for x in c["examples_test_only"]),
                "- Live only, examples (day, bar, side): " + "; ".join(str(x) for x in c["examples_live_only"]),
                "- Matched days, sample: " + ", ".join(c["sample_matched_days"]), ""]

    L = [f"# QQQ pair: live code vs the test ({stamp})", "",
         "Not a new test and not a trial: the QQQ pair's entries from the research test and from the live strategy "
         "(strategies/qqq_pair.py) through the backtest engine, on the same QQQ 5-minute bars, design years only. "
         "Each backtest year starts fresh, as in the test. The live code holds BH trades with a real stop at the "
         "signal bar; the test held them with no stop.", "",
         f"Test: {r['test_trades']} trades, net {u(r['test_net'])}.", ""]
    L += part("Live code with the signed settings (sit-out filter on)", r["as_signed"])
    L += part("Live code with the sit-out filter off (as the test's BH entries were)", r["quiet_filter_off"])
    L += ["| Year | Live, signed settings | Live, sit-out off | Test |", "|---|---|---|---|"]
    for y, v in r["per_year"].items():
        L.append(f"| {y} | {u(v['live'])} | {u(v['live_quiet_off'])} | {u(v['test'])} |")
    return "\n".join(L) + "\n"
