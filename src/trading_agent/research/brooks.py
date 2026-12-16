"""Al Brooks's chart rules (knowledge-base/courses/brooks-trading-course/rules.md), for the stage-1
scan. Every number marked "Ours" in that page is fixed here before any test.

Each rule runs on 5, 15 and 60-minute bars and in two forms:
- scan form (``s``): the first signal of the day, entered at the open of the bar after the signal
  bar (for the breakout-mode rule B7: after the bar that broke out), held to 15:55;
- full form (``f``): Brooks's own mechanics. A stop order 1 cent beyond the signal bar, live for the
  next bar (B2, B6 and B7 allow 2-3 bars as the page says); stop orders fill 1 cent worse than
  their price and a target needs a trade 1 cent through it (on top of the spread charge); the
  stop 1 cent beyond the other end of
  the signal bar; a target of 2x the risk; an early exit when an opposite good signal bar triggers;
  otherwise flat at 15:55. Fills, stops and targets are checked on the 5-minute bars, the stop
  first when both could have happened inside one bar (the cautious reading). Several trades a day
  are allowed in the full form, one at a time; a day's trades count as one result for the luck
  check, so busy days can't inflate the evidence.

Context bars: today's bars plus enough earlier sessions (at least 40 bars) so swings, the 20-bar
EMA and the 20-bar average range carry over from prior days, as on Brooks's chart. Nothing at or
after a signal's fill is read before the fill.
"""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass

from .days import EXIT_SLOT, Day, TfBar, slot_of

TICK = 0.01
SLIP = 0.01   # stop orders fill 1 cent worse than their price; targets must trade 1 cent through
LAST_SIGNAL_END = slot_of("15:00")   # a signal bar must finish before 15:00 (Ours)
K = 2                                # swing strength (Ours; k = 3 left for later)
CONTEXT_BARS = 40


@dataclass(frozen=True)
class Sig:
    i: int            # index of the signal bar in the context list
    side: int         # +1 buy, -1 sell, 0 = both stop orders (B7)
    trig: float       # entry stop price (buy: above; sell: below); for B7 the buy trigger
    stop: float       # protective stop; for B7 the sell trigger
    bars: int = 1     # how many bars after the signal bar the entry order stays live


# -- context ------------------------------------------------------------------------------------------
class Ctx:
    """Bars of one timeframe for one day with the earlier sessions in front, and what the rules
    need computed once: EMA20, average range, bar types, swing points."""

    def __init__(self, d: Day, tf: int):
        pre: list[TfBar] = []
        p = getattr(d, "prev", None)
        chain = []
        while p is not None and sum(len(x.tf(tf)) for x in chain) < CONTEXT_BARS:
            chain.append(p)
            p = getattr(p, "prev", None)
        for x in reversed(chain):
            pre += x.tf(tf)
        today = d.tf(tf)
        self.d, self.tf = d, tf
        self.b = pre + today
        self.t0 = len(pre)
        n = len(self.b)
        H = [x.high for x in self.b]
        L = [x.low for x in self.b]
        self.H, self.L = H, L
        self.ema = []
        a, e = 2 / 21, None
        for x in self.b:
            e = x.close if e is None else e + a * (x.close - e)
            self.ema.append(e)
        rng = [h - lo for h, lo in zip(H, L)]
        self.r20, run = [], 0.0
        for i in range(n):
            run += rng[i]
            if i >= 20:
                run -= rng[i - 20]
            self.r20.append(run / min(i + 1, 20))
        self.good = [_good(x) for x in self.b]
        # swing points, each usable only from index j + K on (when it is confirmed)
        self.sh, self.sl = [], []
        for j in range(K, n - K):
            if H[j] > max(H[j - K:j]) and H[j] >= max(H[j + 1:j + K + 1]):
                self.sh.append(j)
            if L[j] < min(L[j - K:j]) and L[j] <= min(L[j + 1:j + K + 1]):
                self.sl.append(j)

    def swings(self, kind: str, i: int, back: int = 30) -> list[int]:
        """Confirmed swing highs/lows known at bar i, within the last ``back`` bars."""
        s = self.sh if kind == "h" else self.sl
        hi = bisect_right(s, i - K)
        return [j for j in s[:hi] if j >= i - back]

    def ok_signal(self, i: int) -> bool:
        return i >= self.t0 and self.b[i].end < LAST_SIGNAL_END and i + 1 < len(self.b)


