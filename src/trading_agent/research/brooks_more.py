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

from .brooks import SLIP, TICK, Ctx, Sig, _fill, _good, manage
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


def _sbo(c: Ctx, i: int, max_bars: int = 4):
    """A strong breakout ending at bar i (rules page, section 1): 1-4 good signal bars one way, the
    first opening inside the prior 20 bars' range, the last closing beyond its extreme, bodies
    together >= 2 x R20. Returns (side, first index, height H) or None."""
    for n in range(1, max_bars + 1):
        a = i - n + 1
        if a < 21:
            break
        side = c.good[i]
        if not side or any(c.good[k] != side for k in range(a, i + 1)):
            break
        hi, lo = max(c.H[a - 20:a]), min(c.L[a - 20:a])
        first, last = c.b[a], c.b[i]
        if not (lo <= first.open <= hi):
            continue
        if not ((side > 0 and last.close > hi) or (side < 0 and last.close < lo)):
            continue
        if sum(abs(c.b[k].close - c.b[k].open) for k in range(a, i + 1)) < 2 * c.r20[a - 1]:
            continue
        return side, a, abs(last.close - first.open)
    return None


def q70(d: Day, kind: str):
    """B70: a strong breakout fails: within 24 bars, 2 opposite trend bars in a row closing in their
    far third -> stop entry past the bottom (top) of the breakout; stop past the extreme since the
    breakout; target the bottom minus H (mm) or 2x (2r)."""
    c = _ctx(d)
    for i in range(c.t0, len(c.b)):
        if not c.ok_signal(i):
            break
        sb = _sbo(c, i)
        if not sb:
            continue
        side, a, H = sb
        bottom = c.b[a].low if side > 0 else c.b[a].high
        for k in range(i + 2, min(i + 25, len(c.b))):
            if not c.ok_signal(k):
                break
            ok = True
            for m in (k - 1, k):
                x = c.b[m]
                r = x.high - x.low
                far = (x.close <= x.low + r / 3) if side > 0 else (x.close >= x.high - r / 3)
                if r <= 0 or (x.close - x.open) * side >= 0 or not far:
                    ok = False
            if ok:
                ext = max(c.H[a:k + 1]) if side > 0 else min(c.L[a:k + 1])
                trig = bottom - TICK if side > 0 else bottom + TICK
                stop = ext + TICK if side > 0 else ext - TICK
                left = i + 24 - k
                if left < 1:
                    break
                return [(Sig(k - c.t0, -side, trig, stop, left), kind, bottom - side * H)]
    return []


def q71(d: Day, kind: str):
    """B71: a 1-2 bar strong breakout with bad follow-through within 2 bars (an opposite bar, or a
    close back past its midpoint) -> stop entry past the breakout's far extreme within 24 bars; stop
    past the extreme since; target that level plus H (mm) or 2x (2r)."""
    c = _ctx(d)
    for i in range(c.t0, len(c.b)):
        if not c.ok_signal(i):
            break
        sb = _sbo(c, i, 2)
        if not sb:
            continue
        side, a, H = sb
        mid = (c.b[a].open + c.b[i].close) / 2
        for k in range(i + 1, min(i + 3, len(c.b))):
            x = c.b[k]
            bad = (x.close - x.open) * side < 0 or (x.close < mid if side > 0 else x.close > mid)
            if not bad:
                continue
            if not c.ok_signal(k):
                break
            far = max(c.H[a:k + 1]) if side < 0 else min(c.L[a:k + 1])   # the SBO's top (bear) / bottom (bull)
            ext = min(c.L[a:k + 1]) if side < 0 else max(c.H[a:k + 1])
            trig = far + TICK if side < 0 else far - TICK
            stop = ext - TICK if side < 0 else ext + TICK
            return [(Sig(k - c.t0, -side, trig, stop, max(1, i + 24 - k)), kind, far - side * H)]
    return []


