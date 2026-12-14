"""Rule tables: the deterministic, versioned layer that decides which strategies may trade.

Why (Nil, Dec 14: "deterministic for agents over time and fast to look up in a fast moving
market"): the live decision must be a plain table lookup with no AI in it, every decision must
say which rule fired and which version of the rules it came from, and the rules must change
only through the tested, signed path.

Shape (``config/rulebook.json``, signed in ``config/rulebook.sig`` with the same key as the
settings)::

    {"version": 3, "feature_set_version": 1,
     "groups": {"commodities": {"rows": [
        {"id": "ung-cold-snap", "status": "shadow",
         "when": [{"feature": "trend", "op": "==", "value": "up"}],
         "allow": ["orb_placeholder"], "size_mult": 0.5, "note": "...", "source": "..."},
        {"id": "otherwise", "status": "paper", "when": []}]}}}

* Rows are checked top to bottom; the first ``paper`` row whose conditions all hold decides.
  If none holds, there are no new entries for that bar ("no rule matched": sitting out is a
  valid outcome).
* ``shadow`` rows never change what trades. Each bar records which of them would have fired,
  and the end-of-day trial run (``shadow.py``) replays the day as if they were live, so a new
  rule builds a track record for about two weeks before it may trade.
* ``retired`` rows are kept for the record and ignored.
* A row can only make the engine pickier: ``allow`` picks among strategies the signed settings
  already enable and approve, ``block`` stops new entries, ``size_mult`` (0 < x <= 1) scales the
  risk budget down. Nothing here can raise risk, loosen the sit-out filter or touch the
  guardrails and the risk gate, which stay in code.
* A condition on a feature the bar doesn't have (missing data) never matches.

When the file is missing, the runner uses ``default_rulebook``: one row per group that allows
every enabled strategy at full size. That is exactly what the engine did before rule tables
existed, so adding this layer changes nothing until a tested rule is promoted.
"""

from __future__ import annotations

import copy
import hashlib
import hmac
import json
import os
from dataclasses import dataclass, field
from typing import Callable

from . import params as params_mod
from .universe import GROUPS

RULEBOOK_PATH = "config/rulebook.json"
SIG_PATH = "config/rulebook.sig"
FEATURE_SET_VERSION = 1
STATUSES = ("shadow", "paper", "retired")
MAX_ROWS = 50
ROW_KEYS = {"id", "status", "when", "allow", "block", "size_mult", "note", "source", "added", "promoted",
            "demoted", "replaces", "expected"}

# The features a rule may test (built by features.snapshot). Changing what a name means needs a
# new FEATURE_SET_VERSION so old decisions stay readable.
FEATURES: dict[str, str] = {
    "symbol": "str", "group": "str", "dow": "num",
    "minutes_since_open": "num", "close": "num", "atr": "num", "atr_pct": "num", "vwap_dist_atr": "num",
    "pace": "num", "pace_needed": "num", "moving_enough": "bool",
    "bias_direction": "str", "gap_pct": "num", "bias_volatility": "str", "premarket_volume": "num",
    "high_conviction": "bool", "event_day": "bool",
    "trend": "str", "trend_filter": "str", "regime": "str",
    "day_pnl_pct": "num", "drawdown_pct": "num", "trades_today": "num", "open_positions": "num",
}
OPS = ("==", "!=", "<", "<=", ">", ">=", "in", "not_in")


@dataclass
class Decision:
    row_id: str | None
    allow: str | list[str] = "all"
    size_mult: float = 1.0
    block: bool = False
    reason: str = ""
    shadow_rows: list[str] = field(default_factory=list)

    def allows(self, strategy: str) -> bool:
        return not self.block and (self.allow == "all" or strategy in self.allow)


def canonical(rb: dict) -> str:
    return json.dumps(rb, sort_keys=True, separators=(",", ":"))


def digest(rb: dict) -> str:
    return hashlib.sha256(canonical(rb).encode()).hexdigest()[:16]


def default_rulebook(params: dict) -> dict:
    return {
        "version": 0, "feature_set_version": FEATURE_SET_VERSION, "source": "built-in default",
        "groups": {g: {"rows": [{"id": "default", "status": "paper", "when": [], "allow": "all", "size_mult": 1.0,
                                 "note": "every enabled strategy at full size (behavior before rule tables)"}]}
                   for g in GROUPS},
    }