def _good(x: TfBar) -> int:
    """+1 good bull signal bar, -1 good bear signal bar, 0 neither (Brooks idea, Ours numbers)."""
    r = x.high - x.low
    if r <= 0:
        return 0
    body = abs(x.close - x.open)
    if body < 0.4 * r:
        return 0
    if x.close > x.open and (x.close - x.low) >= 2 / 3 * r:
        return 1
    if x.close < x.open and (x.high - x.close) >= 2 / 3 * r:
        return -1
    return 0


def _entry(c: Ctx, i: int, side: int, bars: int = 1) -> Sig:
    x = c.b[i]
    if side > 0:
        return Sig(i, 1, x.high + TICK, x.low - TICK, bars)
    return Sig(i, -1, x.low - TICK, x.high + TICK, bars)


def _left_extreme(c: Ctx, i: int, kind: str, within: int = 3) -> int | None:
    """The most extreme bar of the last ``within``+1 bars, if it is also beyond the K bars before
    it: a swing point seen from the left only (no bar after i is read)."""
    rng = range(max(0, i - within), i + 1)
    if kind == "l":
        j = min(rng, key=lambda t: (c.L[t], -t))
        ok = j >= K and c.L[j] < min(c.L[j - K:j])
    else:
        j = max(rng, key=lambda t: (c.H[t], t))
        ok = j >= K and c.H[j] > max(c.H[j - K:j])
    return j if ok else None


# -- setups -------------------------------------------------------------------------------------------
def b1_wedge(c: Ctx, i: int, overshoot: bool = False) -> list[Sig]:
    """Three rising pushes then a good bear signal bar: sell (mirror: buy)."""
    out = []
    for side, kind, other in ((-1, "h", "l"), (1, "l", "h")):
        if c.good[i] != side:
            continue
        w = _wedge(c, i, kind, overshoot)
        if w:
            out.append(_entry(c, i, side))
    return out


def _wedge(c: Ctx, i: int, kind: str, overshoot: bool):
    P = c.H if kind == "h" else c.L
    beyond = (lambda a, b: a > b) if kind == "h" else (lambda a, b: a < b)
    sw = c.swings(kind, i)
    if len(sw) < 2:
        return None
    j1, j2 = sw[-2], sw[-1]
    if not beyond(P[j2], P[j1]):
        return None
    j3 = _left_extreme(c, i, kind, K + 3)
    if j3 is None or j3 <= j2 + K or not beyond(P[j3], P[j2]) or j1 < i - 30:
        return None
    Q = c.L if kind == "h" else c.H
    m1 = min(Q[j1 + 1:j2]) if kind == "h" else max(Q[j1 + 1:j2])
    m2 = min(Q[j2 + 1:j3]) if kind == "h" else max(Q[j2 + 1:j3])
    if not beyond(m2, m1):   # swing lows between the highs also rising (mirror: falling)
        return None
    if overshoot:
        line = P[j1] + (P[j2] - P[j1]) * (j3 - j1) / (j2 - j1)
        if not beyond(P[j3], line):
            return None
    return j1, j2, j3


def b2_failed_wedge(c: Ctx, i: int) -> list[Sig]:
    """A wedge signal bar printed at i-1 whose entry did not fill on bar i: bet the other way on a
    stop 1 cent beyond the signal bar, live for the next 2 bars."""
    out = []
    s = i - 1
    if s < c.t0:
        return out
    for sig in b1_wedge(c, s):
        x, nb = c.b[s], c.b[i]
        filled = nb.low <= sig.trig if sig.side < 0 else nb.high >= sig.trig
        if filled:
            continue
        # i is the bar that did not fill; the failed-wedge order goes live after it
        out.append(Sig(i, -sig.side, x.high + TICK if sig.side < 0 else x.low - TICK,
                       x.low - TICK if sig.side < 0 else x.high + TICK, 2))
    return out


