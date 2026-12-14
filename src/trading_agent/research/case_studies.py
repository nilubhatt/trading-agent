"""Big news events: did public market data move BEFORE the news was public?

Nil's ask (Dec 14 2026): "The inside people started moving money much before the news were in
public domain." We look only at public market data (our 5-minute bars: volume and price) in the
days and hours before each event became public, and compare it with ordinary days.

Only design years (2016-2024). Events in the locked vault (2025 onward, e.g. the June 2025 Iran
strikes) are left out on purpose so the vault stays clean.

A handful of events can show whether footprints exist; it cannot prove a tradeable rule. Each
event's "public" time is when the news first reached the public, in Eastern time, written down
before looking at any prices.
"""

from __future__ import annotations

import math
from datetime import date
from dataclasses import dataclass

from .days import SLOTS, Day, build_days, slot_of
from .vault import assert_design

PRE_DAYS = 5          # sessions before the public moment that we inspect
BASE_DAYS = 60        # ordinary sessions before that, used as the yardstick


@dataclass(frozen=True)
class Event:
    id: str
    name: str
    public: str        # "YYYY-MM-DD HH:MM" Eastern time, when the news first became public
    symbols: tuple
    note: str = ""


EVENTS = (
    Event("brexit", "UK votes to leave the EU", "2016-06-23 23:00", ("SPY", "GLD", "XLF", "IWM"),
          "Result clear overnight after the US close."),
    Event("soleimani", "US strike kills Soleimani", "2020-01-02 20:30", ("SPY", "XLE", "GLD", "UNG"),
          "Reported in the evening after the US close."),
    Event("covid_italy", "Covid outbreak in Italy over the weekend", "2020-02-23 12:00", ("SPY", "QQQ", "IWM", "GLD"),
          "Weekend news; first US session Feb 24."),
    Event("russia_invasion", "Russia invades Ukraine", "2022-02-23 21:50", ("SPY", "XLE", "GLD", "UNG"),
          "Putin's announcement late evening US time."),
    Event("svb", "SVB capital raise and losses announced", "2023-03-08 16:30", ("XLF", "SPY", "IWM"),
          "After-close announcement; bank failed Mar 10."),
    Event("hamas_attack", "Hamas attack on Israel", "2023-10-07 06:00", ("XLE", "GLD", "SPY"),
          "Saturday; first US session Oct 9."),
    Event("btc_etf", "SEC approves spot bitcoin ETFs", "2024-01-10 16:15", ("QQQ", "SPY"),
          "None of our ETFs holds bitcoin; kept because Nil asked about it."),
    Event("iran_apr2024", "Iran drone and missile attack on Israel", "2024-04-13 16:00", ("XLE", "GLD", "SPY"),
          "Saturday; first US session Apr 15."),
    Event("iran_oct2024", "US warns Iran is about to launch missiles at Israel", "2024-10-01 11:00", ("XLE", "GLD", "SPY"),
          "Reported during the US session, so the hour before is visible."),
)


def _first_session_at_or_after(days: list[Day], when: str) -> int | None:
    d, t = when.split()
    for i, dy in enumerate(days):
        if dy.day > d or (dy.day == d and t < "16:00"):
            return i
    return None


def _daily(dy: Day) -> tuple[float, float] | None:
    vol = sum(v for v in dy.v if v)
    o, c = dy.first_open, dy.close_upto(SLOTS - 1)
    if not vol or not o or not c or dy.prev_close is None:
        return None
    return math.log(vol), math.log(c / dy.prev_close)


def _z(x: float, base: list[float]) -> float | None:
    if len(base) < 20:
        return None
    m = sum(base) / len(base)
    sd = math.sqrt(sum((b - m) ** 2 for b in base) / (len(base) - 1))
    return (x - m) / sd if sd > 0 else None


def _window_stats(days: list[Day], spy: dict[str, float], i: int) -> dict | None:
    """Volume z-score and SPY-adjusted drift over the PRE_DAYS sessions before index i."""
    if i < PRE_DAYS + BASE_DAYS:
        return None
    daily = [_daily(d) for d in days[i - PRE_DAYS - BASE_DAYS:i]]
    if any(x is None for x in daily):
        return None
    base, pre = daily[:BASE_DAYS], daily[BASE_DAYS:]
    base_lv = [x[0] for x in base]
    pre_lv = sum(x[0] for x in pre) / PRE_DAYS
    z = _z(pre_lv, base_lv)
    rets = [x[1] for x in base]
    sd = math.sqrt(sum(r * r for r in rets) / len(rets))
    is_spy = days[0].symbol == "SPY"
    drift = 0.0
    for d, x in zip(days[i - PRE_DAYS:i], pre):
        drift += x[1] - (0.0 if is_spy else spy.get(d.day, 0.0))
    return {"vol_z": z, "drift_sd": drift / (sd * math.sqrt(PRE_DAYS)) if sd else None}


