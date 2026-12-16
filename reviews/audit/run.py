#!/usr/bin/env python3
"""Flaw-hunt measures for the climax-range fade (Q60f_5), design years 2016-2024 only.

Run:  python -I run.py --data <dir> --out <dir>
Reads <data>/5min/<ETF>/<YEAR>.csv (SPY QQQ IWM GLD UNG) and <data>/1min/<ETF>/<YEAR>.csv (SPY QQQ IWM)
for YEAR 2016..2024 only. Files for 2025 or later are never opened, and any row dated 2025-01-01 or later
is dropped. Standard library only. Writes <out>/audit-results.json and <out>/audit-measures.md.

What it measures (see audit-report.md for why):
  A. A faithful re-implementation of the lab's 5-minute engine (brooks.Ctx/_good/_fill/manage,
     brooks_more.q60/full, ladder._trades) and a reproduction check against the lab's numbers.
  A2. Trades whose protective stop sits on the profit side of the entry (long: pair low - 1c is ABOVE the
     buy fill). brooks.manage books them as "stopped" in the entry bar at stop - 1c, i.e. a sure profit.
     The FIX rows drop them. On a pure random walk the unfixed engine shows large profits.
  B. The same signals under harsher or more literal fill and cost assumptions:
     target capped at the target (no next-bar-open bonus), the lab's own stop-slippage bps
     (universe.py), +1/+2/+3 cents on entry, double spread, and "real ticks": cents and spread
     scaled by the split/dividend adjustment factor estimated from the data (UNG reverse splits).
  C. Where the money comes from: exit types, the open-pair (yesterday's last bar + today's first),
     volatility terciles, per-year price level, fixed-cent friction and volatility.
  D. The 75-of-78-bars filter: how many days it drops, and what the rule would have done on them.
  E. 5-minute files against 1-minute files (SPY QQQ IWM): price-scale (adjustment basis) agreement,
     extra highs/lows, and the lab's minute replay (manage_m1) with and without rescaling.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import statistics
from datetime import date, datetime, timedelta

ETFS = ("SPY", "QQQ", "IWM", "GLD", "UNG")
MIN_ETFS = ("SPY", "QQQ", "IWM")
YEARS = range(2016, 2025)
VAULT_START = "2025-01-01"
HS = {"SPY": 0.005, "QQQ": 0.005, "IWM": 0.005, "GLD": 0.02, "UNG": 0.005}       # days.cost_bps
LAB_STOP_SLIP_BPS = {"SPY": 1.0, "QQQ": 1.0, "IWM": 1.5, "GLD": 1.5, "UNG": 5.0}  # universe.py, unused by Q60
LAB_RESULT = {"SPY": (350, 6.54), "QQQ": (532, 8.82), "IWM": (646, 10.5), "GLD": (743, 4.56), "UNG": (578, 19.52)}
LAB_MINUTE = {"SPY": (350, 7.0), "QQQ": (532, 9.1), "IWM": (337, 4.9)}
SLOTS, EXIT_SLOT, LAST_SIGNAL_END, CONTEXT_BARS = 78, 77, 66, 40   # 66 = 15:00


# ---------------------------------------------------------------------------------------------- time
def _dst(y: int, m: int, d: int) -> bool:
    """US daylight time in effect on this date (rules since 2007); market hours never touch 2 a.m."""
    if m < 3 or m > 11:
        return False
    if 3 < m < 11:
        return True
    first_sun = 1 + (6 - date(y, m, 1).weekday()) % 7
    return d >= first_sun + 7 if m == 3 else d < first_sun


def et_of(ts: str) -> tuple[str, int]:
    dt = datetime.fromisoformat(ts.strip().replace("Z", "+00:00"))
    off = dt.utcoffset()
    u = dt.replace(tzinfo=None) - (off or timedelta(0))
    g = u - timedelta(hours=5)
    et = u + timedelta(hours=-4 if _dst(g.year, g.month, g.day) else -5)
    return et.date().isoformat(), et.hour * 60 + et.minute


def read_rows(path: str):
    with open(path, newline="") as f:
        r = csv.DictReader(f)
        for row in r:
            day, m = et_of(row["ts"])
            if day >= VAULT_START:
                continue
            yield day, m, float(row["open"]), float(row["high"]), float(row["low"]), float(row["close"])


def year_files(data: str, tf: str, sym: str):
    for y in YEARS:                       # 2016-2024 only: a 2025+ file is never opened
        p = os.path.join(data, tf, sym, f"{y}.csv")
        if os.path.exists(p):
            yield p


# ---------------------------------------------------------------------------------------------- days
class Day:
    __slots__ = ("sym", "day", "o", "h", "l", "c", "bars", "m1", "f")

    def __init__(self, sym, day):
        self.sym, self.day = sym, day
        self.o, self.h, self.l, self.c = ([None] * SLOTS for _ in range(4))
        self.bars = []      # today's 5-minute bars: (slot, o, h, l, c)
        self.m1 = None      # slot -> [(o, h, l, c)] from the 1-minute file
        self.f = 1.0        # estimated adjustment factor (effective tick / $0.01)

    def complete(self):
        return len(self.bars) >= SLOTS - 3

    def open_at(self, slot):
        for s in range(slot, SLOTS):
            if self.o[s] is not None:
                return self.o[s]
        return None


def load_5min(data: str, sym: str) -> list[Day]:
    by: dict[str, Day] = {}
    for p in year_files(data, "5min", sym):
        for day, m, o, h, l, c in read_rows(p):
            s = (m - 570) // 5
            if not 0 <= s < SLOTS:
                continue
            d = by.get(day) or by.setdefault(day, Day(sym, day))
            d.o[s], d.h[s], d.l[s], d.c[s] = o, h, l, c
    days = [by[k] for k in sorted(by)]
    for d in days:
        d.bars = [(s, d.o[s], d.h[s], d.l[s], d.c[s]) for s in range(SLOTS) if d.o[s] is not None]
    return days


def attach_1min(data: str, days: list[Day]) -> int:
    idx = {d.day: d for d in days}
    rows: dict[str, dict[int, list]] = {}
    n = 0
    for p in year_files(data, "1min", days[0].sym if days else ""):
        for day, m, o, h, l, c in read_rows(p):
            if day not in idx:
                continue
            mm = m - 570
            if not 0 <= mm < SLOTS * 5:
                continue
            rows.setdefault(day, {}).setdefault(mm // 5, []).append((mm, o, h, l, c))
            n += 1
    for day, slots in rows.items():
        idx[day].m1 = {s: [r[1:] for r in sorted(v)] for s, v in slots.items()}
    return n


# ------------------------------------------------------------------------------------- tick estimate
def estimate_ticks(days: list[Day]) -> dict:
    """Effective tick per day = smallest gap between distinct prices traded that day. Adjusted
    prices are real prices x a factor f, so the gap is $0.01 x f (f > 1 after a reverse split)."""
    month: dict[str, list[float]] = {}
    for d in days:
        px = sorted({round(x, 6) for b in d.bars for x in b[1:]})
        gaps = [b - a for a, b in zip(px, px[1:]) if b - a >= 0.0004]
        if gaps:
            month.setdefault(d.day[:7], []).append(min(gaps))
    fm = {k: statistics.median(v) / 0.01 for k, v in month.items()}
    for d in days:
        d.f = fm.get(d.day[:7], 1.0)
    years: dict[str, list[float]] = {}
    for k, v in fm.items():
        years.setdefault(k[:4], []).append(v)
    return {y: {"median": round(statistics.median(v), 3), "min": round(min(v), 3), "max": round(max(v), 3)}
            for y, v in sorted(years.items())}


# --------------------------------------------------------------------------------------------- engine
def good(b) -> int:
    _, o, h, l, c = b
    r = h - l
    if r <= 0:
        return 0
    if abs(c - o) < 0.4 * r:
        return 0
    if c > o and (c - l) >= 2 / 3 * r:
        return 1
    if c < o and (h - c) >= 2 / 3 * r:
        return -1
    return 0


def context(days: list[Day], n: int):
    chain, p = [], n - 1
    while p >= 0 and sum(len(days[x].bars) for x in chain) < CONTEXT_BARS:
        chain.append(p)
        p -= 1
    ctx = []
    for x in reversed(chain):
        ctx += days[x].bars
    t0 = len(ctx)
    ctx += days[n].bars
    r20, run = [], 0.0
    for i, b in enumerate(ctx):
        run += b[2] - b[3]
        if i >= 20:
            run -= ctx[i - 20][2] - ctx[i - 20][3]
        r20.append(run / min(i + 1, 20))
    return ctx, t0, r20


def q60(days: list[Day], n: int, tick: float):
    """brooks_more.q60: the first climax pair's first signal, or None."""
    ctx, t0, r20 = context(days, n)
    N = len(ctx)

    def ok(i):
        return i >= t0 and ctx[i][0] < LAST_SIGNAL_END and i + 1 < N

    for j in range(max(t0, 21), N - 2):
        if not ok(j):
            break
        a, b = ctx[j - 1], ctx[j]
        if not all(x[2] - x[3] >= 2 * r20[j - 2] for x in (a, b)):
            continue
        if (a[4] - a[1]) * (b[4] - b[1]) >= 0:
            continue
        hi, lo = max(a[2], b[2]), min(a[3], b[3])
        mid = (hi + lo) / 2
        for i in range(j + 2, min(j + 25, N)):
            if not ok(i):
                break
            g, r = good(ctx[i]), r20[i]
            x = ctx[i]
            info = {"j_open_pair": j == t0, "r20": r, "close": x[4], "pair_range": hi - lo, "sig_slot": x[0]}
            if g == -1 and x[2] >= hi - 0.25 * r:
                return (i - t0, -1, x[3] - tick, hi + tick, mid, info)
            if g == 1 and x[3] <= lo + 0.25 * r:
                return (i - t0, 1, x[2] + tick, lo - tick, mid, info)
        return None
    return None