def b3_micro_double(c: Ctx, i: int) -> list[Sig]:
    """Wedge whose third push overshoots, then a micro double bottom (2-4 bars apart, within
    0.25 R20), then a good bull signal bar that is the second bull bar in a row (mirror for tops)."""
    out = []
    for side, kind in ((1, "l"), (-1, "h")):
        if c.good[i] != side or i < 1 or (c.b[i - 1].close - c.b[i - 1].open) * side <= 0:
            continue
        found = False
        for back in range(3, 13):
            e = i - back
            if e < K + 2:
                break
            w = _wedge(c, e, kind, True)
            if not w:
                continue
            j3 = w[2]
            P = c.L if kind == "l" else c.H
            tol = 0.25 * c.r20[i]
            for a in range(j3, i - 1):
                for b in range(a + 2, min(a + 5, i)):
                    if abs(P[a] - P[b]) <= tol:
                        found = True
                        break
                if found:
                    break
            if found:
                break
        if found:
            out.append(_entry(c, i, side))
    return out


def _double(c: Ctx, i: int, kind: str):
    """(j1, j2): a confirmed swing and a left-only second test 5-40 bars later, within 0.5 R20,
    with a swing of at least 1 R20 between them."""
    j2 = _left_extreme(c, i, kind, 3)
    if j2 is None:
        return None
    P = c.L if kind == "l" else c.H
    r = c.r20[i]
    for j1 in reversed(c.swings(kind, i, 45)):
        if not 5 <= j2 - j1 <= 40:
            continue
        if abs(P[j2] - P[j1]) > 0.5 * r:
            continue
        mid = max(c.H[j1 + 1:j2]) if kind == "l" else min(c.L[j1 + 1:j2])
        if (kind == "l" and mid >= max(P[j1], P[j2]) + r) or (kind == "h" and mid <= min(P[j1], P[j2]) - r):
            return j1, j2
    return None


def b4_double(c: Ctx, i: int, which: str = "any") -> list[Sig]:
    out = []
    for side, kind in ((1, "l"), (-1, "h")):
        if c.good[i] != side:
            continue
        dd = _double(c, i, kind)
        if not dd:
            continue
        P = c.L if kind == "l" else c.H
        higher_low = (P[dd[1]] > P[dd[0]]) if kind == "l" else (P[dd[1]] < P[dd[0]])  # HL / LH
        if which == "hl" and not higher_low or which == "ll" and higher_low:
            continue
        out.append(_entry(c, i, side))
    return out


def b4b_double_top_flag(c: Ctx, i: int) -> list[Sig]:
    """Double top bear flag: below the 20 EMA, a rally back to within 0.5 R20 of a prior swing high."""
    if c.good[i] != -1 or c.b[i].close >= c.ema[i]:
        return []
    return [_entry(c, i, -1)] if _double(c, i, "h") else []


def b5_major_reversal(c: Ctx, i: int) -> list[Sig]:
    out = []
    for side, kind in ((1, "l"), (-1, "h")):
        if c.good[i] != side:
            continue
        dd = _double(c, i, kind)
        if not dd:
            continue
        j1, j2 = dd
        P = c.L if kind == "l" else c.H
        if not ((P[j2] > P[j1]) if kind == "l" else (P[j2] < P[j1])):
            continue
        lo = max(0, j1 - 20)
        seg = range(lo, j1 + 1)
        if len(seg) < 20:
            continue
        below = sum(1 for t in seg if (c.b[t].close < c.ema[t]) == (side > 0))
        if below < 0.75 * len(seg):
            continue
        broke = any((c.b[t].close > c.ema[t]) == (side > 0) for t in range(j1 + 1, j2))
        if broke:
            out.append(_entry(c, i, side))
    return out


def b6_contracting(c: Ctx, i: int, mode: str) -> list[Sig]:
    """Two lower swing highs and two higher swing lows in the last 30 bars; breakout stop beyond the
    last swing, live 3 bars. mode: ema (the 20 EMA slope's way), up, dn."""
    hs, ls = c.swings("h", i), c.swings("l", i)
    if len(hs) < 2 or len(ls) < 2 or i < 5:
        return []
    if not (c.H[hs[-1]] < c.H[hs[-2]] and c.L[ls[-1]] > c.L[ls[-2]]):
        return []
    # only the first bar at which this triangle is known
    if max(hs[-1], ls[-1]) + K != i:
        return []
    hi, lo = c.H[hs[-1]], c.L[ls[-1]]
    if c.b[i].close > hi or c.b[i].close < lo:
        return []
    side = {"up": 1, "dn": -1}.get(mode) or (1 if c.ema[i] > c.ema[i - 5] else -1)
    if side > 0:
        return [Sig(i, 1, hi + TICK, lo - TICK, 3)]
    return [Sig(i, -1, lo - TICK, hi + TICK, 3)]


