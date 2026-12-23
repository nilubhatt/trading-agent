"""Dry run of the QQQ pair's vault code on a year already seen (2024), so a bug can't use up the one vault run.

Not a trial and not a test of the rule: 2024 was part of the design years. Run with
``research cand --rules qqq_pair_vaultcheck``.
"""

from __future__ import annotations

from ..clock import session_day
from . import qqq_pair_test as qp
from . import qqq_pair_vault as qv
from . import trend_test as tt  # noqa: F401  (the cand action reads tt.TRIALS_FILE)
from .vault import assert_design

FILE_PREFIX = "qqq-pair-vaultcheck"


def run(bars, base: dict, files=None) -> dict:
    bars = [b for b in bars if b.symbol in ("QQQ", "SPY") and session_day(b.ts) >= "2023-10-01"]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    r = qv.evaluate(bars, base, "2024-01-02", "2024-12-31")
    # the same year through the design test's own path, to show the numbers agree
    qbars = [b for b in bars if b.symbol == "QQQ" and session_day(b.ts) >= "2024-01-01"]
    _, pair, _, _, _ = qp._all(qbars, base)
    r["design_path_2024_net"] = round(sum(t["net"] for t in pair if t["exit_day"][:4] == "2024"), 2)
    return r


def trial_lines(r: dict, stamp: str) -> str:
    return ""


def report(r: dict, stamp: str) -> str:
    return (qv.report(r, stamp, "QQQ pair vault code: dry run on 2024 (already seen; not the vault)")
            + f"\nThe design test's own path, 2024 alone: {r['design_path_2024_net']:,.2f} net.\n")