def fill(d: Day, si: int, side: int, trig: float, stop: float, slip: float):
    bars = d.bars
    last = min(si + 1, len(bars) - 1)
    for t in range(bars[si + 1][0], min(bars[last][0] + 1, EXIT_SLOT)):
        if d.h[t] is None:
            continue
        if side > 0 and d.h[t] >= trig:
            return t, max(trig + slip, d.o[t]), d.o[t] >= trig + slip
        if side < 0 and d.l[t] <= trig:
            return t, min(trig - slip, d.o[t]), d.o[t] <= trig - slip
    return None


def manage(d: Day, t0: int, side: int, stop: float, target: float, slip: float, cap: bool):
    for t in range(t0, EXIT_SLOT):
        if d.h[t] is None:
            continue
        o, h, lo = d.o[t], d.h[t], d.l[t]
        if (side > 0 and lo <= stop) or (side < 0 and h >= stop):
            kind = "stop_entry_bar" if t == t0 else "stop_later"
            if side > 0:
                return t, (stop - slip if t == t0 else min(stop - slip, o)), kind
            return t, (stop + slip if t == t0 else max(stop + slip, o)), kind
        if t == t0:
            continue
        if (side > 0 and h >= target + slip) or (side < 0 and lo <= target - slip):
            px = target if cap else (max(target, o) if side > 0 else min(target, o))
            return t, px, ("target_beyond" if px != target else "target")
    return EXIT_SLOT, d.open_at(EXIT_SLOT), "close_1555"


