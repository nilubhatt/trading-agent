"""The discipline auditor: plain-code checks for the trading habits that hurt traders.

Built from Nil's request after the trading-psychology video (knowledge-base/research/
2026-12-13-nav-trading-psychology-video.md). No AI runs here.

What it can and cannot do
-------------------------
* It **reports** on the day (checks 1 to 4 and 7) in the journal, the review packet and the
  evening email.
* It can **hold back** a strategy change the review agents proposed (checks 5 and 6). A held
  change is not tested and not applied tonight. It can never accept a change, never edit the
  settings and never touch the hard-coded risk gate or guardrails ($100 risk per trade, 1% daily
  stop, 10% drawdown halt). The validator stays in charge and calls ``gate`` as one more check.

The seven checks
----------------
1. Revenge sizing: risk per trade or trades per day rising in the sessions after a losing day.
2. Overtrading after a strong morning: how many afternoon trades followed a strong morning and
   how they did.
3. Spike entries: entries taken on a minute bar far bigger than normal, tracked separately.
4. Cutting winners: how far price kept going our way after each winning exit.
5. Recency bias (hold): a change needs enough live trades and sessions behind it, a cooldown
   since the last change in its scope, and evidence beyond the latest day.
6. Rule drift (hold): a change that would make three changes in a row pushing one setting the
   same way, or move it more than half its allowed range from where it stood.
7. Manual overrides: every manual action Nil takes (pause, resume, signed settings, halt reset,
   anything done by hand at the broker) is logged, and the day is replayed without it to compare.

Files
-----
data/overrides/<day>.jsonl      one line per manual action (``log_override``)
control/pause.json              the manual pause switch the live runner reads
review/discipline/<day>.json    the day's audit (``audit_day``)
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from statistics import median

from .. import params as params_mod
from ..backtest import data
from ..clock import ET
from ..universe import GROUPS

# ---- thresholds (documented in knowledge-base/discipline/README.md) ---------------------------
HISTORY_SESSIONS = 20          # sessions of history the day checks look back over
BASELINE_MIN_SESSIONS = 3      # fewer than this and a check says "not enough history yet"
REVENGE_LOOKBACK = 3           # a losing day in the last 3 sessions arms check 1
REVENGE_RISK_UP = 1.25         # risk per trade 25% above its baseline
REVENGE_COUNT_UP = 1.5         # trades per day 50% above its baseline (and at least 2 more)
STRONG_MORNING_USD = 200.0     # morning net (entries before noon ET) at or above this is "strong"
MORNING_END_HOUR = 12
SPIKE_RANGE_MULT = 3.0         # entry bar range at least 3x the median of the prior bars
SPIKE_LOOKBACK_BARS = 30
MIN_LIVE_TRADES = 20           # check 5: live trades in the change's scope
MIN_SESSIONS_SINCE_CHANGE = 5  # check 5: cooldown per scope
DRIFT_RUN = 3                  # check 6: this many same-direction changes in a row is drift
DRIFT_RANGE_FRACTION = 0.5     # check 6: cumulative move limit, as a share of the allowed range
DRIFT_LOOKBACK_SESSIONS = 20

OVERRIDE_KINDS = ("pause", "resume", "sign-params", "sign-rulebook", "reset-halt", "manual-trade", "manual-close", "note")
PAUSE_PATH = "control/pause.json"


# ---- small helpers -------------------------------------------------------------------------------

def _ts(s: str) -> datetime:
    t = datetime.fromisoformat(s)
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def _trade_days(files, day: str) -> list[str]:
    return sorted(p.split("/")[-1][:-5] for p in files.list("data/trades")
                  if p.endswith(".json") and p.split("/")[-1][:-5] <= day)


def _trades(files, d: str) -> list[dict]:
    return json.loads(files.read(f"data/trades/{d}.json") or "[]")


def _minute_bars(files, d: str):
    by_sym: dict[str, list] = {}
    for b in data.csv_to_bars(files.read(f"data/bars/1min/{d}.csv") or ""):
        by_sym.setdefault(b.symbol, []).append(b)
    for v in by_sym.values():
        v.sort(key=lambda b: b.ts)
    return by_sym


def _net(trades: list[dict]) -> float:
    return round(sum(t["net_pnl"] for t in trades), 2)


def _avg_risk(trades: list[dict]) -> float | None:
    r = [t.get("initial_risk_usd") or 0.0 for t in trades]
    return round(sum(r) / len(r), 2) if r else None


def _is_morning(t: dict) -> bool:
    return _ts(t["entry_ts"]).astimezone(ET).hour < MORNING_END_HOUR


# ---- manual overrides (check 7) ----------------------------------------------------------------

def log_override(files, kind: str, who: str, note: str = "", details: dict | None = None,
                 now: datetime | None = None) -> dict:
    """Record one manual action. Called by the human-only commands and by ``override note``."""
    if kind not in OVERRIDE_KINDS:
        raise ValueError(f"unknown override kind '{kind}' (one of {', '.join(OVERRIDE_KINDS)})")
    now = now or datetime.now(timezone.utc)
    day = now.astimezone(ET).date().isoformat()
    rec = {"ts": now.isoformat(), "day": day, "kind": kind, "who": who, "note": note, "details": details or {}}
    files.append(f"data/overrides/{day}.jsonl", json.dumps(rec, default=str) + "\n", f"Override {kind} by {who}")
    return rec


def overrides(files, day: str) -> list[dict]:
    out = []
    for line in (files.read(f"data/overrides/{day}.jsonl") or "").splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return out


def set_pause(files, paused: bool, who: str, reason: str = "", now: datetime | None = None) -> dict:
    """Manual pause: the runner opens no new trades while paused (exits and stops still run)."""
    now = now or datetime.now(timezone.utc)
    state = {"paused": paused, "who": who, "reason": reason, "since": now.isoformat()}
    files.write(PAUSE_PATH, json.dumps(state, indent=1) + "\n", f"{'Pause' if paused else 'Resume'} by {who}")
    log_override(files, "pause" if paused else "resume", who, reason, now=now)
    return state


def pause_state(files) -> dict | None:
    """The active pause, or None. A broken or missing file counts as not paused."""
    try:
        state = json.loads(files.read(PAUSE_PATH) or "null")
    except (json.JSONDecodeError, TypeError):
        return None
    return state if isinstance(state, dict) and state.get("paused") else None


def _override_check(files, day: str, trades: list[dict], params: dict | None) -> dict:
    recs = overrides(files, day)
    out: dict = {"count": len(recs), "actions": recs}
    if not recs:
        return out
    actual = _net(trades)
    out["actual_net"] = actual
    raw = files.read(f"data/bars/1min/{day}.csv")
    if raw and params is not None:
        from ..backtest.metrics import summarize
        from ..backtest.simulator import run_backtest
        bars = data.resample(data.csv_to_bars(raw), 5)
        replay = summarize(run_backtest(bars, params))
        out["system_replay_net"] = replay["net_pnl"]
        out["system_replay_trades"] = replay["trades"]
        out["difference"] = round(actual - replay["net_pnl"], 2)
        out["note"] = ("Replay of today's bars with tonight's settings and no manual action. Backtest fills "
                       "are an estimate, so treat small differences as noise.")
    else:
        out["note"] = "No bars saved for the day, so there is no replay to compare with."
    return out


# ---- day checks 1 to 4 --------------------------------------------------------------------------

def _revenge_check(files, day: str, days: list[str]) -> dict:
    hist = [d for d in days if d < day][-HISTORY_SESSIONS:]
    today = _trades(files, day)
    out: dict = {"flag": False, "trades_today": len(today), "risk_per_trade_today": _avg_risk(today)}
    if len(hist) < BASELINE_MIN_SESSIONS:
        out["status"] = f"not enough history yet ({len(hist)} of {BASELINE_MIN_SESSIONS} sessions)"
        return out
    recent_losing = [d for d in hist[-REVENGE_LOOKBACK:] if _net(_trades(files, d)) < 0]
    base_days = [d for d in hist if d not in recent_losing]
    if len(base_days) < BASELINE_MIN_SESSIONS:
        base_days = hist
    counts = [len(_trades(files, d)) for d in base_days]
    risks = [r for r in (_avg_risk(_trades(files, d)) for d in base_days) if r]
    out["baseline_trades_per_day"] = median(counts)
    out["baseline_risk_per_trade"] = round(median(risks), 2) if risks else None
    out["losing_days_before"] = recent_losing
    reasons = []
    if recent_losing:
        if (out["baseline_risk_per_trade"] and out["risk_per_trade_today"]
                and out["risk_per_trade_today"] > out["baseline_risk_per_trade"] * REVENGE_RISK_UP):
            reasons.append(f"risk per trade ${out['risk_per_trade_today']:,.0f} vs usual "
                           f"${out['baseline_risk_per_trade']:,.0f}")
        b = out["baseline_trades_per_day"]
        if len(today) > b * REVENGE_COUNT_UP and len(today) >= b + 2:
            reasons.append(f"{len(today)} trades vs usual {b:g}")
    out["flag"] = bool(reasons)
    out["status"] = ("after a losing day: " + "; ".join(reasons)) if reasons else "no sizing up after losses"
    return out


def _morning_check(files, day: str, days: list[str]) -> dict:
    def split(d):
        ts = _trades(files, d)
        return [t for t in ts if _is_morning(t)], [t for t in ts if not _is_morning(t)]

    am, pm = split(day)
    out: dict = {"morning_net": _net(am), "morning_trades": len(am), "afternoon_trades": len(pm),
                 "afternoon_net": _net(pm), "strong_morning": _net(am) >= STRONG_MORNING_USD, "flag": False}
    hist = [d for d in days if d < day][-HISTORY_SESSIONS:]
    normal_pm, strong_pm_trades = [], []
    for d in hist:
        a, p = split(d)
        if _net(a) >= STRONG_MORNING_USD:
            strong_pm_trades += p
        else:
            normal_pm.append(len(p))
    out["history_strong_mornings_afternoon"] = {"trades": len(strong_pm_trades), "net": _net(strong_pm_trades)}
    if not out["strong_morning"]:
        out["status"] = "no strong morning today"
        return out
    if len(normal_pm) >= BASELINE_MIN_SESSIONS:
        base = median(normal_pm)
        out["usual_afternoon_trades"] = base
        out["flag"] = len(pm) > base * REVENGE_COUNT_UP and len(pm) >= base + 2
    out["status"] = (f"strong morning (${out['morning_net']:,.0f}); afternoon {len(pm)} trades for "
                     f"${out['afternoon_net']:,.0f}" + (", more than usual" if out["flag"] else ""))
    return out


def _entry_bar(bars, entry: datetime):
    """The last completed minute bar before the entry, and the bars before it."""
    idx = None
    for i, b in enumerate(bars):
        if b.ts.timestamp() + 60 <= entry.timestamp():
            idx = i
        else:
            break
    if idx is None:
        return None, []
    return bars[idx], bars[max(0, idx - SPIKE_LOOKBACK_BARS):idx]


def _spike_flags(files, d: str) -> list[tuple[dict, bool]]:
    bars = _minute_bars(files, d)
    out = []
    for t in _trades(files, d):
        bar, prior = _entry_bar(bars.get(t["symbol"], []), _ts(t["entry_ts"]))
        ranges = [b.high - b.low for b in prior if b.high > b.low]
        spike = bool(bar and len(ranges) >= 10 and (bar.high - bar.low) >= SPIKE_RANGE_MULT * median(ranges))
        out.append((t, spike))
    return out


def _spike_check(files, day: str, days: list[str]) -> dict:
    today = _spike_flags(files, day)
    hist = [x for d in [d for d in days if d < day][-HISTORY_SESSIONS:] for x in _spike_flags(files, d)]
    sp = [t for t, s in today if s]
    allsp = [t for t, s in today + hist if s]
    norm = [t for t, s in today + hist if not s]
    return {
        "today": {"spike_entries": len(sp), "spike_net": _net(sp),
                  "trades": [f"{t['symbol']} {t['entry_ts'][11:16]} UTC ${t['net_pnl']:,.0f}" for t in sp]},
        "window": {"spike_trades": len(allsp), "spike_net": _net(allsp),
                   "normal_trades": len(norm), "normal_net": _net(norm)},
        "flag": bool(sp),
        "status": (f"{len(sp)} entr{'y' if len(sp) == 1 else 'ies'} on an unusually large candle "
                   f"(${_net(sp):,.0f})") if sp else "no spike entries",
    }


def _winners_check(files, day: str) -> dict:
    bars = _minute_bars(files, day)
    rows = []
    for t in _trades(files, day):
        if t["net_pnl"] <= 0:
            continue
        exit_ts = _ts(t["exit_ts"]).timestamp()
        after = [b for b in bars.get(t["symbol"], []) if b.ts.timestamp() >= exit_ts]
        if not after:
            continue
        sign = 1 if t["side"] == "long" else -1
        best = max(b.high for b in after) if sign > 0 else min(b.low for b in after)
        run = max(0.0, (best - t["exit_price"]) * sign) * t["qty"]
        captured = max(0.01, t["gross_pnl"])
        rows.append({"symbol": t["symbol"], "exit_reason": t["exit_reason"], "captured": round(captured, 2),
                     "further_run": round(run, 2)})
    total_run = round(sum(r["further_run"] for r in rows), 2)
    total_cap = round(sum(r["captured"] for r in rows), 2)
    early = [r for r in rows if r["further_run"] > r["captured"]]
    return {
        "winners": len(rows), "captured": total_cap, "further_run_after_exit": total_run,
        "exited_early": len(early), "detail": rows,
        "flag": bool(rows) and total_run > total_cap,
        "status": (f"{len(rows)} winner(s) took ${total_cap:,.0f}; price ran another ${total_run:,.0f} "
                   f"our way after the exits (most it could have, not a sure thing)") if rows else "no winners to check",
    }


# ---- the day audit ------------------------------------------------------------------------------

def _sat_out(files, day: str) -> dict:
    movement = json.loads(files.read(f"data/movement/{day}.json") or "null") or {}
    syms = sorted(s for s, m in movement.items() if m.get("status") != "active")
    return {"symbols": syms, "all": bool(movement) and len(syms) == len(movement), "flag": False}


def audit_day(files, day: str, params: dict | None = None) -> dict:
    days = _trade_days(files, day)
    if day not in days:
        days.append(day)
    trades = _trades(files, day)
    out = {
        "day": day,
        "revenge_sizing": _revenge_check(files, day, days),
        "strong_morning": _morning_check(files, day, days),
        "spike_entries": _spike_check(files, day, days),
        "cutting_winners": _winners_check(files, day),
        "overrides": _override_check(files, day, trades, params),
        # Nil's rule: no trade on a quiet day is a valid outcome. Reported, never flagged.
        "sat_out": _sat_out(files, day),
        "change_gate": {"min_live_trades": MIN_LIVE_TRADES, "min_sessions_since_change": MIN_SESSIONS_SINCE_CHANGE,
                        "drift_run": DRIFT_RUN, "drift_range_fraction": DRIFT_RANGE_FRACTION},
    }
    out["flags"] = [k for k in ("revenge_sizing", "strong_morning", "spike_entries", "cutting_winners")
                    if out[k].get("flag")] + (["overrides"] if out["overrides"]["count"] else [])
    files.write(f"review/discipline/{day}.json", json.dumps(out, indent=1, default=str) + "\n",
                f"Discipline audit {day}")
    return out


def summary_lines(audit: dict | None, holds: list[dict] | None = None) -> list[str]:
    """Plain lines for the evening email, the journal and the review packet."""
    if not audit:
        return ["- Discipline audit not run yet."]
    lines = []
    sat = audit.get("sat_out") or {}
    if sat.get("all"):
        lines.append("- Sat out the whole day because the market was too quiet. Following the rule, not a miss.")
    elif sat.get("symbols"):
        lines.append(f"- Sat out on {', '.join(sat['symbols'])} (too quiet). Following the rule, not a miss.")
    lines += [
        f"- Sizing after losses: {audit['revenge_sizing']['status']}.",
        f"- After a strong morning: {audit['strong_morning']['status']}.",
        f"- Spike entries: {audit['spike_entries']['status']}.",
        f"- Holding winners: {audit['cutting_winners']['status']}.",
    ]
    w = audit["spike_entries"]["window"]
    if w["spike_trades"]:
        lines.append(f"- Spike entries so far: {w['spike_trades']} trades for ${w['spike_net']:,.0f}, "
                     f"against {w['normal_trades']} normal entries for ${w['normal_net']:,.0f}.")
    o = audit["overrides"]
    if o["count"]:
        kinds = ", ".join(f"{a['kind']} by {a['who']}" + (f" ({a['note']})" if a.get("note") else "")
                          for a in o["actions"])
        lines.append(f"- Manual actions today: {kinds}.")
        if "system_replay_net" in o:
            lines.append(f"- Actual day ${o['actual_net']:,.0f} vs the system alone ${o['system_replay_net']:,.0f} "
                         f"(replay estimate), a difference of ${o['difference']:,.0f}.")
    else:
        lines.append("- Manual actions today: none.")
    for h in holds or []:
        lines.append(f"- Held back: {h['path']} -> {h['proposed']} ({h['reason']}).")
    return lines


def append_to_journal(files, day: str, audit: dict) -> None:
    path = f"knowledge-base/journal/{day}.md"
    text = files.read(path)
    if text is None or "## Discipline" in text:
        return
    files.append(path, "\n## Discipline\n\n" + "\n".join(summary_lines(audit)) + "\n", f"Journal discipline {day}")


# ---- change gate: checks 5 and 6 -----------------------------------------------------------------

def _accepted_changes(files, before_day: str) -> list[dict]:
    """Accepted review changes from earlier nights, oldest first: {day, path, old, new}."""
    out = []
    for p in sorted(files.list("review/outcomes")):
        name = p.split("/")[-1]
        if not name.endswith(".json") or name[:-5] >= before_day:
            continue
        try:
            o = json.loads(files.read(p) or "{}")
        except json.JSONDecodeError:
            continue
        for r in o.get("results", []):
            if r.get("status") == "accepted":
                out.append({"day": o.get("day", name[:-5]), "path": r["path"], "old": r.get("old"), "new": r.get("new")})
    return out


def _scope_live_trades(facts: dict, scope: str) -> int:
    if scope == "account":
        return len(facts["trades"])
    syms = GROUPS.get(scope, ())
    return sum(1 for t in facts["trades"].values() if t["symbol"] in syms)


def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def gate(files, day: str, proposal: dict, facts: dict, params: dict) -> str | None:
    """Return why a proposed change is held back tonight, or None to let it go on to the test.

    Only ever holds. Never accepts, never edits settings, never touches the risk gate.
    """
    path, scope = proposal["path"], proposal["scope"]
    reasons = []

    # 5. Recency bias: enough live evidence, a cooldown, and not just the latest day.
    n = _scope_live_trades(facts, scope)
    if n < MIN_LIVE_TRADES:
        reasons.append(f"only {n} of {MIN_LIVE_TRADES} live trades behind it")
    history = _accepted_changes(files, day)
    days = _trade_days(files, day)
    last = [c["day"] for c in history if params_mod.scope_of(c["path"]) == scope]
    since = [d for d in days if d > last[-1]] if last else days
    if len(since) < MIN_SESSIONS_SINCE_CHANGE:
        what = f"last {scope} change on {last[-1]}" if last else "live sessions so far"
        reasons.append(f"{len(since)} of {MIN_SESSIONS_SINCE_CHANGE} sessions since {what}")
    ev = proposal.get("evidence") or {}
    refs = ev.get("trades") or []
    keys = [m.get("key", "") for m in ev.get("metrics") or []]
    if refs and all(r.startswith(f"{day}#") for r in refs) and not any(k.startswith("bt.") for k in keys):
        reasons.append("its trade evidence is all from today")

    # 6. Rule drift: same-direction run, or a big cumulative move.
    try:
        new = _num(json.loads(proposal["proposed_value_json"]))
    except (json.JSONDecodeError, KeyError):
        new = None
    cur = _num(params_mod.get_path(params, path))
    if new is not None and cur is not None and new != cur:
        direction = 1 if new > cur else -1
        same_path = [c for c in history if c["path"] == path and _num(c["old"]) is not None and _num(c["new"]) is not None]
        run = 0
        for c in reversed(same_path):
            if (1 if c["new"] > c["old"] else -1) == direction:
                run += 1
            else:
                break
        if run + 1 >= DRIFT_RUN:
            reasons.append(f"it would be {run + 1} changes in a row pushing {path} {'up' if direction > 0 else 'down'}")
        recent_days = set(days[-DRIFT_LOOKBACK_SESSIONS:])
        window = [c for c in same_path if c["day"] in recent_days]
        try:
            spec = params_mod.spec_for(path)
        except KeyError:
            spec = None
        if window and spec and spec.low is not None and spec.high is not None and spec.high > spec.low:
            start = window[0]["old"]
            if abs(new - start) > DRIFT_RANGE_FRACTION * (spec.high - spec.low):
                reasons.append(f"it would move {path} from {start} to {new}, more than half its allowed range "
                               f"in {DRIFT_LOOKBACK_SESSIONS} sessions")
    return "; ".join(reasons) or None
