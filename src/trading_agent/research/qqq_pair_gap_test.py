"""Why the live QQQ pair makes less than the tested one: the gap split into its causes (design years only).

Not a trial and not a new rule. The live strategy (strategies/qqq_pair.py) through the engine with the signed
settings, with one live feature taken out at a time and all taken out together, next to the pair as tested
(research/qqq_pair_test.py) with and without a real stop on the Brooks part. Live features: Nil's quiet-market
(sit-out) rule, the release blackout, the cost check, the fill buffer in sizing; the real Brooks stop is measured on
the research side (the engine always needs a stop). Run with ``research cand --rules qqq_pair_gap``.
"""

from __future__ import annotations

import contextlib
import copy

from ..clock import session_day
from . import qqq_pair_replay_test as rp
from . import qqq_pair_test as qp
from . import swing_trend_test as sw
from . import trend_test as tt  # noqa: F401  (the cand action reads tt.TRIALS_FILE)
from .days import build_days
from .vault import assert_design

FILE_PREFIX = "qqq-pair-gap"
FEATURES = ("quiet_market", "blackout", "cost_check", "fill_buffer")
NAMES = {"quiet_market": "Quiet-market rule", "blackout": "Release blackout", "cost_check": "Cost check",
         "fill_buffer": "Fill buffer in sizing"}


@contextlib.contextmanager
def without(off: tuple[str, ...]):
    """Take live features out of the engine for one run (nothing is written; settings untouched)."""
    import trading_agent.engine as E
    import trading_agent.sizing as S
    saved = (E.Engine._news_block, E.MAX_COST_SHARE, S.ENTRY_SLIP_ATR, S.ENTRY_SLIP_MIN_USD)
    if "blackout" in off:
        E.Engine._news_block = lambda self, sym, when: None
    if "cost_check" in off:
        E.MAX_COST_SHARE = 99.0
    if "fill_buffer" in off:
        S.ENTRY_SLIP_ATR, S.ENTRY_SLIP_MIN_USD = 0.0, 0.0
    try:
        yield
    finally:
        E.Engine._news_block, E.MAX_COST_SHARE, S.ENTRY_SLIP_ATR, S.ENTRY_SLIP_MIN_USD = saved


def _base(base: dict, off) -> dict:
    if "quiet_market" not in off:
        return base
    b = copy.deepcopy(base)
    for g in b.get("groups", {}).values():
        g.setdefault("sit_out", {})["enabled"] = False
    return b


def _stats(trades, days, key) -> dict:
    daily = dict.fromkeys(days, 0.0)
    for t in trades:
        if t[key] in daily:
            daily[t[key]] += t["net"]
    dl = list(daily.values())
    net = round(sum(dl), 2)
    years = max(1, len({d[:4] for d in days}))
    return {"trades": len(trades), "net": net, "per_year": round(net / years, 2), "worst_drop": sw.drop(dl)}


def live(qbars, base, off=()) -> list[dict]:
    with without(tuple(off)):
        return rp.live_trades(qbars, _base(base, off))


def run(bars, base: dict, files=None) -> dict:
    qbars = [b for b in bars if b.symbol == "QQQ"]
    days = sorted({session_day(b.ts) for b in qbars})
    assert_design(days)
    out = {"years": sorted({d[:4] for d in days}), "live": {}, "research": {}}
    out["live"]["all live features (as live trades)"] = _stats(live(qbars, base), days, "day")
    for f in FEATURES:
        out["live"][f"without {NAMES[f].lower()}"] = _stats(live(qbars, base, (f,)), days, "day")
    out["live"]["without all four"] = _stats(live(qbars, base, FEATURES), days, "day")
    days_by_sym = build_days(qbars)
    idx = {(d.symbol, d.day): d for ds in days_by_sym.values() for d in ds}
    nb, bh = qp._entries(qbars, base, days_by_sym)
    pair, _ = qp.combine(nb, bh, idx)
    out["research"]["as tested (Brooks part with no stop)"] = _stats(pair, days, "exit_day")
    saved = qp.BH_EXIT
    qp.BH_EXIT = (1.0, None, False, None)
    try:
        pair_s, _ = qp.combine(nb, bh, idx)
    finally:
        qp.BH_EXIT = saved
    out["research"]["as tested, with the real Brooks stop"] = _stats(pair_s, days, "exit_day")
    return out


def trial_lines(r: dict, stamp: str) -> str:
    return ""


def report(r: dict, stamp: str) -> str:
    u = sw._usd
    L = [f"# QQQ pair: why the live version makes less than the tested one ({stamp})", "",
         f"Design years {r['years'][0]}-{r['years'][-1]} only (2025-2026 not used). Not a trial and not a new rule. "
         "$50 risk a trade. Each live feature is taken out alone, then all four together; the real stop on the Brooks "
         "part is measured on the tested version (the engine always needs a stop).", "",
         "| Version | $ a year | Net | Trades | Worst drop |", "|---|---|---|---|---|"]
    for k, v in list(r["research"].items()) + list(r["live"].items()):
        L.append(f"| {k} | {u(v['per_year'])} | {u(v['net'])} | {v['trades']} | {u(v['worst_drop'])} |")
    return "\n".join(L) + "\n"