def run_rule(days: list[Day], sym: str, v: dict) -> list[dict]:
    """One ETF, one variant. v: tick, slip, hs_mult, cap, real_tick, entry_extra, stop_bps, incomplete."""
    out = []
    for n, d in enumerate(days):
        inc = not d.complete()
        if inc and not v.get("incomplete"):
            continue
        k = d.f if v.get("real_tick") else 1.0
        tick, slip = v.get("tick", 0.01) * k, v.get("slip", 0.01) * k
        hs = HS[sym] * v.get("hs_mult", 1.0) * k
        sg = q60(days, n, tick)
        if not sg:
            continue
        si, side, trig, stop, mid, info = sg
        if si + 1 >= len(d.bars):
            continue
        fl = fill(d, si, side, trig, stop, slip + v.get("entry_extra", 0.0) * k)
        if not fl:
            continue
        t0, entry, at_open = fl
        if abs(entry - stop) <= 0 or (mid - entry) * side <= 0:
            continue
        wrong = (stop - entry) * side > 0      # the protective stop sits on the profit side of the entry
        if wrong and v.get("skip_wrong_stop"):
            continue
        x, px, kind = manage(d, t0, side, stop, mid, slip, v.get("cap", False))
        if not px:
            continue
        gross = side * (px - entry) / entry * 1e4
        cost = 2 * hs / entry * 1e4
        sb = v.get("stop_bps", 0.0)
        cost += sb + (sb if kind.startswith("stop") else 0.0)
        beyond = side * (px - mid) / entry * 1e4 if kind == "target_beyond" else 0.0
        out.append({"day": d.day, "year": d.day[:4], "side": side, "t0": t0, "x": x, "entry": entry, "exit": px,
                    "gross": gross, "net": gross - cost, "kind": kind, "open_pair": info["j_open_pair"],
                    "r20_bps": info["r20"] / info["close"] * 1e4, "price": entry, "at_open": at_open,
                    "beyond_bps": beyond, "incomplete": inc, "wrong_stop": wrong, "trig": trig, "stop": stop, "mid": mid,
                    "f": d.f, "fixed_cents_bps": (0.02 + 2 * HS[sym]) / entry * 1e4})
    return out


