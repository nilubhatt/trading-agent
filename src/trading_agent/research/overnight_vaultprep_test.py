"""Before the overnight hold's one locked-years run: NOSELL (never sell at the open) on 2016-2024 first, and a dry run
of research/overnight_vault.py on 2024, which must match the design runs' own 2024 results.
Run with ``research cand --rules overnight_vaultprep``.
"""

from __future__ import annotations

import json

from ..clock import session_day
from . import crash_hold_test as ch
from . import fresh_list1_test as fl
from . import overnight_sizing_test as ons
from . import overnight_vault as ov
from . import swing_trend_test as sw
from . import trend_test as tt  # noqa: F401  (the cand handler reads tt.TRIALS_FILE as a fallback)
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "overnight-vaultprep"
TRIALS_FILE = tc.NEW_FILE
TITLE = "Overnight hold, before the locked-years run: never sell at the open on 2016-2024, and a dry run on 2024"


def run(bars, base: dict, files=None) -> dict:
    bars = [b for b in bars if b.symbol in ch.SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser = fl._ser(bars)
    days = sorted({r["day"] for rows in ser.values() for r in rows})
    years = sorted({d[:4] for d in days})
    pdd = ons.pair_daily([b for b in bars if b.symbol == "QQQ"], base, days)
    pair_dl = [pdd[k] for k in days]
    design = {v: ov._block(ch.trades(ser, v), days, years, pair_dl) for v in ("base", "NOSELL")}
    full = {v: round(sum(t["net"] for t in ch.trades(ser, v) if t["day"] >= "2024-01-02" and t["exit_day"] <= "2024-12-31"), 2)
            for v in ov.VERSIONS}
    dry = ov.evaluate([b for b in bars if session_day(b.ts) >= "2022-01-01"], base, "2024-01-02", "2024-12-31")
    dry_net = {v: dry["versions"][v]["alone"]["net"] for v in ov.VERSIONS}
    return {"years": years, "n_new": tc.n_new(files) + 2, "n_old": tc.n_old(files) + 2, "design": design,
            "dry_run": {"design_2024": full, "vault_code_2024": dry_net,
                        "match": all(abs(full[v] - dry_net[v]) < 0.5 for v in ov.VERSIONS)}}  # cents of rounding apart


def trial_lines(r: dict, stamp: str) -> str:
    d = r["design"]["NOSELL"]
    return "".join(json.dumps(x, sort_keys=True) + "\n" for x in (
        {"key": "FL2|ON_NOSELL", "run": stamp, "stage": "overnight-vaultprep", "net_usd": d["alone"]["net"], "passed": False},
        {"key": "FL2|PAIR+ON_NOSELL", "run": stamp, "stage": "overnight-vaultprep", "net_usd": d["mix"]["net"], "passed": False}))


def report(r: dict, stamp: str) -> str:
    u = sw._usd
    L = [f"# {TITLE} ({stamp})", "", "Design years 2016-2024; 2025-2026 locked. $5,000 a fund in SPY, QQQ and IWM.", "",
         f"Fresh count after this run: {r['n_new']} (old count on record: {r['n_old']}).", "",
         "| Version | Net | $ a year | Years up | Worst drop | Sharpe | Nights over 1% | 10% stop | With the pair: $ a year | Worst drop | Days over 1% |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for v, x in r["design"].items():
        a, m = x["alone"], x["mix"]
        L.append(f"| {ov.NAMES[v]} | {u(a['net'])} | {u(a['per_year'])} | {a['years_up']} | {u(a['worst_drop'])} | "
                 f"{a['sharpe']:.2f} | {x['nights_over_1pct']} | {a['hit_10pct'] or 'never'} | {u(m['per_year'])} | "
                 f"{u(m['worst_drop'])} | {m['days_over_1pct']} |")
    L += ["", "Five worst nights: " + "; ".join(f"{ov.NAMES[v]}: " + ", ".join(f"{d} {u(n)}" for d, n in x["worst_nights"])
                                               for v, x in r["design"].items()), "",
          "## Dry run of the vault code on 2024", "",
          f"Design runs' own 2024: {r['dry_run']['design_2024']}", f"Vault code on 2024: {r['dry_run']['vault_code_2024']}",
          f"Match: {'YES' if r['dry_run']['match'] else 'NO'}"]
    return "\n".join(L) + "\n"
