"""The sizing value: what trade sizes grow with (Nil, Dec 28 2026: "We should let it grow").

Read once a day at the session start. It only matters for a strategy a person has signed to grow
(``grow_with_account = 1``); everything else is sized as if the account were ``SIZING_BASE_EQUITY``.

- ``reading``: the account's value at the prior close, as the broker reports it at the session start.
- ``recorded``: our own end-of-day value from the day before (written by the end-of-day job).
A reading more than ``SIZING_EQUITY_MAX_JUMP`` above the recorded value is not trusted: the recorded value is used and
an alert is raised. Without a recorded value a reading can't grow sizes above the base. Without a usable reading the
recorded value is used, and without either the base.
"""

from __future__ import annotations

import math

from . import guardrails


def _ok(x) -> bool:
    try:
        return x is not None and math.isfinite(float(x)) and float(x) > 0
    except (TypeError, ValueError):
        return False


def compute(reading, recorded) -> tuple[float, str | None]:
    """(sizing value, alert or None)."""
    base = guardrails.SIZING_BASE_EQUITY
    jump = guardrails.SIZING_EQUITY_MAX_JUMP
    if not _ok(reading):
        if _ok(recorded):
            return float(recorded), f"ALERT: no usable account value at the start (got {reading!r}); sizes use our own record ${float(recorded):,.2f}"
        return base, f"ALERT: no usable account value and no record (got {reading!r}); sizes use the base ${base:,.0f}"
    r = float(reading)
    if not _ok(recorded):
        return min(r, base), None
    rec = float(recorded)
    if r > rec * (1 + jump):
        return rec, (f"ALERT: the account value ${r:,.2f} is more than {jump:.0%} above our own record "
                     f"${rec:,.2f}; sizes use the record")
    return r, None


def record(closing, sizing_today, recorded_before) -> tuple[float | None, str | None]:
    """(our end-of-day record, alert or None). The record may rise at most ``SIZING_EQUITY_MAX_JUMP`` above today's
    sizing value (or above the record before it, when there is no sizing value), so the next morning's check is never
    against a number the broker alone gave us. A record that is held back raises an alert; one that falls never does."""
    anchor = sizing_today if _ok(sizing_today) else (recorded_before if _ok(recorded_before) else None)
    if not _ok(closing):
        return (float(recorded_before) if _ok(recorded_before) else None,
                f"ALERT: no usable account value at the close (got {closing!r}); our record is kept as it was")
    c = float(closing)
    if anchor is None:
        return min(c, guardrails.SIZING_BASE_EQUITY), None
    top = float(anchor) * (1 + guardrails.SIZING_EQUITY_MAX_JUMP)
    if c > top:
        return top, (f"ALERT: the account value at the close ${c:,.2f} is more than "
                     f"{guardrails.SIZING_EQUITY_MAX_JUMP:.0%} above today's sizing value; our record is ${top:,.2f}")
    return c, None


def scale(value: float) -> float:
    return float(value) / guardrails.SIZING_BASE_EQUITY