# -------------------------------------------------------------------------------------- minute replay
def manage_m1(d: Day, slot0, side, trig, stop, target, slip=0.01, cap=False, scale=1.0):
    """brooks_more.manage_m1, optionally with minute prices multiplied by ``scale``."""
    mins = d.m1 or {}
    entry = None
    for t in range(slot0, EXIT_SLOT):
        rows = mins.get(t)
        if not rows:
            return None, "no_minute_rows"
        for o, h, lo, _c in rows:
            o, h, lo = o * scale, h * scale, lo * scale
            if entry is None:
                if (side > 0 and h >= trig) or (side < 0 and lo <= trig):
                    entry = max(trig + slip, o) if side > 0 else min(trig - slip, o)
                    if (side > 0 and lo <= stop) or (side < 0 and h >= stop):
                        return (slot0, t, entry, stop - slip if side > 0 else stop + slip), "stop"
                continue
            if (side > 0 and lo <= stop) or (side < 0 and h >= stop):
                return (slot0, t, entry, min(stop - slip, o) if side > 0 else max(stop + slip, o)), "stop"
            if (side > 0 and h >= target + slip) or (side < 0 and lo <= target - slip):
                px = target if cap else (max(target, o) if side > 0 else min(target, o))
                return (slot0, t, entry, px), "target"
        if entry is None:
            return None, "no_entry_in_minutes"
    px = d.open_at(EXIT_SLOT)
    return ((slot0, EXIT_SLOT, entry, px), "close") if entry is not None and px else (None, "no_exit")


def day_scale(d: Day) -> float | None:
    """Median of 5-minute close / last 1-minute close of the same slot (1.0 when both files agree)."""
    if not d.m1:
        return None
    r = [d.c[s] / rows[-1][3] for s, rows in d.m1.items() if d.c[s] and rows and rows[-1][3]]
    return statistics.median(r) if r else None


def compare_bars(days: list[Day]) -> dict:
    out: dict[str, dict] = {}
    for d in days:
        if not d.m1:
            continue
        y = out.setdefault(d.day[:4], {"bars": 0, "no_minutes": 0, "ratio": [], "scale_off": 0,
                                        "extra_high": 0, "extra_low": 0, "open_diff": 0})
        sc = day_scale(d) or 1.0
        y["ratio"].append(sc)
        for s, o, h, l, c in d.bars:
            rows = d.m1.get(s)
            y["bars"] += 1
            if not rows:
                y["no_minutes"] += 1
                continue
            mh, ml = max(r[1] for r in rows) * sc, min(r[2] for r in rows) * sc
            if abs(c / (rows[-1][3] or c) - 1) > 2e-4:
                y["scale_off"] += 1
            if h > mh + 0.0051:
                y["extra_high"] += 1
            if l < ml - 0.0051:
                y["extra_low"] += 1
            if abs(o - rows[0][0] * sc) > 0.0051:
                y["open_diff"] += 1
    res = {}
    for k, y in sorted(out.items()):
        b = max(y["bars"], 1)
        res[k] = {"bars": y["bars"], "median_scale_5min_over_1min": round(statistics.median(y["ratio"]), 6),
                  "min_scale": round(min(y["ratio"]), 6), "max_scale": round(max(y["ratio"]), 6),
                  "pct_bars_no_minutes": round(100 * y["no_minutes"] / b, 3),
                  "pct_close_mismatch_gt_2bp": round(100 * y["scale_off"] / b, 3),
                  "pct_5min_high_above_minutes": round(100 * y["extra_high"] / b, 3),
                  "pct_5min_low_below_minutes": round(100 * y["extra_low"] / b, 3),
                  "pct_open_mismatch": round(100 * y["open_diff"] / b, 3)}
    return res


