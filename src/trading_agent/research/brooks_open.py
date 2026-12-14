"""Al Brooks on trading the open: measure his claims on our data, then test the rules drawn from them.

Sources: knowledge-base/courses/brooks-trading-course/videos/ (trading-the-open-tradersexpo.md,
opening-breakouts-and-reversals.md, patterns-on-the-open.md, scalping-during-the-open.md).
He trades the Emini (81 five-minute bars a day); our ETFs have 78 regular-session bars, so "bar n"
here is the n-th 5-minute bar from 09:30 ET. Design years only (2016-2024).

Our definitions (fixed before any measurement):
- strong opening move: the first 30 minutes (6 bars) span at least 0.3 x the 14-day ATR and the
  6th bar closes in the top (bottom) quarter of that span;
- trend from the open: the open is in the bottom (top) 10% of the day's range and the close in the
  top (bottom) 25%;
- the 18-bar range: high and low of the first 18 bars (09:30-11:00); a breakout is the first later
  bar (before 15:00) trading 1 cent beyond it;
- bull day with a tail at the bottom: close in the top quarter of the day's range and the low at
  least 10% of the range below the open (mirror for bear days).
"""

from __future__ import annotations

from .brooks import SLIP, TICK, manage
from .days import EXIT_SLOT, Day, slot_of

LAST_ENTRY = slot_of("15:00")


def _ext(d: Day, a: int, b: int):
    hs = [d.h[t] for t in range(a, b) if d.h[t] is not None]
    ls = [d.l[t] for t in range(a, b) if d.l[t] is not None]
    return (max(hs), min(ls)) if hs and ls else (None, None)


def _strong_open(d: Day) -> int:
    atr = d.atr(14)
    hi, lo = _ext(d, 0, 6)
    c = d.c[5]
    if not atr or hi is None or c is None or hi - lo < 0.3 * atr:
        return 0
    if c >= hi - 0.25 * (hi - lo):
        return 1
    if c <= lo + 0.25 * (hi - lo):
        return -1
    return 0


def _breakout18(d: Day):
    hi, lo = _ext(d, 0, 18)
    if hi is None:
        return None
    for t in range(18, LAST_ENTRY):
        if d.h[t] is None:
            continue
        up, dn = d.h[t] >= hi + TICK, d.l[t] <= lo - TICK
        if up and dn:
            return None
        if up or dn:
            return t, (1 if up else -1), hi, lo
    return None


