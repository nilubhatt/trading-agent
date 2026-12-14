"""Round 2 of Al Brooks's written setups (knowledge-base/courses/brooks-trading-course/rules.md,
section 7 order), on 5-minute bars. Every "Ours" number is the one written in that page before any
test; nothing here was tuned on results.

Ids start with Q (Brooks round 2) so they never mix with round 1 (B1-B9) or the opening rules (O1-O5):
- Q14: failed breakout of yesterday's high (low), second entry, 2x target.
- Q20: trend from the open: big good signal bar in bars 1-3 in bar 1's way; stop beyond the day's
  other extreme; 2x target (f) or hold to 15:55 to let it run (h, Nil's default exit).
- Q21: opening climax reversal on a gap day at the EMA or yesterday's high/low; 2x target.
- Q31: trading-range daily context, middle third: fade a rally of half a daily ATR back to the open
  (f) or 2x target (r).
- Q50: first touch of the EMA after 20 bars away: stop entry with the trend; target the trend
  extreme (f) or 2x (r).
- Q75: one bracket swing a day in the first two hours, on the side with more good signal bars;
  target 0.20% (f) or 2x (r).
B12 (18-bar breakout) is already tested as O1, and B30 (gap-day EMA flag) waits for round 3.

Fills, stops and targets use round 1's mechanics (brooks._fill, brooks.manage): stop orders 1 cent
worse, targets need a trade 1 cent through, the stop first when both fall in one bar, flat at 15:55.
Scan forms (s) take the first signal's way at the next bar's open and hold to 15:55.
"""

from __future__ import annotations

from .brooks import TICK, Ctx, Sig, _fill, _good, manage
from .days import EXIT_SLOT, Day

SOURCE = "Al Brooks, written setups round 2 (rules.md section 7)"
TF = 5


def _ctx(d: Day) -> Ctx:
    cache = d.__dict__.setdefault("_bx_ctx", {})
    if "c" not in cache:
        cache["c"] = Ctx(d, TF)
    return cache["c"]


def _today(c: Ctx, i: int) -> int:
    return i - c.t0


def _sig(c: Ctx, i: int, side: int, stop: float, bars: int = 1) -> Sig:
    x = c.b[i]
    trig = x.high + TICK if side > 0 else x.low - TICK
    return Sig(i - c.t0, side, trig, stop, bars)


def _daily_tr(d: Day) -> bool:
    """Trading-range daily context: in the last 10 daily bars, >= 5 with body <= 40% of range, or the
    daily direction alternates >= 6 times."""
    p = d.prior[-10:]
    if len(p) < 10:
        return False
    small = sum(1 for b in p if b["high"] > b["low"] and abs(b["close"] - b["open"]) <= 0.4 * (b["high"] - b["low"]))
    dirs = [1 if b["close"] > b["open"] else -1 for b in p]
    alt = sum(1 for a, b in zip(dirs, dirs[1:]) if a != b)
    return small >= 5 or alt >= 6


# -- setups: each returns [(Sig, target kind, target value or None)] for the day -------------------
def bx14(d: Day):
    c = _ctx(d)
    if not d.prior:
        return []
    yh, yl = d.prior[-1]["high"], d.prior[-1]["low"]
    out = []
    for side, lvl in ((-1, yh), (1, yl)):
        beyond = (lambda x: x.high >= lvl + TICK) if side < 0 else (lambda x: x.low <= lvl - TICK)
        back = (lambda x: x.close < lvl) if side < 0 else (lambda x: x.close > lvl)
        state, fail_bar = 0, None
        for i in range(c.t0, min(c.t0 + 40, len(c.b))):
            x = c.b[i]
            if not c.ok_signal(i):
                break
            if state == 0 and beyond(x):
                state = 1
                if back(x) and (x.close - x.open) * side > 0:
                    state, fail_bar = 2, x
                continue
            if state == 1 and back(x) and (x.close - x.open) * side > 0:
                state, fail_bar = 2, x
                continue
            if state == 2 and (beyond(x) or (side < 0 and x.high > fail_bar.high) or (side > 0 and x.low < fail_bar.low)):
                state = 3
                if not (c.good[i] == side and back(x)):
                    continue
            if state == 3 and c.good[i] == side and back(x):
                stop = x.high + TICK if side < 0 else x.low - TICK
                out.append((_sig(c, i, side, stop), "2r", None))
                break
    return out


