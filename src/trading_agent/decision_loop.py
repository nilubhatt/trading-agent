"""End-of-day half of the decision loop: save the day's decision log, run the replay check, and
say plainly in the report whether the day's decisions can be reproduced from the logged inputs.

Where things go:
- decisions/{day}.jsonl        every per-bar record (features, rule, versions, signals, actions);
                               stays in AWS (too big for GitHub)
- replay/{day}/session.b64     the start-of-day engine copy and the journal; stays in AWS
- data/decision-log/{day}.json compact summary (rows hit per ETF, lag); synced to GitHub
- data/replay-checks/{day}.json the replay result; synced to GitHub
A mismatch is an ALERT and the nightly validator holds every rule or settings change that night."""

from __future__ import annotations

import json
import statistics

from . import replay


def _summary(day: str, decisions: list[dict]) -> dict:
    rows: dict[str, dict[str, int]] = {}
    for d in decisions:
        r = d.get("row") or ("(open trade)" if d.get("open") else "(blocked: no rule)")
        rows.setdefault(d["s"], {}).setdefault(r, 0)
        rows[d["s"]][r] += 1
    lags = sorted(d["lag_s"] for d in decisions if d.get("lag_s") is not None)
    lag = None
    if lags:
        lag = {"p50": statistics.median(lags), "p95": lags[min(len(lags) - 1, int(0.95 * len(lags)))],
               "max": lags[-1]}
    first = decisions[0] if decisions else {}
    return {"day": day, "records": len(decisions), "rows": rows, "lag_s": lag,
            "rulebook": first.get("rb"), "rulebook_version": first.get("rbv"),
            "params_version": first.get("pv"), "feature_set_version": first.get("fsv"),
            "signals": sum(len(d.get("sig") or []) for d in decisions),
            "actions": sum(len(d.get("act") or []) for d in decisions)}


def end_of_day(files, day: str, engine, engine_start: bytes | None, events: list | None) -> dict:
    out: dict = {"replay": None, "alert": None}
    decisions = list(getattr(engine, "decisions", None) or []) if engine is not None else []
    if decisions:
        files.write(f"decisions/{day}.jsonl", "".join(json.dumps(d, sort_keys=True, default=str) + "\n"
                                                       for d in decisions), f"Decision log {day}")
    files.write(f"data/decision-log/{day}.json", json.dumps(_summary(day, decisions), indent=1, sort_keys=True),
                f"Decision log summary {day}")
    if engine_start is None or events is None:
        files.write(f"data/replay-checks/{day}.json",
                    json.dumps({"day": day, "identical": None, "note": "no journal for this session"}, indent=1),
                    f"Replay check {day}")
        return out
    replay.save(files, day, engine_start, events,
                meta={"rulebook": getattr(engine, "rulebook_hash", None),
                      "params_version": (getattr(engine, "params", {}) or {}).get("version")})
    res = replay.check(engine_start, events)
    res["day"] = day
    files.write(f"data/replay-checks/{day}.json", json.dumps(res, indent=1, sort_keys=True, default=str),
                f"Replay check {day}")
    out["replay"] = res
    if not res["identical"]:
        out["alert"] = (f"ALERT: replay check failed: {len(res['mismatches'])} of {res['events']} engine calls "
                        "came out different; rule and settings changes are held tonight")
    return out


def _check(files, day: str) -> dict | None:
    text = files.read(f"data/replay-checks/{day}.json")
    return json.loads(text) if text else None


def replay_ok(files, day: str) -> bool:
    """False only when a replay ran and did not match. No journal (e.g. before this shipped) is not
    a reason to hold changes; the report says so instead."""
    c = _check(files, day)
    return not (c and c.get("identical") is False)


def report_lines(files, day: str) -> list[str]:
    c = _check(files, day)
    s = files.read(f"data/decision-log/{day}.json")
    s = json.loads(s) if s else None
    lines = []
    if c is None or c.get("identical") is None:
        lines.append("- There was no replay check today (no journal for this session).")
    elif c["identical"]:
        lines.append(f"- Replay check: identical. All {c['events']} engine calls gave the same result again "
                     f"from the logged inputs, so today's decisions came only from that data.")
    else:
        lines.append(f"- Replay check: {len(c['mismatches'])} of {c['events']} engine calls did not match. "
                     "Rule and settings changes are held until this is explained.")
        for m in c["mismatches"][:3]:
            lines.append(f"  - call {m.get('i')} ({m.get('call')}): live {m.get('live', '?')[:120]} vs replay "
                         f"{m.get('replay', '?')[:120]}")
    if s and s.get("records"):
        rb = f"rule table v{s.get('rulebook_version')} ({s.get('rulebook')})"
        lines.append(f"- Decision log: {s['records']} bar decisions, {s['signals']} signals, {s['actions']} actions, "
                     f"{rb}, settings v{s.get('params_version')}, feature set v{s.get('feature_set_version')}.")
        non_default = {sym: r for sym, r in s["rows"].items() if set(r) - {"default", "(open trade)"}}
        for sym, r in sorted(non_default.items()):
            lines.append(f"  - {sym}: " + ", ".join(f"{k} {n}" for k, n in sorted(r.items())))
        if s.get("lag_s"):
            l = s["lag_s"]
            lines.append(f"- Time from bar close to decision: median {l['p50']:.0f}s, 95% within {l['p95']:.0f}s, "
                         f"slowest {l['max']:.0f}s.")
    return lines