def _enabled_strategies(params: dict, group: str) -> set[str]:
    out: set[str] = set()
    for sym in GROUPS[group]:
        out |= set(params_mod.resolve(params, sym)["strategies"])
    return out


def _check_condition(c: dict, where: str) -> None:
    if not isinstance(c, dict) or set(c) - {"feature", "op", "value"}:
        raise ValueError(f"{where}: a condition is {{feature, op, value}}")
    f, op, v = c.get("feature"), c.get("op"), c.get("value")
    if f not in FEATURES:
        raise ValueError(f"{where}: unknown feature {f!r}")
    if op not in OPS:
        raise ValueError(f"{where}: unknown op {op!r}")
    kind = FEATURES[f]
    vals = v if op in ("in", "not_in") else [v]
    if op in ("in", "not_in") and not isinstance(v, list):
        raise ValueError(f"{where}: {op} needs a list")
    for x in vals:
        if kind == "num" and (isinstance(x, bool) or not isinstance(x, (int, float))):
            raise ValueError(f"{where}: {f} needs a number")
        if kind == "str" and not isinstance(x, str):
            raise ValueError(f"{where}: {f} needs text")
        if kind == "bool" and not isinstance(x, bool):
            raise ValueError(f"{where}: {f} needs true or false")
    if kind != "num" and op in ("<", "<=", ">", ">="):
        raise ValueError(f"{where}: {op} only works on numbers")


def validate(rb: dict, params: dict) -> None:
    """Raise ValueError if the rulebook is malformed or could loosen anything."""
    if not isinstance(rb, dict) or not isinstance(rb.get("groups"), dict):
        raise ValueError("rulebook needs a groups object")
    if rb.get("feature_set_version") != FEATURE_SET_VERSION:
        raise ValueError(f"feature_set_version must be {FEATURE_SET_VERSION}")
    if not isinstance(rb.get("version"), int):
        raise ValueError("version must be a whole number")
    for g, body in rb["groups"].items():
        if g not in GROUPS:
            raise ValueError(f"unknown group {g!r}")
        rows = body.get("rows") if isinstance(body, dict) else None
        if not isinstance(rows, list) or len(rows) > MAX_ROWS:
            raise ValueError(f"{g}: rows must be a list of at most {MAX_ROWS}")
        enabled = _enabled_strategies(params, g)
        seen: set[str] = set()
        for row in rows:
            rid = row.get("id") if isinstance(row, dict) else None
            where = f"{g}.{rid}"
            if not isinstance(rid, str) or not rid:
                raise ValueError(f"{g}: every row needs an id")
            if rid in seen:
                raise ValueError(f"{g}: duplicate row id {rid!r}")
            seen.add(rid)
            extra = set(row) - ROW_KEYS
            if extra:
                raise ValueError(f"{where}: unknown keys {sorted(extra)}")
            if row.get("status") not in STATUSES:
                raise ValueError(f"{where}: status must be one of {STATUSES}")
            when = row.get("when", [])
            if not isinstance(when, list):
                raise ValueError(f"{where}: when must be a list")
            for c in when:
                _check_condition(c, where)
            allow = row.get("allow", "all")
            if allow != "all":
                if not isinstance(allow, list) or not all(isinstance(a, str) for a in allow):
                    raise ValueError(f"{where}: allow must be 'all' or a list of strategy names")
                from .strategies import registry
                for a in allow:
                    if not registry.exists(a):
                        raise ValueError(f"{where}: allow names unknown strategy {a!r}")
                    if a not in enabled:
                        raise ValueError(f"{where}: allow names {a!r}, which is not enabled and approved for {g}")
            m = row.get("size_mult", 1.0)
            if isinstance(m, bool) or not isinstance(m, (int, float)) or not 0 < m <= 1:
                raise ValueError(f"{where}: size_mult must be above 0 and at most 1")
            if not isinstance(row.get("block", False), bool):
                raise ValueError(f"{where}: block must be true or false")
            exp = row.get("expected")
            if exp is not None and not (isinstance(exp, dict) and set(exp) <= {"mean", "sd", "trades"}
                                        and all(isinstance(v, (int, float)) and not isinstance(v, bool)
                                                for v in exp.values()) and exp.get("sd", 1) > 0):
                raise ValueError(f"{where}: expected must hold numbers mean, sd (above 0) and trades")


