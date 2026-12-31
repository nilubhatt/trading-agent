"""Tunable parameters: what the nightly review may change, and within what range.

Each instrument group (see ``universe.GROUPS``) has its own exit settings and its own
strategies with their own settings, because an index ETF, a sector ETF and a commodity ETF
behave differently. A single symbol can override its group. The live file is
``config/params.json``::

    {
      "schema": 2,
      "version": 7,
      "account": {...},                    # ACCOUNT_PARAM_SPACE, shared by all instruments
      "groups": {
        "equity_index": {
          "exits": {...},                  # EXIT_PARAM_SPACE
          "sizing": {"risk_scale": 1.0},   # SIZING_PARAM_SPACE
          "sit_out": {"min_pace": 0.75},   # SIT_OUT_PARAM_SPACE (human-only; defaults in code)
          "strategies": {
            "<name>": {"enabled": true, "params": {...}, "approval": {"by": "...", "on": "..."}}
          }
        },
        ...
      },
      "symbols": {                         # optional per-symbol overrides
        "UNG": {"sizing": {"risk_scale": 0.5}, "exits": {"trail_atr_mult": 3.0},
                "strategies": {"<name>": {"params": {...}}}}
      }
    }

A change is addressed by a dotted path, for example ``groups.commodities.exits.trail_method``
or ``symbols.UNG.strategies.orb_placeholder.params.stop_atr_mult``. ``scope_of(path)`` says
which group a change belongs to (or ``account``), so the review tests it on that group's
instruments only.

A strategy only trades when it is enabled AND has an approval: either a passed validation
(written by the deterministic validator) or a named human. Turning a strategy on through a
proposal leaves it ``pending`` until the validator accepts it. Guardrails never appear here.
"""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .universe import GROUPS, UNIVERSE, group_of

SCHEMA = 2


@dataclass(frozen=True)
class ParamSpec:
    default: float | int | str | bool
    low: float | None = None
    high: float | None = None
    choices: tuple | None = None
    help: str = ""

    def validate(self, value: Any) -> Any:
        if self.choices is not None:
            if value not in self.choices:
                raise ValueError(f"{value!r} not in {self.choices}")
            return value
        if isinstance(self.default, bool):
            if not isinstance(value, bool):
                raise ValueError("expected true/false")
            return value
        if isinstance(self.default, (int, float)):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"expected a number, got {value!r}")
            if value != value or value in (float("inf"), float("-inf")):
                raise ValueError(f"expected a finite number, got {value!r}")
            if self.low is not None and value < self.low:
                raise ValueError(f"{value} is below the minimum {self.low}")
            if self.high is not None and value > self.high:
                raise ValueError(f"{value} is above the maximum {self.high}")
            return int(value) if isinstance(self.default, int) else float(value)
        return value


ACCOUNT_PARAM_SPACE: dict[str, ParamSpec] = {
    "risk_per_trade_usd": ParamSpec(100, 50, 150, help="Loss if the initial stop is hit, costs included."),
    "max_notional_per_trade": ParamSpec(50_000, 5_000, 100_000, help="Cap on dollars in one position."),
    "max_concurrent_positions": ParamSpec(3, 1, 6),
    "max_trades_per_day": ParamSpec(12, 1, 30),
    "min_stop_atr": ParamSpec(0.5, 0.2, 3.0, help="Reject signals whose stop is tighter than this many ATRs (noise)."),
    "no_new_entries_after": ParamSpec("15:30", choices=("14:30", "15:00", "15:15", "15:30", "15:45")),
    "atr_period": ParamSpec(14, 5, 50),
}