def bx20(d: Day, kind: str):
    c = _ctx(d)
    if len(c.b) < c.t0 + 4:
        return []
    b1 = c.b[c.t0]
    way = 1 if b1.close > b1.open else -1 if b1.close < b1.open else 0
    if not way:
        return []
    for i in range(c.t0, c.t0 + 3):
        x = c.b[i]
        if c.good[i] == way and x.high - x.low >= 1.5 * c.r20[i - 1]:
            lo = min(c.L[c.t0:i + 1])
            hi = max(c.H[c.t0:i + 1])
            stop = lo - TICK if way > 0 else hi + TICK
            return [(_sig(c, i, way, stop), kind, None)]
    return []


def bx21(d: Day):
    c = _ctx(d)
    pc, o = d.prev_close, d.first_open
    if not pc or not o or o == pc or not d.prior:
        return []
    gap = 1 if o > pc else -1
    yh, yl = d.prior[-1]["high"], d.prior[-1]["low"]
    out = []
    for way in (gap, -gap):   # the climax leg can run either way on a gap day
        run = 0
        good = 0
        start = None
        for i in range(c.t0, min(c.t0 + 24, len(c.b))):
            x = c.b[i]
            trend = (x.close - x.open) * way > 0
            if trend:
                if run == 0:
                    start = i
                run += 1
                good += c.good[i] == way
                continue
            if run >= 3 and good >= 2 and _today(c, i - 1) >= 2:
                e = i - 1
                move = (c.b[e].close - c.b[start].open) * way
                ext = c.H[e] if way > 0 else c.L[e]
                near = min(abs(ext - c.ema[e]), abs(ext - (yh if way > 0 else yl)))
                if move >= 2 * c.r20[start] and near <= 0.5 * c.r20[e]:
                    for k in range(i, min(i + 6, len(c.b))):
                        if not c.ok_signal(k):
                            break
                        if c.good[k] == -way:
                            xt = max(c.H[start:k + 1]) if way > 0 else min(c.L[start:k + 1])
                            stop = xt + TICK if way > 0 else xt - TICK
                            out.append((_sig(c, k, -way, stop), "2r", None))
                            break
                    if out:
                        return out
            run, good, start = 0, 0, None
    return out


def bx31(d: Day, kind: str):
    if not _daily_tr(d):
        return []
    c = _ctx(d)
    o, atr = d.first_open, d.atr(20)
    if not o or not atr:
        return []
    for i in range(c.t0 + 26, min(c.t0 + 52, len(c.b))):
        if not c.ok_signal(i):
            break
        hi, lo = max(c.H[c.t0:i + 1]), min(c.L[c.t0:i + 1])
        x = c.b[i]
        if hi - o >= 0.5 * atr and c.good[i] == -1 and hi - x.high <= 0.5 * c.r20[i]:
            return [(_sig(c, i, -1, hi + TICK), kind, o)]
        if o - lo >= 0.5 * atr and c.good[i] == 1 and x.low - lo <= 0.5 * c.r20[i]:
            return [(_sig(c, i, 1, lo - TICK), kind, o)]
    return []


def bx50(d: Day, kind: str):
    c = _ctx(d)
    for i in range(max(c.t0, 21), len(c.b)):
        if not c.ok_signal(i):
            break
        for side in (1, -1):
            away = c.L[i - 20:i] if side > 0 else c.H[i - 20:i]
            em = c.ema[i - 20:i]
            ok = all(a > e for a, e in zip(away, em)) if side > 0 else all(a < e for a, e in zip(away, em))
            touch = c.L[i] <= c.ema[i] if side > 0 else c.H[i] >= c.ema[i]
            if ok and touch:
                ext = max(c.H[i - 20:i + 1]) if side > 0 else min(c.L[i - 20:i + 1])
                stop = c.L[i] - TICK if side > 0 else c.H[i] + TICK
                return [(_sig(c, i, side, stop, 3), kind, ext)]
    return []


def bx75(d: Day, kind: str):
    c = _ctx(d)
    bull = bear = 0
    for i in range(c.t0, min(c.t0 + 24, len(c.b))):
        if not c.ok_signal(i):
            break
        g = c.good[i]
        bull += g == 1
        bear += g == -1
        side = 1 if bull > bear else -1 if bear > bull else g
        if g and g == side:
            x = c.b[i]
            stop = x.low - TICK if side > 0 else x.high + TICK
            return [(_sig(c, i, side, stop), kind, None)]
    return []


