"""The shadow lane for rule rows (decision-loop design, step 5).

- A new row starts as ``shadow``: the live engine evaluates it on every bar and logs what it would
  have done, but it places no orders.
- ``promotion_status`` replays the shadow period on real bars with the row acting live and compares
  it with the current rows. A row is *eligible* after at least 10 sessions and 20 trades, if it did
  no worse than the current rows and stayed inside the band its testing promised. Promotion itself
  is never automatic: it needs Nil to sign the new rule table.
- ``check_live_rows`` watches every live row that carries ``expected`` (mean and spread of its
  per-trade result from testing). A one-sided CUSUM on its live trades fires when results run well
  below that; the row is then pulled back to shadow and the rule table re-signed by the validator.
  Pulling back only ever restricts trading, so it needs no human signature.
"""

from __future__ import annotations

import copy
import json
from datetime import date, timedelta

from . import rulebook
from .backtest.simulator import run_backtest
from .clock import session_day
from .universe import GROUPS, group_of

PROMOTE_MIN_TRADES = 20
PROMOTE_MIN_SESSIONS = 10
CUSUM_K = 0.5   # slack, in standard deviations per trade
CUSUM_H = 4.0   # alarm level, in standard deviations


def cusum(values: list[float], mean: float, sd: float, k: float = CUSUM_K, h: float = CUSUM_H) -> dict:
    s, low, at = 0.0, 0.0, None
    for i, x in enumerate(values):
        s = min(0.0, s + (x - mean) / sd + k)
        if s < low:
            low = s
        if at is None and s < -h:
            at = i
    return {"triggered": at is not None, "at_trade": at, "lowest": round(low, 3), "trades": len(values)}


def promotion_status(rb: dict, params: dict, group: str, row_id: str, bars, since_day: str,
                     warmup_days: int = 30) -> dict:
    syms = list(GROUPS[group])
    start = (date.fromisoformat(since_day) - timedelta(days=warmup_days)).isoformat()
    window = [b for b in bars if b.symbol in syms and session_day(b.ts) >= start]
    variant = rulebook.shadow_variant(rb, group, [row_id])
    base = run_backtest(window, params, symbols=syms, rulebook=rb)
    cand = run_backtest(window, params, symbols=syms, rulebook=variant)

    def after(res):
        return [t for t in res.trades if str(t.entry_ts)[:10] >= since_day]

    bt, ct = after(base), after(cand)
    sessions = len([d for d in cand.daily if d["day"] >= since_day])
    row = next((r for r in rb["groups"][group]["rows"] if r["id"] == row_id), {})
    exp = row.get("expected")
    band = None
    if exp and ct:
        mean = sum(t.net_pnl for t in ct) / len(ct)
        lo = exp["mean"] - 2 * exp["sd"] / len(ct) ** 0.5
        band = {"live_mean": round(mean, 2), "lowest_expected": round(lo, 2), "inside": mean >= lo}
    cnet, bnet = round(sum(t.net_pnl for t in ct), 2), round(sum(t.net_pnl for t in bt), 2)
    eligible = (sessions >= PROMOTE_MIN_SESSIONS and len(ct) >= PROMOTE_MIN_TRADES and cnet >= bnet
                and (band is None or band["inside"]))
    return {"group": group, "row": row_id, "since": since_day, "sessions": sessions, "trades": len(ct),
            "row_net": cnet, "current_net": bnet, "band": band, "eligible": eligible,
            "note": ("eligible to go live; it needs your signature on the new rule table (never automatic)"
                     if eligible else
                     f"keeps running in shadow (needs {PROMOTE_MIN_SESSIONS}+ sessions, {PROMOTE_MIN_TRADES}+ "
                     "trades, no worse than the current rows); going live needs your signature")}


def _live_trades(files, group: str, since: str) -> list[float]:
    out = []
    for name in sorted(files.list("data/trades")):
        day = name.rsplit("/", 1)[-1].removesuffix(".json")
        if day < since:
            continue
        for t in json.loads(files.read(f"data/trades/{day}.json") or "[]"):
            if group_of(t["symbol"]) == group:
                out.append(float(t["net_pnl"]))
    return out


def check_live_rows(files, params: dict, day: str) -> list[dict]:
    rb, note = rulebook.read_verified(files, params)
    if note.startswith("ALERT"):
        return []
    new = copy.deepcopy(rb)
    demoted = []
    for g, body in new["groups"].items():
        for row in body["rows"]:
            exp = row.get("expected")
            if row.get("status") != "paper" or not exp or not row.get("promoted"):
                continue
            c = cusum(_live_trades(files, g, row["promoted"]), exp["mean"], exp["sd"])
            if c["triggered"]:
                row["status"], row["demoted"] = "shadow", day
                demoted.append({"group": g, "row": row["id"], **c})
    if demoted:
        new["version"] = rb["version"] + 1
        rulebook.write_signed(files, new, params, "validator (auto pull-back)",
                              "Pulled back to shadow: " + ", ".join(f"{d['group']}.{d['row']}" for d in demoted))
    return demoted