EXIT_PARAM_SPACE: dict[str, ParamSpec] = {
    "breakeven_trigger_usd": ParamSpec(100, 40, 300, help="Open profit at which the stop moves to breakeven plus costs and a buffer."),
    "breakeven_buffer_usd": ParamSpec(10, 0, 60, help="Net profit the breakeven stop guarantees, after costs."),
    "trail_start_usd": ParamSpec(100, 40, 400, help="Open profit at which the trailing stop starts. Not below the breakeven trigger."),
    "trail_method": ParamSpec("swing", choices=("swing", "atr", "wider", "tighter"),
                              help="swing = below recent swing lows; atr = ATRs behind the best price; wider/tighter = the looser/closer of the two."),
    "trail_atr_mult": ParamSpec(2.0, 0.5, 5.0, help="ATR trail distance behind the best price."),
    "swing_lookback_bars": ParamSpec(3, 2, 12, help="Bars (5-minute) that define the recent swing low/high for the swing trail."),
    "swing_buffer_atr": ParamSpec(0.2, 0.0, 1.5, help="Extra room below the swing low (above the swing high), in ATRs."),
    "giveback_from_usd": ParamSpec(300, 150, 2000, help="Open profit after which the giveback cap applies."),
    "max_giveback_pct": ParamSpec(0.5, 0.2, 0.9, help="Most of the best open profit a big winner may give back."),
    # Nil's design has no profit cap ($100 is a minimum aim, Dec 12 2026). A fixed target is only
    # for past-data tests unless he signs it in himself: human-only, like the sit-out settings.
    "target_r": ParamSpec(0.0, 0.0, 5.0, help="Close on a bar that ends this many times the risk budget in profit (0 = no target). Human-only."),
    # Give-back lock (Nil signed off Dec 16, lesson: winners gave back most of their open profit).
    # Once a trade has been up this many times its risk budget, the stop keeps at least
    # lock_keep_pct of the best open profit. 0 turns it off. Human-only.
    "lock_from_r": ParamSpec(1.0, 0.0, 3.0, help="Open profit, in risk budgets, after which the stop keeps part of the best profit (0 = off). Human-only."),
    "lock_keep_pct": ParamSpec(0.5, 0.2, 0.9, help="Share of the best open profit the give-back lock keeps. Human-only."),
}
HUMAN_ONLY_EXITS = ("target_r", "lock_from_r", "lock_keep_pct")

# Per group or symbol: a more volatile instrument risks less per trade. Effective risk per trade
# = account risk_per_trade_usd x risk_scale. UNG (natural gas) starts at half size.
SIZING_PARAM_SPACE: dict[str, ParamSpec] = {
    "risk_scale": ParamSpec(1.0, 0.25, 1.0, help="Fraction of the account risk per trade used on this instrument."),
}
# Sit out quiet markets (Nil's rule, Dec 13 2026). See sit_out.py. Human-only: the nightly review
# cannot change these, so it can never loosen the filter to get more trades.
SIT_OUT_PARAM_SPACE: dict[str, ParamSpec] = {
    "enabled": ParamSpec(True, help="Sit out an ETF while it is moving less than usual."),
    "min_pace": ParamSpec(0.75, 0.3, 2.0, help="Today's range must be at least this share of a normal day's pace by now."),
    "check_from_minutes": ParamSpec(15, 5, 120, help="No entries before this many minutes after the open."),
    "lookback_days": ParamSpec(10, 5, 30, help="Sessions that define a normal daily range."),
    "min_history_days": ParamSpec(5, 3, 20, help="With fewer sessions of history than this, sit out."),
    "min_setup_quality": ParamSpec(0.5, 0.0, 1.0, help="Skip signals whose setup score (0 to 1) is below this, when the strategy scores them."),
    # Sit out wild, choppy days unless the day is plainly one-way (Nil, Dec 17 2026). See chop.py.
    # Off until Nil signs it on.
    "chop_filter": ParamSpec(False, help="On a wild day, enter only if the day is going one way (chop.py)."),
    "wild_pace": ParamSpec(1.5, 1.0, 4.0, help="A day moving at least this share of a normal day's pace is wild."),
    "chop_min_bars": ParamSpec(6, 3, 24, help="On a wild day, no entries until this many bars show which kind of day it is."),
    "trend_efficiency": ParamSpec(0.5, 0.2, 0.9, help="One-way needs net move / total path of today's closes at least this."),
    "trend_max_mid_crosses": ParamSpec(2, 0, 10, help="One-way allows closes to cross the middle of the day's range at most this often."),
    "wild_trend_with_only": ParamSpec(False, help="On a wild one-way day, only enter with the move."),
}

# Morning market bias and multi-day trend (Nil, Dec 13 2026). See premarket.py and trend.py. These are
# inputs that can only make the engine pickier, never looser. Human-only, like the sit-out settings.
BIAS_PARAM_SPACE: dict[str, ParamSpec] = {
    "trend_filter": ParamSpec(False, help="Only enter in the direction of the multi-day trend when one is clear."),
    "event_extra_pace": ParamSpec(0.1, 0.0, 0.5, help="On a high-impact event day for this group, raise min_pace by this much."),
}
DEFAULT_GROUP_BIAS = {"commodities": {"trend_filter": True}}

