"""Writes the knowledge base. Every function takes a FileStore, so the same code writes to a
local checkout or straight to GitHub from AWS.

Files written
-------------
knowledge-base/journal/<day>.md                 plain-language trade journal for the day
data/trades/<day>.json                          machine-readable trades for that day
knowledge-base/changelog.md                     one entry per parameter change, why, and result
knowledge-base/experiments/<day>-<slug>.md      full record of each nightly experiment
knowledge-base/strategies/<name>/results.md     running results history per strategy
"""

from __future__ import annotations

import json
from dataclasses import asdict

from ..models import ClosedTrade
from ..storage import FileStore


def _money(x: float | None) -> str:
    return "n/a" if x is None else f"${x:,.2f}"


def write_day(files: FileStore, *, day: str, trades: list[ClosedTrade], rejections: list[dict],
              guard, start_equity: float | None, end_equity: float | None,
              params_version, log: list[str] | None = None, alerts: list[str] | None = None,
              tradingview: list[str] | None = None) -> None:
    net = sum(t.net_pnl for t in trades)
    lines = [
        f"# Trade journal {day}",
        "",
        f"- Params version: {params_version}",
        f"- Start equity: {_money(start_equity)}; end equity: {_money(end_equity)}",
        f"- Trades: {len(trades)}; net P&L after spread and fees: {_money(net)}",
        f"- Guardrails: {'DAY HALTED: ' + guard.day_halt_reason if guard.day_halted else 'no daily stop'}"
        f"{'; ACCOUNT HALTED: ' + guard.halt_reason if guard.halted else ''}",
        "",
    ]
    if alerts:
        lines += ["## Alerts", "", *[f"- {a}" for a in alerts], ""]
    lines += ["## Trades", ""]
    if not trades:
        lines.append("No trades.")
    else:
        lines.append("| Time in | Symbol | Side | Qty | In | Out | Net | Strategy | Why in | Why out |")
        lines.append("|---|---|---|---|---|---|---|---|---|---|")
        for t in trades:
            lines.append(f"| {t.entry_ts[11:16]} | {t.symbol} | {t.side} | {t.qty} | {t.entry_price:.2f} | "
                         f"{t.exit_price:.2f} | {_money(t.net_pnl)} | {t.strategy} | {t.entry_reason} | {t.exit_reason} |")
    if rejections:
        lines += ["", "## Signals not taken", ""]
        lines += [f"- {r['ts'][11:16]} {r['symbol']} ({r['strategy']}): {r['why']}" for r in rejections[:40]]
    if tradingview:
        lines += ["", "## TradingView alerts", ""] + [f"- {x}" for x in tradingview[:60]]
    lines += ["", "## Notes for the review", "", "_(The nightly review adds observations here.)_", ""]
    if log:
        lines += ["<details><summary>Runner log</summary>", "", "```", *log, "```", "</details>", ""]
    files.write(f"knowledge-base/journal/{day}.md", "\n".join(lines), f"Journal {day}")
    files.write(f"data/trades/{day}.json",
                json.dumps([t.to_dict() for t in trades], indent=1), f"Trades {day}")


def append_changelog(files: FileStore, entry: dict) -> None:
    """entry: day, path, old, new, hypothesis, decision, baseline, candidate, reviewer."""
    text = (
        f"\n## {entry['day']}: {entry['path']} {entry['old']} -> {entry['new']} ({entry['decision']})\n\n"
        f"- Hypothesis: {entry['hypothesis']}\n"
        f"- Reviewer: {entry['reviewer']}\n"
        f"- Baseline: {entry['baseline']}\n"
        f"- Candidate: {entry['candidate']}\n"
        f"- Decision: {entry['decision_reason']}\n"
        f"- Experiment record: {entry['record']}\n"
    )
    files.append("knowledge-base/changelog.md", text, f"Changelog {entry['day']}")


def write_experiment(files: FileStore, path: str, body: str) -> None:
    files.write(path, body, f"Experiment {path}")


def append_strategy_results(files: FileStore, strategy: str, day: str, summary: dict) -> None:
    line = (f"| {day} | {summary.get('trades', 0)} | {_money(summary.get('net_pnl'))} | "
            f"{summary.get('win_rate', 0):.0%} | {_money(summary.get('max_drawdown'))} | "
            f"{summary.get('params_version', '')} |\n")
    path = f"knowledge-base/strategies/{strategy}/results.md"
    if files.read(path) is None:
        files.write(path, f"# {strategy} results history\n\n"
                          "| Day | Trades | Net P&L | Win rate | Max drawdown | Params version |\n"
                          "|---|---|---|---|---|---|\n", "results header")
    files.append(path, line, f"Results {strategy} {day}")