# -- measuring his claims ---------------------------------------------------------------------------
def measure(by_sym: dict[str, list[Day]]) -> dict:
    out = {}
    for sym, days in sorted(by_sym.items()):
        m = {"days": 0, "extreme_by_bar": {n: 0 for n in (1, 7, 12, 15, 18, 30)},
             "strong_open": 0, "strong_open_tests_open": 0, "strong_open_closes_other_side": 0,
             "strong_open_closes_beyond_30min_extreme": 0,
             "trend_from_open": 0,
             "b18": 0, "b18_other_end_holds": 0, "b18_measured_move": 0,
             "b18_failed_then_other": 0, "b18_failed_other_no_return": 0,
             "tail_days": 0, "tail_early": 0}
        for d in days:
            if not d.complete():
                continue
            m["days"] += 1
            hs = [(d.h[t], t) for t in range(EXIT_SLOT) if d.h[t] is not None]
            ls = [(d.l[t], t) for t in range(EXIT_SLOT) if d.l[t] is not None]
            H = max(hs, key=lambda x: (x[0], -x[1]))
            L = min(ls, key=lambda x: (x[0], x[1]))
            first_extreme = min(H[1], L[1])
            for n in m["extreme_by_bar"]:
                if first_extreme <= n - 1:
                    m["extreme_by_bar"][n] += 1
            o, close = d.first_open, d.open_at(EXIT_SLOT)
            rng = H[0] - L[0]
            if not o or not close or rng <= 0:
                continue
            # trend from the open
            if (o - L[0] <= 0.1 * rng and close >= H[0] - 0.25 * rng) or \
                    (H[0] - o <= 0.1 * rng and close <= L[0] + 0.25 * rng):
                m["trend_from_open"] += 1
            # strong opening move
            so = _strong_open(d)
            if so:
                m["strong_open"] += 1
                hi30, lo30 = _ext(d, 0, 6)
                later_hi, later_lo = _ext(d, 6, EXIT_SLOT)
                if (so > 0 and later_lo <= o) or (so < 0 and later_hi >= o):
                    m["strong_open_tests_open"] += 1
                if (close - o) * so < 0:
                    m["strong_open_closes_other_side"] += 1
                if (so > 0 and close > hi30) or (so < 0 and close < lo30):
                    m["strong_open_closes_beyond_30min_extreme"] += 1
            # 18-bar range breakouts
            b = _breakout18(d)
            if b:
                t, side, hi, lo = b
                m["b18"] += 1
                r_hi, r_lo = _ext(d, t + 1, EXIT_SLOT) if t + 1 < EXIT_SLOT else (None, None)
                same_bar_ok = (side > 0 and d.l[t] > lo - TICK) or (side < 0 and d.h[t] < hi + TICK)
                if same_bar_ok and (r_hi is None or (side > 0 and r_lo > lo - TICK) or (side < 0 and r_hi < hi + TICK)):
                    m["b18_other_end_holds"] += 1
                size = hi - lo
                if (side > 0 and H[0] >= hi + size) or (side < 0 and L[0] <= lo - size):
                    m["b18_measured_move"] += 1
                # failed breakout, then the other side
                for u in range(t + 1, LAST_ENTRY):
                    if d.h[u] is None:
                        continue
                    if (side > 0 and d.l[u] <= lo - TICK) or (side < 0 and d.h[u] >= hi + TICK):
                        m["b18_failed_then_other"] += 1
                        day_hi, day_lo = _ext(d, 0, u + 1)
                        rest_hi, rest_lo = _ext(d, u + 1, EXIT_SLOT) if u + 1 < EXIT_SLOT else (None, None)
                        if rest_hi is None or (side > 0 and rest_hi <= day_hi) or (side < 0 and rest_lo >= day_lo):
                            m["b18_failed_other_no_return"] += 1
                        break
            # tails made early
            if close >= H[0] - 0.25 * rng and o - L[0] >= 0.1 * rng:
                m["tail_days"] += 1
                m["tail_early"] += L[1] <= 17
            elif close <= L[0] + 0.25 * rng and H[0] - o >= 0.1 * rng:
                m["tail_days"] += 1
                m["tail_early"] += H[1] <= 17
        out[sym] = m
    return out


CLAIMS = [
    # (label, Brooks's figure, how to compute ours from a measure() row)
    ("High or low of the day already in by the end of bar 1 (09:35)", "20%",
     lambda m: m["extreme_by_bar"][1] / m["days"]),
    ("... by bar 7 (10:05)", "50%", lambda m: m["extreme_by_bar"][7] / m["days"]),
    ("... by bar 12 (10:30)", "70%", lambda m: m["extreme_by_bar"][12] / m["days"]),
    ("... by bar 15 (10:45)", "80%", lambda m: m["extreme_by_bar"][15] / m["days"]),
    ("... by bar 18 (11:00)", "90%", lambda m: m["extreme_by_bar"][18] / m["days"]),
    ("... by bar 30 (12:00)", "over 90%", lambda m: m["extreme_by_bar"][30] / m["days"]),
    ("Strong first 30 minutes later trades back to the open", "about 50% reverse",
     lambda m: m["strong_open_tests_open"] / m["strong_open"] if m["strong_open"] else None),
    ("Strong first 30 minutes, day closes on the other side of the open", "-",
     lambda m: m["strong_open_closes_other_side"] / m["strong_open"] if m["strong_open"] else None),
    ("Strong first 30 minutes, day closes beyond that 30-minute extreme", "-",
     lambda m: m["strong_open_closes_beyond_30min_extreme"] / m["strong_open"] if m["strong_open"] else None),
    ("Days that trend from the open", "about 1 in 5",
     lambda m: m["trend_from_open"] / m["days"]),
    ("After a break of the 18-bar range, the other end holds for the day", "90%",
     lambda m: m["b18_other_end_holds"] / m["b18"] if m["b18"] else None),
    ("After a break of the 18-bar range, a measured move (range height) is reached", "his target",
     lambda m: m["b18_measured_move"] / m["b18"] if m["b18"] else None),
    ("Failed 18-bar breakout then a break of the other side: no return beyond the day's extreme", "90%",
     lambda m: m["b18_failed_other_no_return"] / m["b18_failed_then_other"] if m["b18_failed_then_other"] else None),
    ("Strong bull (bear) day with a tail: the tail was made in the first 90 minutes", "90%",
     lambda m: m["tail_early"] / m["tail_days"] if m["tail_days"] else None),
]


