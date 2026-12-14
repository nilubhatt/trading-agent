"""Name -> strategy class lookup."""

from __future__ import annotations

_REGISTRY: dict[str, type] = {}


def register(cls):
    name = cls.name
    if not name or name in _REGISTRY:
        raise ValueError(f"strategy name '{name}' missing or already registered")
    _REGISTRY[name] = cls
    return cls


def get(name: str) -> type:
    if name not in _REGISTRY:
        raise KeyError(f"unknown strategy '{name}'. Known: {sorted(_REGISTRY)}")
    return _REGISTRY[name]


def all_strategies() -> dict[str, type]:
    return dict(_REGISTRY)


def exists(name: str) -> bool:
    return name in _REGISTRY