def b6_expanding(c: Ctx, i: int) -> list[Sig]:
    """Five alternating swing points, each beyond the last on its side; at the fifth, fade it with a
    good signal bar back toward the middle."""
    pts = sorted([(j, "h") for j in c.swings("h", i, 40)] + [(j, "l") for j in c.swings("l", i, 40)])
    alt = []
    for p in pts:
        if alt and alt[-1][1] == p[1]:
            P = c.H if p[1] == "h" else c.L
            better = P[p[0]] > P[alt[-1][0]] if p[1] == "h" else P[p[0]] < P[alt[-1][0]]
            if better:
                alt[-1] = p
            continue
        alt.append(p)
    if len(alt) < 4:
        return []
    p1, p2, p3, p4 = alt[-4:]
    def beyond(a, b):
        return c.H[a[0]] > c.H[b[0]] if a[1] == "h" else c.L[a[0]] < c.L[b[0]]
    if not (beyond(p3, p1) and beyond(p4, p2)):
        return []
    kind = p3[1]  # the fifth point is the same side as the third
    j5 = _left_extreme(c, i, kind, K + 3)
    if j5 is None or j5 <= p4[0]:
        return []
    if not ((c.H[j5] > c.H[p3[0]]) if kind == "h" else (c.L[j5] < c.L[p3[0]])):
        return []
    side = -1 if kind == "h" else 1
    return [_entry(c, i, side)] if c.good[i] == side else []


def b7_breakout_mode(c: Ctx, i: int, ema_side: bool = False) -> list[Sig]:
    if i < 3:
        return []
    b = c.b
    def inside(a, m):
        return b[a].high <= b[m].high and b[a].low >= b[m].low
    def outside(a, m):
        return b[a].high > b[m].high and b[a].low < b[m].low
    pat = None
    if outside(i, i - 1) and outside(i - 1, i - 2):
        pat = (i - 1, i)
    elif inside(i, i - 1) and inside(i - 1, i - 2):
        pat = (i - 2, i)
    elif inside(i, i - 1) and outside(i - 1, i - 2) and inside(i - 2, i - 3):
        pat = (i - 2, i)
    if not pat:
        return []
    hi = max(b[t].high for t in range(pat[0], pat[1] + 1))
    lo = min(b[t].low for t in range(pat[0], pat[1] + 1))
    if ema_side:
        side = 1 if b[i].close > c.ema[i] else -1
        return [Sig(i, 1, hi + TICK, lo - TICK, 3)] if side > 0 else [Sig(i, -1, lo - TICK, hi + TICK, 3)]
    return [Sig(i, 0, hi + TICK, lo - TICK, 3)]


def b8_strong_run(c: Ctx, i: int) -> list[Sig]:
    """After a strong run (or a surprise bar) within the last 10 bars, the first bar whose low dips
    below the prior bar's low is the signal bar: buy stop above it (mirror for bear runs)."""
    out = []
    for side in (1, -1):
        def dip(t):
            return c.L[t] < c.L[t - 1] if side > 0 else c.H[t] > c.H[t - 1]
        if i < 4 or not dip(i):
            continue
        run_end = None
        for e in range(i - 1, max(2, i - 11), -1):
            if dip(e):
                break  # an earlier pullback: i is not the first
            if _strong_run(c, e, side) or _surprise(c, e, side):
                run_end = e
                break
        if run_end is not None:
            out.append(_entry(c, i, side))
    return out


def _strong_run(c: Ctx, e: int, side: int) -> bool:
    for t in range(e - 2, e + 1):
        x, p = c.b[t], c.b[t - 1]
        r = x.high - x.low
        if r <= 0 or (x.close - x.open) * side <= 0:
            return False
        if (side > 0 and x.close - x.low < 2 / 3 * r) or (side < 0 and x.high - x.close < 2 / 3 * r):
            return False
        ov = min(x.high, p.high) - max(x.low, p.low)
        if ov >= 0.5 * r:
            return False
    return True