def random_walk(n_days: int = 2000, seed: int = 1) -> list[Day]:
    """A plain random walk with the same bars (20 small steps per 5-minute bar, so highs and lows are
    real touches). Several of the claims hold partly by arithmetic; this is the yardstick for that."""
    import random
    from datetime import date, datetime, timedelta, timezone

    from ..clock import ET
    from ..models import Bar
    from .days import SLOTS, build_days
    rng = random.Random(seed)
    out, d, px, k = [], date(2016, 1, 4), 200.0, 0
    while k < n_days:
        if d.weekday() < 5:
            k += 1
            for s in range(SLOTS):
                ts = (datetime(d.year, d.month, d.day, 9, 30, tzinfo=ET) + timedelta(minutes=5 * s)).astimezone(timezone.utc)
                path = [px]
                for _ in range(20):
                    px *= 1 + rng.gauss(0, 0.0003)
                    path.append(px)
                out.append(Bar(ts, "RW", round(path[0], 2), round(max(path), 2), round(min(path), 2), round(path[-1], 2), 1000))
        d += timedelta(days=1)
    return build_days(out)["RW"]


def _total(meas: dict) -> dict:
    tot = {}
    for m in meas.values():
        for k, v in m.items():
            if isinstance(v, dict):
                tot.setdefault(k, {n: 0 for n in v})
                for n, x in v.items():
                    tot[k][n] += x
            else:
                tot[k] = tot.get(k, 0) + v
    return tot


def report(meas: dict, stamp: str, walk: dict | None = None) -> str:
    syms = list(meas)
    tot = _total(meas)

    def pct(x):
        return "-" if x is None else f"{100 * x:.0f}%"
    L = [f"# Al Brooks's opening claims measured on our data ({stamp})", "",
         f"Design years 2016-2024 only, {tot['days']} ETF-days ({', '.join(syms)}). 5-minute regular-session bars "
         "(78 a day; Brooks counts 81 on the Emini). Definitions are in research/brooks_open.py and were fixed "
         "before measuring.", "",
         "The random-walk column is a price series with no pattern at all and the same bars: where our "
         "figure is close to it, the claim holds by arithmetic and gives no edge.", "",
         "| Claim | Brooks | All ETFs | Random walk | " + " | ".join(syms) + " |",
         "|---|---|---|---|" + "---|" * len(syms)]
    for label, his, f in CLAIMS:
        rw = pct(f(walk)) if walk else "-"
        L.append(f"| {label} | {his} | {pct(f(tot))} | {rw} | " + " | ".join(pct(f(meas[s])) for s in syms) + " |")
    L += ["", f"Counts: strong opening moves {tot['strong_open']}, 18-bar breakouts {tot['b18']}, "
          f"failed-then-other {tot['b18_failed_then_other']}, tail days {tot['tail_days']}.", ""]
    return "\n".join(L) + "\n"


# -- rules drawn from the claims (stage-1 trials) ----------------------------------------------------
def o1_scan(d: Day):
    b = _breakout18(d)
    if not b or b[0] + 1 >= EXIT_SLOT:
        return None
    return b[1], b[0] + 1, EXIT_SLOT


def o1_full(d: Day):
    b = _breakout18(d)
    if not b:
        return None
    t, side, hi, lo = b
    size = hi - lo
    if side > 0:
        entry, stop, target = max(hi + TICK + SLIP, d.o[t]), lo - TICK, hi + size
    else:
        entry, stop, target = min(lo - TICK - SLIP, d.o[t]), hi + TICK, lo - size
    x, px = manage(d, t, side, stop, target)
    return [(side, t, x, entry, px)] if px else None


def _o2(d: Day):
    b = _breakout18(d)
    if not b:
        return None
    t, side, hi, lo = b
    for u in range(t + 1, LAST_ENTRY):
        if d.h[u] is None:
            continue
        if (side > 0 and d.l[u] <= lo - TICK) or (side < 0 and d.h[u] >= hi + TICK):
            return u, -side, hi, lo
    return None


def o2_scan(d: Day):
    b = _o2(d)
    if not b or b[0] + 1 >= EXIT_SLOT:
        return None
    return b[1], b[0] + 1, EXIT_SLOT