def minute_replay(days: list[Day], sym: str, trades: list[dict], cap=False, rescale=False) -> dict:
    idx = {d.day: d for d in days}
    kept, why = [], {}
    for t in trades:
        d = idx[t["day"]]
        if not d.m1:
            why["no_minute_day"] = why.get("no_minute_day", 0) + 1
            continue
        sc = 1.0
        if rescale:
            sc = day_scale(d) or 1.0
        m, reason = manage_m1(d, t["t0"], t["side"], t["trig"], t["stop"], t["mid"], cap=cap, scale=sc)
        if m is None:
            why[reason] = why.get(reason, 0) + 1
            continue
        _, _, e, px = m
        net = t["side"] * (px - e) / e * 1e4 - 2 * HS[sym] / e * 1e4
        kept.append({"year": t["year"], "net": net, "five_net": t["net"], "wrong": t["wrong_stop"]})
    ok = [k for k in kept if not k["wrong"]]
    return {"trades": len(kept), "dropped": why, **summ(kept),
            "without_wrong_side_stops": {"n": len(ok), "net_per_trade": round(statistics.fmean([k["net"] for k in ok]), 2) if ok else None},
            "same_trades_5min_net_per_trade": round(statistics.fmean([k["five_net"] for k in kept]), 2) if kept else None}


# ------------------------------------------------------------------------------------------- summary
def summ(tr: list[dict]) -> dict:
    if not tr:
        return {"n": 0, "net_per_trade": 0.0, "win": 0.0, "t": 0.0, "years": {}}
    nets = [t["net"] for t in tr]
    sd = statistics.pstdev(nets) if len(nets) > 1 else 0.0
    yrs: dict[str, list[float]] = {}
    for t in tr:
        yrs.setdefault(t["year"], []).append(t["net"])
    return {"n": len(tr), "net_per_trade": round(statistics.fmean(nets), 2),
            "win": round(sum(1 for x in nets if x > 0) / len(nets), 3),
            "t": round(statistics.fmean(nets) / sd * math.sqrt(len(nets)), 2) if sd else 0.0,
            "years": {y: {"n": len(v), "net_per_trade": round(statistics.fmean(v), 2), "total": round(sum(v), 1)}
                      for y, v in sorted(yrs.items())}}


def breakdown(tr: list[dict]) -> dict:
    out = {}
    tot = sum(t["net"] for t in tr) or 1.0
    for k in ("stop_entry_bar", "stop_later", "target", "target_beyond", "close_1555"):
        s = [t for t in tr if t["kind"] == k]
        out[k] = {"n": len(s), "pct": round(100 * len(s) / max(len(tr), 1), 1),
                  "net_total": round(sum(t["net"] for t in s), 1),
                  "share_of_total_net_pct": round(100 * sum(t["net"] for t in s) / tot, 1)}
    w = [t for t in tr if t["wrong_stop"]]
    out["wrong_side_stop"] = {"n": len(w), "pct": round(100 * len(w) / max(len(tr), 1), 1),
                              "net_total": round(sum(t["net"] for t in w), 1),
                              "share_of_total_net_pct": round(100 * sum(t["net"] for t in w) / tot, 1),
                              "net_per_trade": round(statistics.fmean([t["net"] for t in w]), 2) if w else None,
                              "win": round(sum(1 for t in w if t["net"] > 0) / len(w), 3) if w else None,
                              "rest_net_per_trade": round(statistics.fmean([t["net"] for t in tr if not t["wrong_stop"]]), 2)
                              if len(w) < len(tr) else None,
                              "by_year": {y: sum(1 for t in w if t["year"] == y) for y in sorted({t["year"] for t in tr})}}
    out["beyond_target_bonus_bps_total"] = round(sum(t["beyond_bps"] for t in tr), 1)
    out["beyond_target_bonus_share_of_net_pct"] = round(100 * sum(t["beyond_bps"] for t in tr) / tot, 1)
    out["entry_filled_at_bar_open_pct"] = round(100 * sum(1 for t in tr if t["at_open"]) / max(len(tr), 1), 1)
    op = [t for t in tr if t["open_pair"]]
    out["open_pair"] = {"n": len(op), "pct": round(100 * len(op) / max(len(tr), 1), 1),
                        "net_per_trade": round(statistics.fmean([t["net"] for t in op]), 2) if op else None,
                        "rest_net_per_trade": round(statistics.fmean([t["net"] for t in tr if not t["open_pair"]]), 2)
                        if len(op) < len(tr) else None}
    holds = [(t["x"] - t["t0"]) for t in tr]
    out["exit_in_entry_bar_or_next_pct"] = round(100 * sum(1 for h in holds if h <= 1) / max(len(tr), 1), 1)
    return out