# -- round 4 (Dec 14): opening EMA flag on gap days, climax-pair range fade, afternoon resumption,
#    second entry at a new 20-bar low (rules.md B30, B60, B55, B90) ------------------------------------
def q30(d: Day, kind: str):
    """B30: gap day (open beyond yesterday's high/low); rally to H, pullback of >= 3 bars to near the
    EMA (low within 0.25 R20 above it or 0.5 R20 through it), depth 35-65% of H back to yesterday's low;
    a good signal bar its way in bars 6-30 near that low -> stop entry, stop past the pullback low,
    target H + (H - L) (mm) or 2x (2r)."""
    c = _ctx(d)
    if not d.prior:
        return []
    y = d.prior[-1]
    op = c.b[c.t0].open
    side = 1 if op > y["high"] else -1 if op < y["low"] else 0
    if not side:
        return []
    far = y["low"] if side > 0 else y["high"]
    for i in range(c.t0 + 5, min(c.t0 + 30, len(c.b))):
        if not c.ok_signal(i):
            break
        if c.good[i] != side:
            continue
        seg = range(c.t0, i)
        if side > 0:
            top = max(seg, key=lambda j: c.H[j])
            H = c.H[top]
            lo = min(range(top, i + 1), key=lambda j: c.L[j])
            L = c.L[lo]
            if i - top < 3 or H - far <= 0:
                continue
            near = -0.5 * c.r20[lo] <= L - c.ema[lo] <= 0.25 * c.r20[lo]
            depth = (H - L) / (H - far)
            at_low = c.L[i] <= L + 0.25 * c.r20[i]
            stop = L - TICK
        else:
            top = min(seg, key=lambda j: c.L[j])
            H = c.L[top]
            lo = max(range(top, i + 1), key=lambda j: c.H[j])
            L = c.H[lo]
            if i - top < 3 or far - H <= 0:
                continue
            near = -0.5 * c.r20[lo] <= c.ema[lo] - L <= 0.25 * c.r20[lo]
            depth = (L - H) / (far - H)
            at_low = c.H[i] >= L - 0.25 * c.r20[i]
            stop = L + TICK
        if near and 0.35 <= depth <= 0.65 and at_low:
            return [(_sig(c, i, side, stop), kind, H + side * abs(H - L))]
    return []


def q60(d: Day, kind: str):
    """B60: a climax pair (two bars in a row, each >= 2x the average range, opposite directions);
    in bars +2..+24, within 0.25 R20 of either end of the pair's range, a good signal bar back toward
    the middle -> stop entry, stop past that end, target the middle (mm) or 2x (2r)."""
    c = _ctx(d)
    for j in range(max(c.t0, 21), len(c.b) - 2):
        if not c.ok_signal(j):
            break
        a, b = c.b[j - 1], c.b[j]
        big = all(x.high - x.low >= 2 * c.r20[j - 2] for x in (a, b))
        if not big or (a.close - a.open) * (b.close - b.open) >= 0:
            continue
        hi, lo = max(a.high, b.high), min(a.low, b.low)
        mid = (hi + lo) / 2
        for i in range(j + 2, min(j + 25, len(c.b))):
            if not c.ok_signal(i):
                break
            g, r = c.good[i], c.r20[i]
            if g == -1 and c.H[i] >= hi - 0.25 * r:
                return [(_sig(c, i, -1, hi + TICK), kind, mid)]
            if g == 1 and c.L[i] <= lo + 0.25 * r:
                return [(_sig(c, i, 1, lo - TICK), kind, mid)]
        return []
    return []


def q55(d: Day, kind: str):
    """B55: a strong morning (bars 1-12 net >= 3x the average range) and a quiet midday (bars 13-54
    span <= half that move); after bar 54 a stop entry beyond the midday range in the morning's
    direction, live for 12 bars (bars 55-66); stop at the range's other side; hold to 15:55 or 2x."""
    c = _ctx(d)
    i = c.t0 + 53
    if i + 1 >= len(c.b) or not c.ok_signal(i):
        return []
    move = c.b[c.t0 + 11].close - c.b[c.t0].open
    if abs(move) < 3 * c.r20[c.t0 + 11]:
        return []
    hi, lo = max(c.H[c.t0 + 12:i + 1]), min(c.L[c.t0 + 12:i + 1])
    if hi - lo > 0.5 * abs(move):
        return []
    side = 1 if move > 0 else -1
    trig = hi + TICK if side > 0 else lo - TICK
    stop = lo - TICK if side > 0 else hi + TICK
    return [(Sig(i - c.t0, side, trig, stop, 12), kind, None)]