DEFAULT_SYMBOL_OVERRIDES = {"UNG": {"sizing": {"risk_scale": 0.5}}}

SETUP_APPROVAL = {"by": "human:setup", "on": "2026-12-13", "note": "placeholder, pipeline test on paper only"}


def _strategy_defaults(cls) -> dict:
    approval = dict(SETUP_APPROVAL) if cls.enabled_by_default else None
    return {"enabled": cls.enabled_by_default, "params": {k: s.default for k, s in cls.param_space.items()},
            "approval": approval}


def default_params() -> dict:
    from .strategies import registry

    groups = {}
    for g in GROUPS:
        groups[g] = {
            "exits": {k: s.default for k, s in EXIT_PARAM_SPACE.items()},
            "sizing": {k: s.default for k, s in SIZING_PARAM_SPACE.items()},
            "sit_out": {k: s.default for k, s in SIT_OUT_PARAM_SPACE.items()},
            "bias": {**{k: s.default for k, s in BIAS_PARAM_SPACE.items()}, **DEFAULT_GROUP_BIAS.get(g, {})},
            "strategies": {name: _strategy_defaults(cls) for name, cls in registry.all_strategies().items()},
        }
    return {"schema": SCHEMA, "version": 1,
            "account": {k: s.default for k, s in ACCOUNT_PARAM_SPACE.items()},
            "groups": groups, "symbols": copy.deepcopy(DEFAULT_SYMBOL_OVERRIDES)}


# -- paths ---------------------------------------------------------------------------------------
def spec_for(path: str) -> ParamSpec:
    from .strategies import registry

    p = path.split(".")
    if len(p) == 2 and p[0] == "account" and p[1] in ACCOUNT_PARAM_SPACE:
        return ACCOUNT_PARAM_SPACE[p[1]]
    if len(p) >= 4 and p[0] in ("groups", "symbols"):
        owner = p[1]
        if (p[0] == "groups" and owner not in GROUPS) or (p[0] == "symbols" and owner not in UNIVERSE):
            raise KeyError(f"unknown {p[0][:-1]} '{owner}'")
        if len(p) == 4 and p[2] == "exits" and p[3] in HUMAN_ONLY_EXITS:
            raise KeyError(f"only a named person can change '{p[3]}' (sign-params)")
        if len(p) == 4 and p[2] == "exits" and p[3] in EXIT_PARAM_SPACE:
            return EXIT_PARAM_SPACE[p[3]]
        if len(p) == 4 and p[2] == "sizing" and p[3] in SIZING_PARAM_SPACE:
            return SIZING_PARAM_SPACE[p[3]]
        if len(p) == 4 and p[2] == "sit_out":
            raise KeyError("only a named person can change the sit-out settings (sign-params)")
        if len(p) == 4 and p[2] == "bias":
            raise KeyError("only a named person can change the market-bias settings (sign-params)")
        if p[2] == "strategies" and len(p) >= 5:
            cls = registry.get(p[3])
            if len(p) == 5 and p[4] == "enabled":
                if cls.human_only:
                    raise KeyError(f"only a named person can turn '{p[3]}' on or off")
                return ParamSpec(True)
            if len(p) == 6 and p[4] == "params" and p[5] in getattr(cls, "human_only_params", ()):
                raise KeyError(f"only a named person can change '{p[3]}.{p[5]}' (sign-params --set)")
            if len(p) == 6 and p[4] == "params" and p[5] in cls.param_space:
                return cls.param_space[p[5]]
    raise KeyError(f"'{path}' is not a tunable parameter")