def o2_full(d: Day):
    b = _o2(d)
    if not b:
        return None
    u, side, hi, lo = b
    size = hi - lo
    day_hi, day_lo = _ext(d, 0, u)
    if side < 0:
        entry, stop, target = min(lo - TICK - SLIP, d.o[u]), day_hi + TICK, lo - size
    else:
        entry, stop, target = max(hi + TICK + SLIP, d.o[u]), day_lo - TICK, hi + size
    x, px = manage(d, u, side, stop, target)
    return [(side, u, x, entry, px)] if px else None


def o3_scan(d: Day):
    so = _strong_open(d)
    return (-so, 6, EXIT_SLOT) if so else None


def o3_full(d: Day):
    """Fade a strong first 30 minutes at 10:00, stop beyond its extreme, target the day's open."""
    so = _strong_open(d)
    if not so or d.o[6] is None:
        return None
    hi, lo = _ext(d, 0, 6)
    side, entry = -so, d.o[6]
    stop = hi + TICK if side < 0 else lo - TICK
    target = d.first_open
    if (target - entry) * side <= 0 or (entry - stop) * side <= 0:
        return None
    x, px = manage(d, 6, side, stop, target)
    return [(side, 6, x, entry, px)] if px else None


def _o4(d: Day):
    """Three trend bars in a row closing beyond their midpoints, body at least half the bar, within the
    first 6 bars: (side, index of the third bar)."""
    def kind(t):
        o, h, lo, c = d.o[t], d.h[t], d.l[t], d.c[t]
        if None in (o, h, lo, c) or h <= lo or abs(c - o) < 0.5 * (h - lo):
            return 0
        mid = (h + lo) / 2
        return 1 if c > o and c > mid else -1 if c < o and c < mid else 0
    for t in range(2, 6):
        k = kind(t)
        if k and kind(t - 1) == k and kind(t - 2) == k:
            return k, t
    return None


def o4_scan(d: Day):
    b = _o4(d)
    return (b[0], b[1] + 1, EXIT_SLOT) if b else None


def o4_full(d: Day):
    b = _o4(d)
    if not b or d.o[b[1] + 1] is None:
        return None
    side, t = b
    hi, lo = _ext(d, 0, t + 1)
    entry = d.o[t + 1]
    stop = lo - TICK if side > 0 else hi + TICK
    risk = (entry - stop) * side
    if risk <= 0:
        return None
    x, px = manage(d, t + 1, side, stop, entry + side * 2 * risk)
    return [(side, t + 1, x, entry, px)] if px else None


def o5_scan(d: Day):
    """Four completed days in a row closing above their midpoint and above their open: buy at 10:00 if
    the first 30 minutes closed below the day's open (an early sell-off); mirror for bear runs."""
    p = d.prior[-4:]
    if len(p) < 4 or d.c[5] is None or not d.first_open:
        return None
    def k(x):
        mid = (x["high"] + x["low"]) / 2
        return 1 if x["close"] > mid and x["close"] > x["open"] else -1 if x["close"] < mid and x["close"] < x["open"] else 0
    ks = {k(x) for x in p}
    if len(ks) != 1 or 0 in ks:
        return None
    side = ks.pop()
    if (d.c[5] - d.first_open) * side >= 0:
        return None
    return side, 6, EXIT_SLOT


RULES = {
    "O1s": ("After 11:00, break of the first 90 minutes' range: its way, hold to 15:55", o1_scan),
    "O1f": ("Break of the 18-bar range: stop order, stop at the other end, measured-move target", o1_full),
    "O2s": ("18-bar breakout fails and the other side breaks: that way, hold to 15:55", o2_scan),
    "O2f": ("Failed 18-bar breakout, other side: stop beyond the day's extreme, measured-move target", o2_full),
    "O3s": ("Strong first 30 minutes: fade it from 10:00, hold to 15:55", o3_scan),
    "O3f": ("Strong first 30 minutes: fade it from 10:00, stop beyond its extreme, target the open", o3_full),
    "O4s": ("Three strong trend bars in a row in the first 30 minutes: their way, hold to 15:55", o4_scan),
    "O4f": ("Three strong trend bars: their way, stop beyond the day's extreme so far, 2x target", o4_full),
    "O5s": ("Four bull (bear) days in a row: buy (sell) an early move against them at 10:00", o5_scan),
}
FULL = {"O1f", "O2f", "O3f", "O4f"}
SOURCE = "Al Brooks, trading the open videos"