def _holds(c: dict, feats: dict) -> bool:
    x = feats.get(c["feature"])
    if x is None:
        return False
    op, v = c["op"], c["value"]
    try:
        if op == "==":
            return x == v
        if op == "!=":
            return x != v
        if op == "<":
            return x < v
        if op == "<=":
            return x <= v
        if op == ">":
            return x > v
        if op == ">=":
            return x >= v
        if op == "in":
            return x in v
        if op == "not_in":
            return x not in v
    except TypeError:
        return False
    return False


def needs_features(rb: dict, group: str) -> bool:
    rows = rb.get("groups", {}).get(group, {}).get("rows", [])
    return any(r.get("when") for r in rows if r.get("status") != "retired")


def evaluate(rb: dict, group: str, feats_fn: Callable[[], dict]) -> Decision:
    """First-match lookup. ``feats_fn`` is only called if some row has conditions."""
    rows = rb.get("groups", {}).get(group, {}).get("rows", [])
    feats: dict | None = None
    decided: Decision | None = None
    shadow: list[str] = []
    for row in rows:
        status = row.get("status")
        if status == "retired" or (status == "paper" and decided is not None):
            continue
        when = row.get("when") or []
        if when and feats is None:
            feats = feats_fn() or {}
        if all(_holds(c, feats or {}) for c in when):
            if status == "shadow":
                shadow.append(row["id"])
            elif decided is None:
                decided = Decision(row["id"], row.get("allow", "all"), float(row.get("size_mult", 1.0)),
                                   bool(row.get("block", False)), f"rule {row['id']}")
    if decided is None:
        decided = Decision(None, "all", 1.0, True, "no rule matched: no new entries")
    decided.shadow_rows = shadow
    return decided


def shadow_variant(rb: dict, group: str, row_ids: list[str]) -> dict:
    """A copy where the named shadow rows act as paper rows (for the trial run)."""
    out = copy.deepcopy(rb)
    for row in out["groups"].get(group, {}).get("rows", []):
        if row["id"] in row_ids and row.get("status") == "shadow":
            row["status"] = "paper"
            rep = row.get("replaces")
            if rep:
                for other in out["groups"][group]["rows"]:
                    if other["id"] == rep:
                        other["status"] = "retired"
    return out


# -- signing (same key as the settings; see signing.py) -------------------------------------
def _sign(rb: dict, key: str | None = None) -> str:
    from .signing import _key
    return hmac.new(_key(key), canonical(rb).encode(), hashlib.sha256).hexdigest()


def write_signed(files, rb: dict, params: dict, who: str, message: str, key: str | None = None) -> None:
    validate(rb, params)
    files.write(RULEBOOK_PATH, json.dumps(rb, indent=1, sort_keys=True) + "\n", message)
    files.write(SIG_PATH, json.dumps({"version": rb.get("version"), "digest": digest(rb), "signed_by": who,
                                      "hmac_sha256": _sign(rb, key)}, indent=1) + "\n",
                f"Sign rulebook v{rb.get('version')} ({who})")


def read_verified(files, params: dict, key: str | None = None) -> tuple[dict, str]:
    """Return (rulebook, note). Falls back to the built-in default, with an ALERT in the note if a
    rulebook file exists but is unsigned, tampered or invalid."""
    from .signing import ALLOW_UNSIGNED_ENV, SignatureError
    text = files.read(RULEBOOK_PATH)
    if not text:
        return default_rulebook(params), "no rulebook file; built-in default (every enabled strategy, full size)"
    try:
        rb = json.loads(text)
        validate(rb, params)
    except (ValueError, json.JSONDecodeError) as e:
        return default_rulebook(params), f"ALERT: rulebook invalid ({e}); using the built-in default"
    if os.environ.get(ALLOW_UNSIGNED_ENV) != "1":
        try:
            sig = json.loads(files.read(SIG_PATH) or "{}").get("hmac_sha256")
            ok = bool(sig) and hmac.compare_digest(_sign(rb, key), str(sig).strip())
        except (ValueError, SignatureError, AttributeError):
            ok = False
        if not ok:
            return default_rulebook(params), "ALERT: rulebook signature missing or wrong; using the built-in default"
    return rb, f"rulebook v{rb.get('version')} ({digest(rb)}) signature verified"