def set_by_human(params: dict, path: str, value: Any) -> dict:
    """A person sets one value (``sign-params --set``): any tunable path, plus settings only a person may change
    (a strategy's ``human_only_params``). Validated against its range; version bumped."""
    from .strategies import registry

    p = path.split(".")
    if len(p) == 4 and p[0] in ("groups", "symbols") and p[2] == "sit_out":
        # the quiet-market rule's settings are a person's to set (Dec 31 2026: QQQ's switch), range checked
        if p[3] not in SIT_OUT_PARAM_SPACE:
            raise KeyError(f"unknown sit-out setting '{p[3]}'")
        value = SIT_OUT_PARAM_SPACE[p[3]].validate(value)
        new = copy.deepcopy(params)
        new.setdefault(p[0], {}).setdefault(p[1], {}).setdefault("sit_out", {})[p[3]] = value
        validate(new)
        new["version"] = int(params.get("version", 0)) + 1
        return new
    if p[-1] in ("enabled", "approval") or "approval" in p:
        raise KeyError("use --enable / --disable to turn a strategy on or off, not --set")
    if len(p) == 6 and p[0] in ("groups", "symbols") and p[2] == "strategies" and p[4] == "params":
        cls = registry.get(p[3])
        if p[5] in getattr(cls, "human_only_params", ()):
            value = cls.param_space[p[5]].validate(value)
            new = copy.deepcopy(params)
            node = new
            for part in p[:-1]:
                node = node.setdefault(part, {})
            node[p[-1]] = value
            validate(new)
            new["version"] = int(params.get("version", 0)) + 1
            return new
    return with_change(params, path, value)


def allowed_paths(scope: str | None = None) -> list[str]:
    """Every path the review may change, optionally only those in one scope."""
    from .strategies import registry

    paths = [f"account.{k}" for k in ACCOUNT_PARAM_SPACE]
    owners = [("groups", g) for g in GROUPS] + [("symbols", s) for s in UNIVERSE]
    for kind, owner in owners:
        paths += [f"{kind}.{owner}.exits.{k}" for k in EXIT_PARAM_SPACE if k not in HUMAN_ONLY_EXITS]
        paths += [f"{kind}.{owner}.sizing.{k}" for k in SIZING_PARAM_SPACE]
        for name, cls in registry.all_strategies().items():
            if not cls.human_only:
                paths.append(f"{kind}.{owner}.strategies.{name}.enabled")
            paths += [f"{kind}.{owner}.strategies.{name}.params.{k}" for k in cls.param_space
                      if k not in getattr(cls, "human_only_params", ())]
    return [p for p in paths if scope is None or scope_of(p) == scope]


def scope_of(path: str) -> str:
    """'account', or the instrument group a change belongs to."""
    p = path.split(".")
    if p[0] == "account":
        return "account"
    if p[0] == "groups" and len(p) > 1 and p[1] in GROUPS:
        return p[1]
    if p[0] == "symbols" and len(p) > 1:
        return group_of(p[1])
    raise KeyError(f"'{path}' is not a tunable parameter")


def get_path(params: dict, path: str, default: Any = None) -> Any:
    node: Any = params
    for part in path.split("."):
        if not isinstance(node, dict) or part not in node:
            return default
        node = node[part]
    return node


def effective_value(params: dict, path: str) -> Any:
    """The value that applies today at ``path``, following symbol -> group."""
    p = path.split(".")
    v = get_path(params, path)
    if v is not None or p[0] != "symbols":
        return v
    return get_path(params, ".".join(["groups", group_of(p[1])] + p[2:]))


def with_change(params: dict, path: str, value: Any) -> dict:
    """Return a copy of ``params`` with one validated change applied (version bumped).

    Turning a strategy on marks it ``pending`` approval; only the validator or a human approves.
    """
    value = spec_for(path).validate(value)
    new = copy.deepcopy(params)
    node = new
    parts = path.split(".")
    for part in parts[:-1]:
        node = node.setdefault(part, {})
    node[parts[-1]] = value
    if parts[-1] == "enabled" and value is True:
        node["approval"] = {"by": "pending"}
    validate(new)
    new["version"] = int(params.get("version", 0)) + 1
    return new


def approve(params: dict, path_to_strategy: str, by: str, on: str) -> dict:
    """Record an approval on ``groups.<g>.strategies.<s>`` or ``symbols.<S>.strategies.<s>``."""
    if not (by.startswith("validation:") or by.startswith("human:")):
        raise ValueError("approval must be by 'validation:<record>' or 'human:<name>'")
    new = copy.deepcopy(params)
    node = new
    for part in path_to_strategy.split("."):
        node = node.setdefault(part, {})
    node["approval"] = {"by": by, "on": on}
    return new