def vol_terciles(tr: list[dict]) -> dict:
    if len(tr) < 9:
        return {}
    s = sorted(tr, key=lambda t: t["r20_bps"])
    k = len(s) // 3
    parts = {"low": s[:k], "mid": s[k:2 * k], "high": s[2 * k:]}
    return {name: {"n": len(p), "r20_bps_median": round(statistics.median(t["r20_bps"] for t in p), 2),
                   "net_per_trade": round(statistics.fmean(t["net"] for t in p), 2),
                   "gross_per_trade": round(statistics.fmean(t["gross"] for t in p), 2)} for name, p in parts.items()}


def per_year_context(tr: list[dict], days: list[Day]) -> dict:
    out = {}
    for y in sorted({d.day[:4] for d in days}):
        t = [x for x in tr if x["year"] == y]
        dd = [d for d in days if d.day[:4] == y and d.bars]
        out[y] = {"trades": len(t), "sessions": len(dd),
                  "median_adj_price": round(statistics.median(d.c[d.bars[-1][0]] for d in dd), 2) if dd else None,
                  "fixed_cents_friction_bps": round(statistics.fmean(x["fixed_cents_bps"] for x in t), 2) if t else None,
                  "median_r20_bps_at_signal": round(statistics.median(x["r20_bps"] for x in t), 2) if t else None,
                  "net_per_trade": round(statistics.fmean(x["net"] for x in t), 2) if t else None,
                  "gross_per_trade": round(statistics.fmean(x["gross"] for x in t), 2) if t else None}
    return out


def completeness(days: list[Day], inc_trades: list[dict]) -> dict:
    out = {}
    for y in sorted({d.day[:4] for d in days}):
        dd = [d for d in days if d.day[:4] == y]
        it = [t for t in inc_trades if t["year"] == y and t["incomplete"]]
        out[y] = {"sessions": len(dd), "78_bars": sum(1 for d in dd if len(d.bars) == 78),
                  "75_to_77": sum(1 for d in dd if 75 <= len(d.bars) < 78),
                  "under_75_dropped": sum(1 for d in dd if len(d.bars) < 75),
                  "under_75_with_bars_to_14_55": sum(1 for d in dd if len(d.bars) < 75 and d.o[65] is not None),
                  "trades_on_dropped_days": len(it),
                  "net_total_on_dropped_days": round(sum(t["net"] for t in it), 1)}
    return out