# -- forms -----------------------------------------------------------------------------------------
def _target(kind: str, side: int, entry: float, stop: float, val):
    risk = abs(entry - stop)
    if kind == "2r":
        return entry + side * 2 * risk
    if kind == "hold":
        return None
    if kind == "pct20":
        t = entry * (1 + side * 0.002)
        return None if risk > abs(t - entry) else t
    if kind in ("open", "ext"):
        if val is None or (val - entry) * side <= 0:
            return None
        return val
    raise ValueError(kind)


def full(setup):
    def f(d: Day):
        bars = d.tf(TF)
        trades = []
        fills = []
        for s, kind, val in setup(d):
            if s.i + 1 < len(bars):
                fl = _fill(d, bars, s)
                if fl:
                    fills.append((fl[0], s.i, fl, kind, val))
        for _, _, fl, kind, val in sorted(fills, key=lambda x: (x[0], x[1])):   # the first order to fill
            t0, side, entry, stop = fl
            if abs(entry - stop) <= 0:
                continue
            if kind == "pct20" and _target(kind, side, entry, stop, val) is None:
                continue   # Q75: skip when the risk is bigger than the 0.20% target
            if kind in ("open", "ext") and _target(kind, side, entry, stop, val) is None:
                continue   # the target is already behind the entry
            x, px = manage(d, t0, side, stop, _target(kind, side, entry, stop, val))
            if px is not None:
                trades.append((side, t0, x, entry, px))
            break   # one trade a day per rule (Ours)
        return trades or None
    return f


def scan(setup):
    def f(d: Day):
        bars = d.tf(TF)
        for s, _, _ in sorted(setup(d), key=lambda x: x[0].i):   # the earliest signal
            if s.i + 1 < len(bars) and bars[s.i + 1].start < EXIT_SLOT:
                return s.side, bars[s.i + 1].start, EXIT_SLOT
        return None
    return f


RULES = {
    "Q14s": ("Yesterday's high (low) breakout fails twice: fade it; next bar's open, hold to 15:55", scan(bx14)),
    "Q14f": ("Yesterday's high (low) breakout fails twice: stop entry, stop past the signal bar, 2x target", full(bx14)),
    "Q20s": ("Trend from the open: big good signal bar in bars 1-3 its way; next bar's open, hold to 15:55", scan(lambda d: bx20(d, "2r"))),
    "Q20f": ("Trend from the open: stop entry, stop past the day's other extreme, 2x target", full(lambda d: bx20(d, "2r"))),
    "Q20h": ("Trend from the open: stop entry, stop past the day's other extreme, let it run to 15:55", full(lambda d: bx20(d, "hold"))),
    "Q21s": ("Opening climax at the EMA or yesterday's high (low) on a gap day: fade it; hold to 15:55", scan(bx21)),
    "Q21f": ("Opening climax reversal on a gap day: stop entry, stop past the climax extreme, 2x target", full(bx21)),
    "Q31s": ("Trading-range daily: midday move of half a daily ATR from the open: fade it; hold to 15:55", scan(lambda d: bx31(d, "open"))),
    "Q31f": ("Trading-range daily: fade a midday move back to the open, stop past the day's extreme", full(lambda d: bx31(d, "open"))),
    "Q31r": ("Trading-range daily: fade a midday move, stop past the day's extreme, 2x target", full(lambda d: bx31(d, "2r"))),
    "Q50s": ("First EMA touch after 20 bars away: with the trend; next bar's open, hold to 15:55", scan(lambda d: bx50(d, "ext"))),
    "Q50f": ("First EMA touch after 20 bars away: stop entry, stop past the pullback, target the trend extreme", full(lambda d: bx50(d, "ext"))),
    "Q50r": ("First EMA touch after 20 bars away: stop entry, stop past the pullback, 2x target", full(lambda d: bx50(d, "2r"))),
    "Q75s": ("One swing a day in the first two hours, side with more good signal bars; hold to 15:55", scan(lambda d: bx75(d, "pct20"))),
    "Q75f": ("One swing a day in the first two hours: stop entry, stop past the signal bar, 0.20% target", full(lambda d: bx75(d, "pct20"))),
    "Q75r": ("One swing a day in the first two hours: stop entry, stop past the signal bar, 2x target", full(lambda d: bx75(d, "2r"))),
}
FULL = {k for k in RULES if not k.endswith("s")}