def q90(d: Day, kind: str):
    """B90: a new 20-bar low (high); the first good signal bar back up (S1); within 10 bars a second
    one (S2) whose low stays within 0.25 R20 of the new low -> stop entry above S2, stop below the
    lowest low since the new low; target 1x risk, at least 10 cents (1r) or 2x (2r)."""
    c = _ctx(d)
    out = []   # every chain's second entry; the forms take the earliest, so no later bar decides
    for j in range(max(c.t0, 20), len(c.b)):
        if not c.ok_signal(j):
            break
        for side in (1, -1):
            new = c.L[j] < min(c.L[j - 20:j]) if side > 0 else c.H[j] > max(c.H[j - 20:j])
            if not new:
                continue
            ext = c.L[j] if side > 0 else c.H[j]
            s1 = next((k for k in range(j + 1, min(j + 11, len(c.b))) if c.ok_signal(k) and c.good[k] == side), None)
            if s1 is None:
                continue
            for k in range(s1 + 1, min(s1 + 11, len(c.b))):
                if not c.ok_signal(k):
                    break
                ext = min(ext, c.L[k]) if side > 0 else max(ext, c.H[k])
                if c.good[k] != side:
                    continue
                r = c.r20[k]
                ok = c.L[k] >= c.L[j] - 0.25 * r if side > 0 else c.H[k] <= c.H[j] + 0.25 * r
                if ok:
                    stop = ext - TICK if side > 0 else ext + TICK
                    out.append((_sig(c, k, side, stop), kind, None))
                    break
    return out


def trail(d: Day, t0: int, side: int, stop: float) -> tuple[int, float | None]:
    """X41: start with the given stop, then after each 5-minute bar closes move it 1 cent past each
    new confirmed swing low (high) since the entry; no target; flat at 15:55."""
    c = _ctx(d)
    by_start = {c.b[k].start: k for k in range(c.t0, len(c.b))}
    k0 = by_start.get(t0)
    for t in range(t0, EXIT_SLOT):
        if d.h[t] is None:
            continue
        o, h, lo = d.o[t], d.h[t], d.l[t]
        if (side > 0 and lo <= stop) or (side < 0 and h >= stop):
            if side > 0:
                return t, (stop - SLIP if t == t0 else min(stop - SLIP, o))
            return t, (stop + SLIP if t == t0 else max(stop + SLIP, o))
        i = by_start.get(t)
        if i is None or k0 is None:
            continue
        # once bar i has closed, swings up to i - K are confirmed; the new stop applies from the next bar
        for j in c.swings("l" if side > 0 else "h", i, back=i - k0):
            if j >= k0:
                stop = max(stop, c.L[j] - TICK) if side > 0 else min(stop, c.H[j] + TICK)
    return EXIT_SLOT, d.open_at(EXIT_SLOT)


# -- forms -----------------------------------------------------------------------------------------
def _target(kind: str, side: int, entry: float, stop: float, val):
    risk = abs(entry - stop)
    if kind == "2r":
        return entry + side * 2 * risk
    if kind == "hold":
        return None
    if kind == "1r":
        return entry + side * max(risk, 0.10)
    if kind == "pct20":
        t = entry * (1 + side * 0.002)
        return None if risk > abs(t - entry) else t
    if kind == "trail":
        return None
    if kind in ("open", "ext", "mm"):
        if val is None or (val - entry) * side <= 0:
            return None
        return val
    raise ValueError(kind)


# -- round 5 (Dec 14, written before testing): B61 late climax bar, B53 two-bar reversal, B65 reversal
#    by close after a tight channel. "At the close" entries use a trigger the next bar always meets, so
#    the fill is the next bar's open.
AT_OPEN = {1: 0.0, -1: 1e9}