# ------------------------------------------------------------------------------------------------ main
VARIANTS = {
    "base (lab rules)": {},
    "target capped at target": {"cap": True},
    "lab stop slippage bps added": {"stop_bps": None},
    "+1 cent on entry": {"entry_extra": 0.01},
    "+2 cents on entry": {"entry_extra": 0.02},
    "+3 cents on entry": {"entry_extra": 0.03},
    "double spread": {"hs_mult": 2.0},
    "real ticks (cents x adjustment factor)": {"real_tick": True},
    "real ticks + lab stop slippage + capped target": {"real_tick": True, "stop_bps": None, "cap": True},
    "no cent frictions (tick, slip, spread = 0)": {"tick": 0.0, "slip": 0.0, "hs_mult": 0.0},
    "FIX: skip trades whose stop is on the profit side": {"skip_wrong_stop": True},
    "FIX + capped target": {"skip_wrong_stop": True, "cap": True},
    "FIX + real ticks + lab stop slippage + capped target": {"skip_wrong_stop": True, "real_tick": True,
                                                              "stop_bps": None, "cap": True},
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--etfs", default=",".join(ETFS))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res: dict = {"note": "design years 2016-2024 only; no 2025+ file opened", "etfs": {}}
    for sym in [s for s in a.etfs.split(",") if s]:
        days = load_5min(a.data, sym)
        if not days:
            res["etfs"][sym] = {"error": "no 5-minute data"}
            continue
        r: dict = {"sessions": len(days), "first": days[0].day, "last": days[-1].day}
        r["effective_tick_factor_by_year"] = estimate_ticks(days)
        r["variants"] = {}
        base = None
        for name, v in VARIANTS.items():
            v = dict(v)
            if v.get("stop_bps", 0) is None:
                v["stop_bps"] = LAB_STOP_SLIP_BPS[sym]
            tr = run_rule(days, sym, v)
            s = summ(tr)
            r["variants"][name] = s
            if name.startswith("base"):
                base = tr
        exp = LAB_RESULT.get(sym)
        r["reproduction"] = {"lab_trades": exp[0], "lab_net_per_trade": exp[1],
                             "ours_trades": len(base), "ours_net_per_trade": r["variants"]["base (lab rules)"]["net_per_trade"],
                             "match": bool(base) and len(base) == exp[0]
                             and abs(r["variants"]["base (lab rules)"]["net_per_trade"] - exp[1]) < 0.06}
        r["where_the_money_comes_from"] = breakdown(base)
        r["volatility_terciles"] = vol_terciles(base)
        r["by_year_context"] = per_year_context(base, days)
        inc = run_rule(days, sym, {"incomplete": True})
        r["day_completeness_filter"] = completeness(days, inc)
        if sym in MIN_ETFS:
            nmin = attach_1min(a.data, days)
            if nmin:
                r["minute"] = {"rows": nmin, "days_with_minutes": sum(1 for d in days if d.m1),
                               "bars_5min_vs_1min": compare_bars(days),
                               "lab_replay": minute_replay(days, sym, base),
                               "lab_replay_minutes_rescaled_to_5min": minute_replay(days, sym, base, rescale=True),
                               "replay_rescaled_target_capped": minute_replay(days, sym, base, cap=True, rescale=True),
                               "lab_reported": {"trades": LAB_MINUTE[sym][0], "net_per_trade": LAB_MINUTE[sym][1]}}
                for d in days:
                    d.m1 = None
        res["etfs"][sym] = r
        del days
    with open(os.path.join(a.out, "audit-results.json"), "w") as f:
        json.dump(res, f, indent=1)
    with open(os.path.join(a.out, "audit-measures.md"), "w") as f:
        f.write(report(res))
    print(report(res))
    return 0


def report(res: dict) -> str:
    L = ["# Q60f_5 flaw-hunt measures (design years 2016-2024 only)", "",
         "Net bps a trade after the lab's costs unless stated. Same signals in every row; only fills and costs change.", "",
         "## Reproduction and harsher fills", "",
         "| ETF | Lab: trades, net | Ours: trades, net | Variant | Trades | Net bps a trade | Win | t |",
         "|---|---|---|---|---|---|---|---|"]
    for sym, r in res["etfs"].items():
        if "error" in r:
            L.append(f"| {sym} | {r['error']} |  |  |  |  |  |  |")
            continue
        rp = r["reproduction"]
        first = True
        for name, s in r["variants"].items():
            lab = f"{rp['lab_trades']}, {rp['lab_net_per_trade']}" if first else ""
            ours = f"{rp['ours_trades']}, {rp['ours_net_per_trade']} ({'match' if rp['match'] else 'NO MATCH'})" if first else ""
            L.append(f"| {sym if first else ''} | {lab} | {ours} | {name} | {s['n']} | {s['net_per_trade']} | {s['win']} | {s['t']} |")
            first = False
    L += ["", "## Effective tick factor (adjusted price step / $0.01) by year", "",
          "A factor of 4 means the data's prices are 4x the traded prices (a 1-for-4 reverse split adjusted back): "
          "the lab's $0.01 ticks and $0.005 half-spread are then a quarter of the real ones.", ""]
    for sym, r in res["etfs"].items():
        if "error" in r:
            continue
        L.append(f"- {sym}: " + ", ".join(f"{y} {v['median']} ({v['min']}-{v['max']})"
                                          for y, v in r["effective_tick_factor_by_year"].items()))
    L += ["", "## Where the money comes from (base rules)", ""]
    for sym, r in res["etfs"].items():
        if "error" in r:
            continue
        b = r["where_the_money_comes_from"]
        ws = b["wrong_side_stop"]
        L.append(f"- {sym}: STOP ON THE PROFIT SIDE OF THE ENTRY: {ws['n']} trades ({ws['pct']}%), {ws['net_per_trade']} bps a trade, "
                 f"win {ws['win']}, {ws['share_of_total_net_pct']}% of all net bps; the other trades {ws['rest_net_per_trade']} bps a trade. "
                 f"By year: {ws['by_year']}")
        L.append(f"- {sym}: exits " + "; ".join(f"{k} {b[k]['pct']}% ({b[k]['share_of_total_net_pct']}% of net)"
                                                  for k in ("stop_entry_bar", "stop_later", "target", "target_beyond", "close_1555"))
                 + f". Bonus from exiting beyond the target at a bar open: {b['beyond_target_bonus_bps_total']} bps "
                 f"({b['beyond_target_bonus_share_of_net_pct']}% of net). Entry filled at a bar open: "
                 f"{b['entry_filled_at_bar_open_pct']}%. Open pair (yesterday's last bar + today's first): "
                 f"{b['open_pair']['pct']}% of trades, {b['open_pair']['net_per_trade']} bps a trade vs "
                 f"{b['open_pair']['rest_net_per_trade']} for the rest.")
        vt = r["volatility_terciles"]
        if vt:
            L.append(f"  - By volatility at the signal (20-bar average range in bps): " + "; ".join(
                f"{k} {v['r20_bps_median']} bps -> net {v['net_per_trade']}" for k, v in vt.items()))
    L += ["", "## By year: price level, fixed-cent friction, volatility, result", "",
          "| ETF | Year | Trades | Median adj. price | Fixed-cent friction bps | Median R20 bps | Gross | Net |",
          "|---|---|---|---|---|---|---|---|"]
    for sym, r in res["etfs"].items():
        if "error" in r:
            continue
        for y, v in r["by_year_context"].items():
            L.append(f"| {sym} | {y} | {v['trades']} | {v['median_adj_price']} | {v['fixed_cents_friction_bps']} | "
                     f"{v['median_r20_bps_at_signal']} | {v['gross_per_trade']} | {v['net_per_trade']} |")
    L += ["", "## The 75-of-78-bars filter", "",
          "| ETF | Year | Sessions | 78 bars | 75-77 | Dropped (<75) | Dropped with bars to 14:55 | Trades the rule would take there | Their net bps |",
          "|---|---|---|---|---|---|---|---|---|"]
    for sym, r in res["etfs"].items():
        if "error" in r:
            continue
        for y, v in r["day_completeness_filter"].items():
            L.append(f"| {sym} | {y} | {v['sessions']} | {v['78_bars']} | {v['75_to_77']} | {v['under_75_dropped']} | "
                     f"{v['under_75_with_bars_to_14_55']} | {v['trades_on_dropped_days']} | {v['net_total_on_dropped_days']} |")
    L += ["", "## 5-minute files against 1-minute files", ""]
    for sym, r in res["etfs"].items():
        m = r.get("minute") if isinstance(r, dict) else None
        if not m:
            continue
        L.append(f"### {sym}")
        L.append("")
        L.append("| Year | Bars | Median 5m/1m price scale | Min | Max | % bars no minutes | % close mismatch > 2 bp | "
                 "% 5m high above minutes | % 5m low below minutes |")
        L.append("|---|---|---|---|---|---|---|---|---|")
        for y, v in m["bars_5min_vs_1min"].items():
            L.append(f"| {y} | {v['bars']} | {v['median_scale_5min_over_1min']} | {v['min_scale']} | {v['max_scale']} | "
                     f"{v['pct_bars_no_minutes']} | {v['pct_close_mismatch_gt_2bp']} | {v['pct_5min_high_above_minutes']} | "
                     f"{v['pct_5min_low_below_minutes']} |")
        L.append("")
        for name in ("lab_replay", "lab_replay_minutes_rescaled_to_5min", "replay_rescaled_target_capped"):
            v = m[name]
            L.append(f"- {name}: {v['trades']} trades, net {v['net_per_trade']} bps a trade (same trades on 5-min: "
                     f"{v['same_trades_5min_net_per_trade']}), win {v['win']}, dropped {v['dropped']}; without profit-side "
                     f"stops {v['without_wrong_side_stops']}; by year "
                     + ", ".join(f"{y} {w['total']:+.0f}" for y, w in v["years"].items()))
        L.append(f"- lab reported: {m['lab_reported']}")
        L.append("")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    raise SystemExit(main())
