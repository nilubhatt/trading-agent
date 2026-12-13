"""Command line entry point: ``python -m trading_agent <command>`` (or ``trading-agent``)."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from . import params as params_mod
from .backtest import data
from .backtest.metrics import format_summary, summarize
from .backtest.simulator import run_backtest
from .storage import LocalFileStore

REPO = Path(__file__).resolve().parents[2]


def cmd_backtest(a) -> int:
    params = params_mod.load(a.params)
    if a.synthetic:
        from .backtest.synthetic import generate
        from .universe import UNIVERSE
        bars = generate(UNIVERSE, date.fromisoformat(a.start or "2026-01-05"), a.days, seed=a.seed)
        print("SYNTHETIC DATA: this proves the pipeline runs; it says nothing about real markets.\n")
    else:
        bars = data.load_dir(a.data, a.start, a.end)
        if a.resample > 1:
            bars = data.resample(bars, a.resample)
    if not bars:
        print(f"No bars found in {a.data}. Add data (AWS end-of-day job) or use --synthetic.")
        return 1
    res = run_backtest(bars, params)
    s = summarize(res)
    print(format_summary(s))
    if a.json:
        print(json.dumps(s, indent=1))
    return 0


def cmd_params(a) -> int:
    p = params_mod.load(a.params)
    if a.action == "show":
        print(params_mod.dumps(p))
    elif a.action == "paths":
        for path in params_mod.allowed_paths():
            spec = params_mod.spec_for(path)
            print(f"{path:55} = {json.dumps(params_mod.get_path(p, path)):10} {spec.help}")
    elif a.action == "validate":
        params_mod.validate(p)
        print("params OK")
    elif a.action == "init":
        Path(a.params).write_text(params_mod.dumps(params_mod.default_params()))
        print(f"wrote defaults to {a.params}")
    return 0


def cmd_review(a) -> int:
    from .review import loop

    files = LocalFileStore(a.repo)
    if a.action == "prepare":
        loop.prepare(files, a.day)
        print(f"wrote review/inbox/{a.day}/packet.md")
        return 0
    if a.reviewer == "channel":
        from .review.reviewers.channel import ChannelReviewer
        reviewer = ChannelReviewer(files)
    else:
        from .review.reviewers.api import ClaudeApiReviewer
        reviewer = ClaudeApiReviewer()
    out = loop.run_review(files, a.day, reviewer)
    print(json.dumps(out, indent=1, default=str))
    return 0


def cmd_report(a) -> int:
    from .report import daily

    files = LocalFileStore(a.repo)
    rep = daily.build(files, a.day)
    path = daily.save(files, a.day, rep)
    print(rep["text"])
    print(f"saved {path}")
    return 0


def cmd_reset_halt(a) -> int:
    if a.confirm != "I-UNDERSTAND":
        print("This clears the 10% drawdown halt. Re-run with --confirm I-UNDERSTAND. Human use only.")
        return 1
    from .live.state import LocalStateStore, S3StateStore
    store = S3StateStore() if a.s3 else LocalStateStore(a.state)
    state = store.load()
    if not state or "guard" not in state:
        print("no state found")
        return 1
    from .guardrails import RiskGuard
    RiskGuard(state["guard"]).reset_halt(a.equity, who=a.who)
    store.save(state)
    print("halt cleared")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="trading-agent")
    sub = ap.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("backtest", help="replay history through the engine")
    b.add_argument("--params", default=str(REPO / "config/params.json"))
    b.add_argument("--data", default=str(REPO / "data/bars/1min"))
    b.add_argument("--resample", type=int, default=5)
    b.add_argument("--start"); b.add_argument("--end")
    b.add_argument("--synthetic", action="store_true")
    b.add_argument("--days", type=int, default=60)
    b.add_argument("--seed", type=int, default=7)
    b.add_argument("--json", action="store_true")
    b.set_defaults(fn=cmd_backtest)

    p = sub.add_parser("params", help="show, list or validate parameters")
    p.add_argument("action", choices=["show", "paths", "validate", "init"])
    p.add_argument("--params", default=str(REPO / "config/params.json"))
    p.set_defaults(fn=cmd_params)

    r = sub.add_parser("review", help="nightly review")
    r.add_argument("action", choices=["prepare", "run"])
    r.add_argument("--day", default=date.today().isoformat())
    r.add_argument("--reviewer", choices=["channel", "api"], default="channel")
    r.add_argument("--repo", default=str(REPO))
    r.set_defaults(fn=cmd_review)

    rp = sub.add_parser("report", help="build the daily report")
    rp.add_argument("--day", default=date.today().isoformat())
    rp.add_argument("--repo", default=str(REPO))
    rp.set_defaults(fn=cmd_report)

    h = sub.add_parser("reset-halt", help="HUMAN ONLY: clear the 10% drawdown halt")
    h.add_argument("--confirm", default="")
    h.add_argument("--who", required=True)
    h.add_argument("--equity", type=float, required=True)
    h.add_argument("--state", default=str(REPO / ".state/runner.pkl"))
    h.add_argument("--s3", action="store_true")
    h.set_defaults(fn=cmd_reset_halt)

    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