def q61(d: Day, kind: str):
    """B61: a late climax bar: range >= 2x the average, body >= 60% of the range, the highest high
    (lowest low) of the last 30 bars, after a 20-bar move its way of >= 2x the average range. Enter
    against it at its close (next bar's open); stop at its close plus its body; target its open
    (open) or 1x risk (1r)."""
    c = _ctx(d)
    for i in range(max(c.t0, 30), len(c.b) - 1):
        if not c.ok_signal(i):
            break
        x, r = c.b[i], c.r20[i - 1]
        rng, body = x.high - x.low, x.close - x.open
        if rng < 2 * r or abs(body) < 0.6 * rng:
            continue
        up = body > 0
        run = c.b[i - 1].close - c.b[i - 20].close
        if up and run >= 2 * r and x.high >= max(c.H[i - 29:i + 1]):
            return [(Sig(i - c.t0, -1, AT_OPEN[-1], x.close + abs(body), 1), kind, x.open)]
        if not up and -run >= 2 * r and x.low <= min(c.L[i - 29:i + 1]):
            return [(Sig(i - c.t0, 1, AT_OPEN[1], x.close - abs(body), 1), kind, x.open)]
    return []


def q53(d: Day, kind: str):
    """B53: bar A a good trend bar at the lowest low (highest high) of the last 12 bars; bar B the next
    bar, a good trend bar the other way, range 0.75-1.33x A, closing past A's midpoint. Stop entry past
    both bars if B overlaps >= 75% of A, else past B; stop past the pair; 2x (2r) or 1x (1r)."""
    c = _ctx(d)
    for i in range(max(c.t0 + 1, 12), len(c.b) - 1):
        if not c.ok_signal(i):
            break
        a, b = c.b[i - 1], c.b[i]
        ra, rb = a.high - a.low, b.high - b.low
        if ra <= 0 or not 0.75 * ra <= rb <= 1.33 * ra:
            continue
        mid = (a.high + a.low) / 2
        over = (min(a.high, b.high) - max(a.low, b.low)) / ra
        for side in (1, -1):
            if c.good[i - 1] != -side or c.good[i] != side or (b.close - mid) * side <= 0:
                continue
            if side > 0 and a.low > min(c.L[i - 12:i]):
                continue
            if side < 0 and a.high < max(c.H[i - 12:i]):
                continue
            if side > 0:
                trig = (max(a.high, b.high) if over >= 0.75 else b.high) + TICK
                stop = min(a.low, b.low) - TICK
            else:
                trig = (min(a.low, b.low) if over >= 0.75 else b.low) - TICK
                stop = max(a.high, b.high) + TICK
            return [(Sig(i - c.t0, side, trig, stop, 1), kind, None)]
    return []


def q65(d: Day, kind: str):
    """B65: a tight channel (10 bars, net move >= 2x the average range, at least 7 bars with a higher
    low, or lower high) ending within the last 3 bars; then 3 bars in a row the other way, each closing
    in its far third with a body at least the prior's. Enter at the third close (next bar's open); stop
    past the channel's extreme; 2x (2r) or 1x (1r)."""
    c = _ctx(d)
    for i in range(max(c.t0 + 2, 16), len(c.b) - 1):
        if not c.ok_signal(i):
            break
        bars = c.b[i - 2:i + 1]
        for side in (1, -1):   # side = the trade's way (against the channel)
            ok = True
            last = 0.0
            for x in bars:
                rng, body = x.high - x.low, (x.close - x.open) * side
                if rng <= 0:
                    ok = False
                    break
                far = (x.close - x.low) / rng if side > 0 else (x.high - x.close) / rng
                if body <= 0 or far < 2 / 3 or body < last:
                    ok = False
                    break
                last = body
            if not ok:
                continue
            for e in range(i - 5, i - 2):   # the channel ends 1-3 bars before the first reversal bar
                if e - 9 < 0:
                    continue
                ch = c.b[e - 9:e + 1]
                net = (ch[-1].close - ch[0].open) * -side
                steps = sum(1 for k in range(1, 10) if ((ch[k].low > ch[k - 1].low) if side < 0
                                                         else (ch[k].high < ch[k - 1].high)))
                if net >= 2 * c.r20[e] and steps >= 7:
                    stop = (max(c.H[e - 9:i + 1]) + TICK) if side < 0 else (min(c.L[e - 9:i + 1]) - TICK)
                    return [(Sig(i - c.t0, side, AT_OPEN[side], stop, 1), kind, None)]
    return []