def _intraday_pre(days: list[Day], i: int, slot: int) -> dict | None:
    """Volume and move in the hour before an in-session public moment, against the same hour on
    the 60 prior sessions."""
    a = max(0, slot - 12)
    dy = days[i]
    def vol(d: Day):
        return sum(v for v in d.v[a:slot] if v) or None
    v = vol(dy)
    base = [math.log(x) for x in (vol(d) for d in days[max(0, i - BASE_DAYS):i]) if x]
    if not v or len(base) < 20:
        return None
    pa, pb = dy.open_at(a), dy.open_at(slot)
    return {"hour_vol_z": _z(math.log(v), base), "hour_move_pct": (pb / pa - 1) * 100 if pa and pb else None}


def study(bars, symbols=None) -> dict:
    by = build_days(bars, prior_keep=1)
    for days in by.values():
        assert_design([d.day for d in days])
    spy = {}
    for d in by.get("SPY", []):
        x = _daily(d)
        if x:
            spy[d.day] = x[1]
    # yardstick: how often ordinary 5-day windows look this unusual
    ordinary: dict[str, list[float]] = {}
    for sym, days in by.items():
        zs = []
        for i in range(PRE_DAYS + BASE_DAYS, len(days), 3):
            w = _window_stats(days, spy, i)
            if w and w["vol_z"] is not None:
                zs.append(w["vol_z"])
        ordinary[sym] = sorted(zs)
    rows = []
    for ev in EVENTS:
        for sym in ev.symbols:
            days = by.get(sym)
            if not days:
                continue
            i = _first_session_at_or_after(days, ev.public)
            if i is None or i < PRE_DAYS or (date.fromisoformat(days[i].day)
                                              - date.fromisoformat(ev.public[:10])).days > 5:
                continue  # data doesn't cover this event
            row = {"event": ev.id, "name": ev.name, "symbol": sym, "public": ev.public, "reaction_day": days[i].day}
            w = _window_stats(days, spy, i)
            if w:
                row.update(w)
                o = ordinary.get(sym) or []
                if o and w["vol_z"] is not None:
                    row["vol_pctile"] = 100 * sum(1 for z in o if z < w["vol_z"]) / len(o)
            r = _daily(days[i])
            if r:
                row["reaction_pct"] = (math.exp(r[1]) - 1) * 100
            d, t = ev.public.split()
            if days[i].day == d and "09:30" <= t < "16:00":
                row.update(_intraday_pre(days, i, slot_of(t)) or {})
            if r and row.get("drift_sd") is not None:
                row["same_sign"] = (row["drift_sd"] > 0) == (r[1] > 0)
            rows.append(row)
    return {"events": [e.__dict__ for e in EVENTS], "rows": rows,
            "ordinary_windows": {k: len(v) for k, v in ordinary.items()}}


def _f(x, fmt="{:+.1f}"):
    return "-" if x is None else fmt.format(x)


def report(res: dict, stamp: str) -> str:
    rows = res["rows"]
    n = len(rows)
    loud = [r for r in rows if (r.get("vol_pctile") or 0) >= 90]
    agree = [r for r in rows if r.get("same_sign") is True]
    big = [r for r in rows if r.get("drift_sd") is not None and abs(r["drift_sd"]) >= 2]
    lines = [
        f"# Big news events: footprints in public data before the news ({stamp})",
        "",
        f"Design years only (2016-2024); vault events left out. {n} event-ETF pairs, {len(EVENTS)} events.",
        "",
        "## What we found",
        f"- Unusually heavy volume (top 10% of ordinary 5-day windows) in the {PRE_DAYS} sessions before the news: "
        f"{len(loud)} of {n} pairs.",
        f"- The pre-news drift pointed the same way as the reaction: {len(agree)} of "
        f"{sum(1 for r in rows if 'same_sign' in r)} pairs (half would be chance).",
        f"- Drift of 2 or more standard deviations before the news: {len(big)} of {n} pairs.",
        "",
        "A handful of events can't prove a tradeable rule. This only shows whether footprints are "
        "visible in our ETF bars at all, which decides whether paying for options-flow data is worth testing.",
        "",
        "## Each event",
        "| event | ETF | public (ET) | reaction day move % | 5-day pre volume z | pctile vs ordinary | pre drift (sd, vs SPY) | same way | hour-before volume z | hour-before move % |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['name']} | {r['symbol']} | {r['public']} | {_f(r.get('reaction_pct'), '{:+.2f}')} | "
            f"{_f(r.get('vol_z'))} | {_f(r.get('vol_pctile'), '{:.0f}')} | {_f(r.get('drift_sd'))} | "
            f"{'yes' if r.get('same_sign') else 'no' if 'same_sign' in r else '-'} | "
            f"{_f(r.get('hour_vol_z'))} | {_f(r.get('hour_move_pct'), '{:+.2f}')} |")
    lines += ["", "## Event notes"] + [f"- {e['name']} ({e['public']} ET): {e['note']}" for e in res["events"]]
    return "\n".join(lines) + "\n"