def _surprise(c: Ctx, e: int, side: int) -> bool:
    x = c.b[e]
    r = x.high - x.low
    if r < 2.0 * c.r20[e - 1] or r <= 0 or abs(x.close - x.open) < 0.6 * r or (x.close - x.open) * side <= 0:
        return False
    return (x.close - x.low >= 0.8 * r) if side > 0 else (x.high - x.close >= 0.8 * r)


def b9_confluence(c: Ctx, i: int, score2: bool) -> list[Sig]:
    out = []
    for side in (1, -1):
        n = sum(1 for f in (b1_wedge, b3_micro_double, b4_double, b6_expanding)
                if any(s.side == side for s in f(c, i)))
        if (n >= 2) if score2 else (n == 1):
            out.append(_entry(c, i, side))
    return out


RULES = {
    "B1": ("Wedge reversal: three pushes, then a good signal bar the other way", lambda c, i: b1_wedge(c, i)),
    "B1b": ("Wedge reversal whose third push overshoots the line through the first two", lambda c, i: b1_wedge(c, i, True)),
    "B2": ("Failed wedge: the wedge entry doesn't fill, go the other way", b2_failed_wedge),
    "B3": ("Wedge, micro double bottom or top, then a second trend bar in a row", b3_micro_double),
    "B4": ("Double bottom or top (higher or lower second test) then a good signal bar", lambda c, i: b4_double(c, i)),
    "B4hl": ("Double bottom with a higher low (top with a lower high)", lambda c, i: b4_double(c, i, "hl")),
    "B4ll": ("Double bottom with a lower low (top with a higher high)", lambda c, i: b4_double(c, i, "ll")),
    "B4b": ("Double top bear flag below the 20 EMA", b4b_double_top_flag),
    "B5": ("Major trend reversal: trend, break of the 20 EMA, higher low (lower high)", b5_major_reversal),
    "B6e": ("Contracting triangle breakout the 20 EMA's way", lambda c, i: b6_contracting(c, i, "ema")),
    "B6u": ("Contracting triangle, upside breakout only", lambda c, i: b6_contracting(c, i, "up")),
    "B6d": ("Contracting triangle, downside breakout only", lambda c, i: b6_contracting(c, i, "dn")),
    "B6x": ("Expanding triangle: fade the fifth point", b6_expanding),
    "B7": ("Breakout mode (oo, ii, ioi): stop orders both sides", lambda c, i: b7_breakout_mode(c, i)),
    "B7b": ("Breakout mode, only the side of the 20 EMA", lambda c, i: b7_breakout_mode(c, i, True)),
    "B8": ("Strong run or surprise bar, then buy the first pullback", b8_strong_run),
    "B9a": ("Confluence: exactly one of wedge, micro double, double, expanding triangle", lambda c, i: b9_confluence(c, i, False)),
    "B9b": ("Confluence: two or more of them at the same bar", lambda c, i: b9_confluence(c, i, True)),
}
SOURCE = "Al Brooks, 5 Steps to Finding Today's Trades (rules.md)"


# -- running a rule on one day -------------------------------------------------------------------------
def _signals(d: Day, tf: int, rule: str) -> list[Sig]:
    """All rules' signals for this day and timeframe, computed once (the context is thrown away
    afterwards to keep memory small). Signal indices are positions in today's bars."""
    cache = d.__dict__.setdefault("_brooks_sigs", {})
    if tf not in cache:
        c = Ctx(d, tf)
        per = {}
        for name, (_, fn) in RULES.items():
            out = []
            for i in range(c.t0, len(c.b)):
                if c.ok_signal(i):
                    out += [Sig(x.i - c.t0, x.side, x.trig, x.stop, x.bars) for x in fn(c, i)]
            per[name] = out
        cache[tf] = per
    return cache[tf][rule]