# -- 1-minute re-check (Dec 14): the climax-range fade's trades last 3-4 minutes, so which of entry,
#    stop and target came first inside a 5-minute bar decides the result. With MINUTE["on"] and a
#    day's 1-minute bars attached (scalp.attach_minutes), full forms replay each trade minute by
#    minute. Not a new trial: same rule, same signals, finer prices.
MINUTE = {"on": False}


def manage_m1(d: Day, slot0: int, side: int, trig: float, stop: float, target: float | None):
    """(fill slot, exit slot, entry, exit) replayed on 1-minute bars from the 5-minute fill slot, or
    None when a needed slot has no minute data. In the fill minute only the stop is checked; a minute
    that touches both stop and target counts as the stop."""
    mins = d._tf.get("m1", {})
    entry = None
    for t in range(slot0, EXIT_SLOT):
        rows = mins.get(t)
        if not rows:
            return None
        for o, h, lo, _c in rows:
            if entry is None:
                if (side > 0 and h >= trig) or (side < 0 and lo <= trig):
                    entry = max(trig + SLIP, o) if side > 0 else min(trig - SLIP, o)
                    if (entry - stop) * side <= 0:
                        return False   # stop at or past the entry: no trade
                    if (side > 0 and lo <= stop) or (side < 0 and h >= stop):
                        return slot0, t, entry, stop - SLIP if side > 0 else stop + SLIP
                continue
            if (side > 0 and lo <= stop) or (side < 0 and h >= stop):
                return slot0, t, entry, min(stop - SLIP, o) if side > 0 else max(stop + SLIP, o)
            if target is not None and ((side > 0 and h >= target + SLIP) or (side < 0 and lo <= target - SLIP)):
                return slot0, t, entry, max(target, o) if side > 0 else min(target, o)
        if entry is None:
            return None   # the 5-minute bars filled in slot0; the minutes disagree
    px = d.open_at(EXIT_SLOT)
    return (slot0, EXIT_SLOT, entry, px) if entry is not None and px else None