def enable_by_human(params: dict, path_to_strategy: str, enabled: bool, who: str, on: str) -> dict:
    """A person turns a strategy on (approved in their name) or off. Used by ``sign-params``."""
    p = path_to_strategy.split(".")
    if len(p) != 4 or p[0] not in ("groups", "symbols") or p[2] != "strategies":
        raise ValueError("expected groups.<group>.strategies.<name> or symbols.<SYM>.strategies.<name>")
    from .strategies import registry
    registry.get(p[3])
    out = copy.deepcopy(params)
    node = out.setdefault(p[0], {}).setdefault(p[1], {}).setdefault("strategies", {}).setdefault(p[3], {})
    node["enabled"] = bool(enabled)
    node["approval"] = {"by": f"human:{who}", "on": on} if enabled else node.get("approval")
    out["version"] = int(out.get("version", 0)) + 1
    validate(out)
    return out


def is_approved(approval: Any) -> bool:
    return isinstance(approval, dict) and str(approval.get("by", "")).split(":")[0] in ("validation", "human")


# -- what applies to one symbol -----------------------------------------------------------------
def resolve(params: dict, symbol: str) -> dict:
    """Settings that apply to one symbol: account, exits, and the strategies allowed to trade.

    Returns ``{"group", "account", "exits", "sizing", "risk_per_trade_usd" (scaled for this
    symbol), "strategies": {name: params}, "blocked": {name: why}}``.
    """
    g = group_of(symbol)
    group = params["groups"][g]
    over = params.get("symbols", {}).get(symbol, {})
    exits = {**group["exits"], **over.get("exits", {})}
    sizing = {**{k: v.default for k, v in SIZING_PARAM_SPACE.items()}, **group.get("sizing", {}),
              **over.get("sizing", {})}
    sit_out = {**{k: v.default for k, v in SIT_OUT_PARAM_SPACE.items()}, **group.get("sit_out", {}),
               **over.get("sit_out", {})}
    bias = {**{k: v.default for k, v in BIAS_PARAM_SPACE.items()}, **DEFAULT_GROUP_BIAS.get(g, {}),
            **group.get("bias", {}), **over.get("bias", {})}
    strategies, blocked = {}, {}
    names = set(group["strategies"]) | set(over.get("strategies", {}))
    for name in sorted(names):
        cfg = group["strategies"].get(name, {})
        so = over.get("strategies", {}).get(name, {})
        enabled = so.get("enabled", cfg.get("enabled", False))
        approval = so.get("approval") if "enabled" in so else cfg.get("approval")
        if not enabled:
            continue
        if not is_approved(approval):
            blocked[name] = "enabled but not approved (needs a passed validation or a named human)"
            continue
        strategies[name] = {**cfg.get("params", {}), **so.get("params", {})}
    risk = round(params["account"]["risk_per_trade_usd"] * sizing["risk_scale"], 2)
    return {"group": g, "account": params["account"], "exits": exits, "sizing": sizing,
            "risk_per_trade_usd": risk, "sit_out": sit_out, "bias": bias, "strategies": strategies, "blocked": blocked}


# -- checks -------------------------------------------------------------------------------------
def _check_exits(exits: dict, where: str) -> None:
    for k, v in exits.items():
        if k not in EXIT_PARAM_SPACE:
            raise ValueError(f"unknown exit setting '{k}' in {where}")
        EXIT_PARAM_SPACE[k].validate(v)


def _check_sizing(sizing: dict, where: str) -> None:
    for k, v in sizing.items():
        if k not in SIZING_PARAM_SPACE:
            raise ValueError(f"unknown sizing setting '{k}' in {where}")
        SIZING_PARAM_SPACE[k].validate(v)


def _check_sit_out(cfg: dict, where: str) -> None:
    for k, v in cfg.items():
        if k not in SIT_OUT_PARAM_SPACE:
            raise ValueError(f"unknown sit-out setting '{k}' in {where}")
        SIT_OUT_PARAM_SPACE[k].validate(v)


def _check_bias(cfg: dict, where: str) -> None:
    for k, v in cfg.items():
        if k not in BIAS_PARAM_SPACE:
            raise ValueError(f"unknown market-bias setting '{k}' in {where}")
        BIAS_PARAM_SPACE[k].validate(v)