def _fill(d: Day, bars: list[TfBar], s: Sig):
    """(slot, side, entry price, protective stop) of the first fill, or None."""
    last = min(s.i + s.bars, len(bars) - 1)
    for t in range(bars[s.i + 1].start, min(bars[last].end + 1, EXIT_SLOT)):
        if d.h[t] is None:
            continue
        up = s.side >= 0 and d.h[t] >= s.trig
        dn = (s.side < 0 and d.l[t] <= s.trig) or (s.side == 0 and d.l[t] <= s.stop)
        if s.side == 0 and up and dn:
            return None  # both sides inside one bar: can't tell which came first
        if up:
            return t, 1, max(s.trig + SLIP, d.o[t]), s.stop
        if dn:
            trig, stop = (s.trig, s.stop) if s.side < 0 else (s.stop, s.trig)
            return t, -1, min(trig - SLIP, d.o[t]), stop
    return None


def scan_form(tf: int, rule: str):
    def f(d: Day):
        bars = d.tf(tf)
        for s in _signals(d, tf, rule):
            if s.side != 0:
                a = bars[s.i + 1].start
                return (s.side, a, EXIT_SLOT) if a < EXIT_SLOT else None
            fl = _fill(d, bars, s)
            if fl:
                k = next(j for j in range(s.i + 1, len(bars)) if bars[j].end >= fl[0])
                if k + 1 < len(bars) and bars[k + 1].start < EXIT_SLOT:
                    return fl[1], bars[k + 1].start, EXIT_SLOT
        return None
    return f


def full_form(tf: int, rule: str):
    def f(d: Day):
        bars = d.tf(tf)
        trades, busy_until = [], -1
        sigs = _signals(d, tf, rule)
        while True:
            # orders are placed only while flat; of the live ones, the first to fill is the trade
            fills = []
            for s in sigs:
                if bars[s.i].end < busy_until:
                    continue
                fl = _fill(d, bars, s)
                if fl and fl[0] > busy_until:
                    fills.append((fl[0], s.i, fl, s))
            if not fills:
                break
            _, _, fl, s = min(fills, key=lambda x: (x[0], x[1]))
            t0, side, entry, stop = fl
            risk = abs(entry - stop)
            if (entry - stop) * side <= 0:
                # the protective stop is at or past the entry (a fill beyond the stop): no real
                # bracket order can be placed like that, so there is no trade (found by the
                # independent reviewers Dec 16: such fills were booked as sure wins)
                busy_until = t0
                continue
            target = entry + side * 2 * risk
            # early exit: an opposite good signal bar that finishes after the fill, then triggers
            early = []
            for k in range(s.i + 1, len(bars) - 1):
                x = bars[k]
                if x.end >= t0 and x.start < EXIT_SLOT and _good(x) == -side:
                    early.append((bars[k + 1].start, bars[k + 1].end, x.low - TICK if side > 0 else x.high + TICK))
            exit_slot, exit_px = manage(d, t0, side, stop, target, early)
            if exit_px is None:
                break
            trades.append((side, t0, exit_slot, entry, exit_px))
            busy_until = exit_slot
        return trades or None
    return f


def manage(d: Day, t0: int, side: int, stop: float, target: float | None, early=()) -> tuple[int, float | None]:
    """Run a trade filled in slot t0 on 5-minute bars: stop first, then an early-exit trigger
    (slot range a..b and price), then the target; flat at 15:55. Stops fill 1 cent worse; a target
    needs a trade 1 cent through it. In the fill bar only the stop is checked (the cautious reading)."""
    for t in range(t0, EXIT_SLOT):
        if d.h[t] is None:
            continue
        o, h, lo = d.o[t], d.h[t], d.l[t]
        if (side > 0 and lo <= stop) or (side < 0 and h >= stop):
            if side > 0:
                return t, (stop - SLIP if t == t0 else min(stop - SLIP, o))
            return t, (stop + SLIP if t == t0 else max(stop + SLIP, o))
        if t == t0:
            continue
        hit = next((e for e in early if e[0] <= t <= e[1] and
                    ((side > 0 and lo <= e[2]) or (side < 0 and h >= e[2]))), None)
        if hit:
            return t, (min(hit[2] - SLIP, o) if side > 0 else max(hit[2] + SLIP, o))
        if target is not None and ((side > 0 and h >= target + SLIP) or (side < 0 and lo <= target - SLIP)):
            return t, (max(target, o) if side > 0 else min(target, o))
    return EXIT_SLOT, d.open_at(EXIT_SLOT)