def full(setup):
    def f(d: Day):
        bars = d.tf(TF)
        trades = []
        fills = []
        for s, kind, val in setup(d):
            if s.i + 1 < len(bars):
                fl = _fill(d, bars, s)
                if fl:
                    fills.append((fl[0], s.i, fl, kind, val, s))
        for _, _, fl, kind, val, sg in sorted(fills, key=lambda x: (x[0], x[1])):   # the first order to fill
            t0, side, entry, stop = fl
            if (entry - stop) * side <= 0:
                continue   # stop at or past the entry: no real order like that, no trade (reviewers, Dec 16)
            if kind == "pct20" and _target(kind, side, entry, stop, val) is None:
                continue   # Q75: skip when the risk is bigger than the 0.20% target
            if kind in ("open", "ext", "mm") and _target(kind, side, entry, stop, val) is None:
                continue   # the target is already behind the entry
            if MINUTE["on"] and kind != "trail":
                trig = sg.trig if (side > 0 or sg.side < 0) else sg.stop
                m = manage_m1(d, t0, side, trig, stop, _target(kind, side, entry, stop, val))
                if m is False:
                    break         # the minute fill is past the stop: no trade today
                if m is None:
                    return None   # no usable minute data: leave the day out of the comparison
                t0, x, entry, px = m
                trades.append((side, t0, x, entry, px))
                break
            if kind == "trail":
                x, px = trail(d, t0, side, stop)
            else:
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
    # round 3 (Dec 14): X41 trail on the trend-from-open entry; failed and failed-then-reversed breakouts
    "Q20t": ("Trend from the open: stop entry, stop past the day's other extreme, trail under each new swing", full(lambda d: bx20(d, "trail"))),
    "Q70s": ("Strong breakout fails (2 opposite trend bars): the other way; hold to 15:55", scan(lambda d: q70(d, "mm"))),
    "Q70f": ("Failed strong breakout: stop entry past its bottom, stop past its extreme, measured-move target", full(lambda d: q70(d, "mm"))),
    "Q70r": ("Failed strong breakout: stop entry past its bottom, stop past its extreme, 2x target", full(lambda d: q70(d, "2r"))),
    "Q71s": ("1-2 bar strong breakout with bad follow-through: the other way; hold to 15:55", scan(lambda d: q71(d, "mm"))),
    "Q71f": ("Breakout above a failed climax: stop entry past its extreme, measured-move target", full(lambda d: q71(d, "mm"))),
    "Q71r": ("Breakout above a failed climax: stop entry past its extreme, 2x target", full(lambda d: q71(d, "2r"))),
    # round 4 (Dec 14): B30, B60, B55, B90
    "Q30s": ("Gap day: first pullback to the EMA, 35-65% deep, signal bar its way; hold to 15:55", scan(lambda d: q30(d, "mm"))),
    "Q30f": ("Gap-day EMA flag: stop entry, stop past the pullback low, target the high plus the pullback", full(lambda d: q30(d, "mm"))),
    "Q30r": ("Gap-day EMA flag: stop entry, stop past the pullback low, 2x target", full(lambda d: q30(d, "2r"))),
    "Q60s": ("Climax pair (big bar then big opposite bar): fade a test of either end; hold to 15:55", scan(lambda d: q60(d, "mm"))),
    "Q60f": ("Climax pair range: stop entry back toward the middle, stop past the end, target the middle", full(lambda d: q60(d, "mm"))),
    "Q60r": ("Climax pair range: stop entry back toward the middle, stop past the end, 2x target", full(lambda d: q60(d, "2r"))),
    "Q55s": ("Strong morning, quiet midday: afternoon break of the midday range the morning's way; hold to 15:55", scan(lambda d: q55(d, "hold"))),
    "Q55f": ("Afternoon resumption: stop entry beyond the midday range, stop at its other side, hold to 15:55", full(lambda d: q55(d, "hold"))),
    "Q55r": ("Afternoon resumption: stop entry beyond the midday range, stop at its other side, 2x target", full(lambda d: q55(d, "2r"))),
    "Q90s": ("Second entry after a new 20-bar low (high): with the reversal; hold to 15:55", scan(lambda d: q90(d, "1r"))),
    "Q90f": ("Second entry after a new 20-bar low: stop entry, stop past the lowest low, target 1x risk", full(lambda d: q90(d, "1r"))),
    "Q90r": ("Second entry after a new 20-bar low: stop entry, stop past the lowest low, 2x target", full(lambda d: q90(d, "2r"))),
    # round 5 (Dec 14): B61, B53, B65
    "Q61s": ("Late climax bar (biggest in a 30-bar run): fade it at its close; hold to 15:55", scan(lambda d: q61(d, "open"))),
    "Q61f": ("Late climax bar fade: enter at its close, stop at close plus body, target its open", full(lambda d: q61(d, "open"))),
    "Q61r": ("Late climax bar fade: enter at its close, stop at close plus body, 1x target", full(lambda d: q61(d, "1r"))),
    "Q53s": ("Two-bar reversal at a 12-bar extreme: the reversal's way; hold to 15:55", scan(lambda d: q53(d, "2r"))),
    "Q53f": ("Two-bar reversal at a 12-bar extreme: stop entry past the pair, stop past the pair, 2x target", full(lambda d: q53(d, "2r"))),
    "Q53r": ("Two-bar reversal at a 12-bar extreme: stop entry past the pair, stop past the pair, 1x target", full(lambda d: q53(d, "1r"))),
    "Q65s": ("Tight channel then 3 growing bars the other way: that way at the third close; hold to 15:55", scan(lambda d: q65(d, "2r"))),
    "Q65f": ("Reversal by close after a tight channel: enter at the third close, stop past the channel, 2x target", full(lambda d: q65(d, "2r"))),
    "Q65r": ("Reversal by close after a tight channel: enter at the third close, stop past the channel, 1x target", full(lambda d: q65(d, "1r"))),
}
FULL = {k for k in RULES if not k.endswith("s")}