def _check_strategies(strats: dict, where: str, partial: bool) -> None:
    from .strategies import registry

    for name, cfg in strats.items():
        cls = registry.get(name)
        for k in cfg:
            if k not in ("enabled", "params", "approval"):
                raise ValueError(f"unknown key '{k}' for strategy '{name}' in {where}")
        if "enabled" in cfg and not isinstance(cfg["enabled"], bool):
            raise ValueError(f"enabled must be true/false for '{name}' in {where}")
        for k, v in cfg.get("params", {}).items():
            if k not in cls.param_space:
                raise ValueError(f"unknown parameter '{k}' for strategy '{name}' in {where}")
            cls.param_space[k].validate(v)
        if not partial and "params" not in cfg:
            raise ValueError(f"strategy '{name}' in {where} has no params")


def validate(params: dict) -> None:
    """Raise ValueError if anything is unknown or out of range."""
    if params.get("schema") != SCHEMA:
        raise ValueError(f"params schema must be {SCHEMA}")
    for k, v in params.get("account", {}).items():
        if k not in ACCOUNT_PARAM_SPACE:
            raise ValueError(f"unknown account setting '{k}'")
        ACCOUNT_PARAM_SPACE[k].validate(v)
    for g, cfg in params.get("groups", {}).items():
        if g not in GROUPS:
            raise ValueError(f"unknown instrument group '{g}'")
        _check_exits(cfg.get("exits", {}), g)
        _check_sizing(cfg.get("sizing", {}), g)
        _check_sit_out(cfg.get("sit_out", {}), g)
        _check_bias(cfg.get("bias", {}), g)
        _check_strategies(cfg.get("strategies", {}), g, partial=False)
    for sym, cfg in params.get("symbols", {}).items():
        if sym not in UNIVERSE:
            raise ValueError(f"{sym} is not in the ETF universe")
        for k in cfg:
            if k not in ("exits", "sizing", "sit_out", "bias", "strategies"):
                raise ValueError(f"unknown key '{k}' for symbol {sym}")
        _check_exits(cfg.get("exits", {}), sym)
        _check_sizing(cfg.get("sizing", {}), sym)
        _check_sit_out(cfg.get("sit_out", {}), sym)
        _check_bias(cfg.get("bias", {}), sym)
        _check_strategies(cfg.get("strategies", {}), sym, partial=True)
    for sym in UNIVERSE:
        if params.get("groups", {}).get(group_of(sym)) is None:
            continue
        ex = resolve(params, sym)["exits"]
        if ex.get("trail_start_usd", 0) < ex.get("breakeven_trigger_usd", 0):
            raise ValueError(f"trail_start_usd must not be below breakeven_trigger_usd ({sym})")


def merged(params: dict) -> dict:
    """Fill in defaults for anything missing (a new group, strategy or setting added in code)."""
    base = default_params()
    if not params:
        return base
    if params.get("schema") != SCHEMA:
        raise ValueError("config/params.json uses an old layout; regenerate it with `trading-agent params init --force`")
    out = copy.deepcopy(base)
    out["version"] = params.get("version", base["version"])
    out["account"].update(params.get("account", {}))
    for g, cfg in params.get("groups", {}).items():
        if g not in out["groups"]:
            raise ValueError(f"unknown instrument group '{g}'")
        out["groups"][g]["exits"].update(cfg.get("exits", {}))
        out["groups"][g]["sizing"].update(cfg.get("sizing", {}))
        out["groups"][g]["sit_out"].update(cfg.get("sit_out", {}))
        out["groups"][g]["bias"].update(cfg.get("bias", {}))
        for name, sc in cfg.get("strategies", {}).items():
            tgt = out["groups"][g]["strategies"].setdefault(name, {"enabled": False, "params": {}, "approval": None})
            tgt["enabled"] = sc.get("enabled", tgt["enabled"])
            tgt["params"].update(sc.get("params", {}))
            tgt["approval"] = sc.get("approval", tgt.get("approval"))
    if "symbols" in params:
        out["symbols"] = copy.deepcopy(params["symbols"])
    validate(out)
    return out


def load(path: str | Path) -> dict:
    return merged(json.loads(Path(path).read_text()))


def canonical(params: dict) -> str:
    """Stable text form used for signing."""
    return json.dumps(params, sort_keys=True, separators=(",", ":"))


def dumps(params: dict) -> str:
    return json.dumps(params, indent=2, sort_keys=False) + "\n"
