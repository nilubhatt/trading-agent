"""Tunable parameters: what the nightly review may change, and within what range.

The live parameter file is ``config/params.json`` in the repo. Shape::

    {
      "version": 3,
      "risk": {...},                        # keys from RISK_PARAM_SPACE
      "strategies": {
        "<name>": {"enabled": true, "symbols": [...], "params": {...}}
      }
    }

A change is addressed by a dotted path, for example ``risk.trail_atr_mult`` or
``strategies.orb_placeholder.params.stop_atr_mult``. ``allowed_paths()`` lists every path
the review may touch. Guardrails never appear here.
"""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .universe import UNIVERSE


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
            if self.low is not None and value < self.low:
                raise ValueError(f"{value} is below the minimum {self.low}")
            if self.high is not None and value > self.high:
                raise ValueError(f"{value} is above the maximum {self.high}")
            return int(value) if isinstance(self.default, int) else float(value)
        return value


RISK_PARAM_SPACE: dict[str, ParamSpec] = {
    "risk_per_trade_usd": ParamSpec(100, 50, 150, help="Loss if the initial stop is hit, costs included."),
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
    "max_notional_per_trade": ParamSpec(50_000, 5_000, 100_000, help="Cap on dollars in one position."),
    "max_concurrent_positions": ParamSpec(3, 1, 6),
    "max_trades_per_day": ParamSpec(12, 1, 30),
    "min_stop_atr": ParamSpec(0.5, 0.2, 3.0, help="Reject signals whose stop is tighter than this many ATRs (noise)."),
    "no_new_entries_after": ParamSpec("15:30", choices=("14:30", "15:00", "15:15", "15:30", "15:45")),
    "atr_period": ParamSpec(14, 5, 50),
}


def default_params() -> dict:
    from .strategies import registry

    strategies = {}
    for name, cls in registry.all_strategies().items():
        strategies[name] = {
            "enabled": cls.enabled_by_default,
            "symbols": list(UNIVERSE),
            "params": {k: s.default for k, s in cls.param_space.items()},
        }
    return {
        "version": 1,
        "risk": {k: s.default for k, s in RISK_PARAM_SPACE.items()},
        "strategies": strategies,
    }


def spec_for(path: str) -> ParamSpec:
    from .strategies import registry

    parts = path.split(".")
    if len(parts) == 2 and parts[0] == "risk" and parts[1] in RISK_PARAM_SPACE:
        return RISK_PARAM_SPACE[parts[1]]
    if len(parts) == 4 and parts[0] == "strategies" and parts[2] == "params":
        cls = registry.get(parts[1])
        if parts[3] in cls.param_space:
            return cls.param_space[parts[3]]
    if len(parts) == 3 and parts[0] == "strategies" and parts[2] == "enabled":
        registry.get(parts[1])
        return ParamSpec(True)
    raise KeyError(f"'{path}' is not a tunable parameter")


def allowed_paths() -> list[str]:
    from .strategies import registry

    paths = [f"risk.{k}" for k in RISK_PARAM_SPACE]
    for name, cls in registry.all_strategies().items():
        paths.append(f"strategies.{name}.enabled")
        paths += [f"strategies.{name}.params.{k}" for k in cls.param_space]
    return paths


def get_path(params: dict, path: str) -> Any:
    node: Any = params
    for p in path.split("."):
        node = node[p]
    return node


def with_change(params: dict, path: str, value: Any) -> dict:
    """Return a copy of ``params`` with one validated change applied."""
    value = spec_for(path).validate(value)
    new = copy.deepcopy(params)
    node = new
    parts = path.split(".")
    for p in parts[:-1]:
        node = node.setdefault(p, {})
    node[parts[-1]] = value
    validate(new)
    new["version"] = int(params.get("version", 0)) + 1
    return new


def validate(params: dict) -> None:
    """Raise ValueError if any value is out of range or the file has unknown keys."""
    from .strategies import registry

    for k, v in params.get("risk", {}).items():
        if k not in RISK_PARAM_SPACE:
            raise ValueError(f"unknown risk parameter '{k}'")
        RISK_PARAM_SPACE[k].validate(v)
    r = params.get("risk", {})
    if r.get("trail_start_usd", 0) < r.get("breakeven_trigger_usd", 0):
        raise ValueError("trail_start_usd must not be below breakeven_trigger_usd")
    for name, cfg in params.get("strategies", {}).items():
        cls = registry.get(name)
        for k, v in cfg.get("params", {}).items():
            if k not in cls.param_space:
                raise ValueError(f"unknown parameter '{k}' for strategy '{name}'")
            cls.param_space[k].validate(v)
        for s in cfg.get("symbols", []):
            if s not in UNIVERSE:
                raise ValueError(f"{s} is not in the ETF universe")


def merged(params: dict) -> dict:
    """Fill in defaults for anything missing (e.g. a new strategy added in code)."""
    base = default_params()
    out = copy.deepcopy(base)
    out["version"] = params.get("version", base["version"])
    out["risk"].update(params.get("risk", {}))
    for name, cfg in params.get("strategies", {}).items():
        if name in out["strategies"]:
            out["strategies"][name]["enabled"] = cfg.get("enabled", out["strategies"][name]["enabled"])
            out["strategies"][name]["symbols"] = cfg.get("symbols", out["strategies"][name]["symbols"])
            out["strategies"][name]["params"].update(cfg.get("params", {}))
    validate(out)
    return out


def load(path: str | Path) -> dict:
    return merged(json.loads(Path(path).read_text()))


def dumps(params: dict) -> str:
    return json.dumps(params, indent=2, sort_keys=False) + "\n"
