"""Sit out wild, choppy days unless the day is plainly going one way.

Nil, Dec 17 2026: "it is important to sit out on a very volatile day unless we know it is not
volatile. It is just going one way."

The quiet-day rule (``sit_out.py``) skips days that move too little. This is the other end: a day
that moves much more than usual. Al Brooks separates two kinds of wide day that can show the same
range:

* a **trend day** (his tight channel, "trend from the open"): price keeps making new highs (or
  lows) with small pullbacks and stays near its extreme;
* a **choppy day** (his trading range): price keeps reversing through the middle of its own range.

How it works (plain code, no AI, only bars already closed today)
---------------------------------------------------------------
1. **Wild?** Today's range so far is at least ``wild_pace`` times this ETF's usual range by the
   same time of day (average over the last ``lookback_days`` sessions). Using the same time of day
   matters: the first half hour is always busier than the rest, so the quiet-day rule's square-root
   pace would call most mornings wild. With too few past sessions, the quiet-day pace is used.
   Below ``wild_pace`` the day is ordinary and this filter does nothing.
2. **Too early to know?** On a wild day with fewer than ``chop_min_bars`` bars, no entries: we don't
   yet know which kind of day it is, and Nil's rule is to sit out unless we know.
3. **One way?** All three, on today's closes so far:
   * efficiency = |last close - first open| / sum of |close-to-close moves| is at least
     ``trend_efficiency`` (1.0 = a straight line; a random walk of 12 bars averages about 0.3);
   * the last close is in the outer third of the day's range on the side of the move (the pullback
     from the extreme is small, as in Brooks's tight channel);
   * closes have crossed the middle of the day's range at most ``trend_max_mid_crosses`` times
     (a trading range keeps reversing through its middle).
   A wild day that passes all three is a one-way day and entries are allowed; with
   ``wild_trend_with_only`` only entries in the direction of the move are allowed.
4. Otherwise the wild day is **choppy**: no new entries while it stays that way. The label is
   worked out again on every bar, so a choppy morning that turns into a clean trend opens up again.

Who may change it
-----------------
These settings sit with the quiet-day settings: only a named person (``sign-params``) may change
them, and the nightly review can't. ``chop_filter`` is off by default; it goes live only when Nil
signs it on. Tested on the design years first (``research/chop_test.py``).
"""

from __future__ import annotations

from collections import deque

ONE_WAY, CHOPPY, TOO_EARLY, ORDINARY = "one-way", "choppy", "too early", "ordinary"


def measure(bars) -> dict:
    """Plain numbers about today's bars so far (anything with open/high/low/close)."""
    if not bars:
        return {"bars": 0}
    first_open = bars[0].open
    hi = max(b.high for b in bars)
    lo = min(b.low for b in bars)
    rng = hi - lo
    closes = [b.close for b in bars]
    path = abs(closes[0] - first_open) + sum(abs(closes[i] - closes[i - 1]) for i in range(1, len(closes)))
    net = closes[-1] - first_open
    eff = abs(net) / path if path > 0 else 0.0
    # Crossings of the middle of the range as it stood at each bar (no peeking at later bars).
    crosses, side = 0, 0
    run_hi, run_lo = bars[0].high, bars[0].low
    for b in bars:
        run_hi, run_lo = max(run_hi, b.high), min(run_lo, b.low)
        mid = (run_hi + run_lo) / 2
        s = 1 if b.close > mid else (-1 if b.close < mid else 0)
        if s and side and s != side:
            crosses += 1
        if s:
            side = s
    direction = "up" if net > 0 else ("down" if net < 0 else "flat")
    if rng > 0:
        pos = (closes[-1] - lo) / rng  # 0 = at the low, 1 = at the high
        outer = pos >= 2 / 3 if direction == "up" else (pos <= 1 / 3 if direction == "down" else False)
    else:
        pos, outer = 0.5, False
    return {"bars": len(bars), "efficiency": round(eff, 3), "mid_crosses": crosses,
            "close_position": round(pos, 3), "outer_third": outer, "direction": direction}


def classify(cfg: dict, pace: float | None, bars) -> tuple[str, dict]:
    """(label, numbers). Label is ordinary, too early, one-way or choppy."""
    if pace is None or pace < cfg["wild_pace"]:
        return ORDINARY, {"pace": pace}
    m = measure(bars)
    m["pace"] = pace
    if m["bars"] < cfg["chop_min_bars"]:
        return TOO_EARLY, m
    one_way = (m["efficiency"] >= cfg["trend_efficiency"] and m["outer_third"]
               and m["mid_crosses"] <= cfg["trend_max_mid_crosses"])
    return (ONE_WAY if one_way else CHOPPY), m


def check(cfg: dict, pace: float | None, bars, side_sign: int | None = None) -> tuple[bool, str, str]:
    """(entry ok, reason, label). ``side_sign`` is +1 for a long entry, -1 for a short."""
    if not cfg.get("chop_filter", False):
        return True, "choppy-day filter off", ORDINARY
    label, m = classify(cfg, pace, bars)
    if label == ORDINARY:
        return True, "not a wild day", label
    if label == TOO_EARLY:
        return False, (f"wild day (pace {pace:.0%} of normal) and only {m['bars']} bars: too early to tell "
                       f"a one-way day from a choppy one"), label
    if label == CHOPPY:
        why = []
        if m["efficiency"] < cfg["trend_efficiency"]:
            why.append(f"efficiency {m['efficiency']:.2f} below {cfg['trend_efficiency']:.2f}")
        if not m["outer_third"]:
            why.append("price pulled back out of the outer third of the range")
        if m["mid_crosses"] > cfg["trend_max_mid_crosses"]:
            why.append(f"crossed the middle {m['mid_crosses']} times")
        return False, f"wild choppy day (pace {pace:.0%} of normal): " + ", ".join(why), label
    want = 1 if m["direction"] == "up" else -1
    if cfg.get("wild_trend_with_only", False) and side_sign is not None and side_sign != want:
        return False, f"wild one-way {m['direction']} day: only entries with the move", label
    return True, f"wild but one-way {m['direction']} (efficiency {m['efficiency']:.2f})", label


class RangeProfile:
    """For one ETF: the day's range so far after each 5-minute bar, for recent sessions."""

    def __init__(self, maxlen: int = 30):
        self.days: deque[list[float]] = deque(maxlen=maxlen)
        self.today: list[float] = []
        self.hi: float | None = None
        self.lo: float | None = None

    def start_day(self) -> None:
        if self.today:
            self.days.append(self.today)
        self.today, self.hi, self.lo = [], None, None

    def update(self, slot: int, high: float, low: float) -> None:
        self.hi = high if self.hi is None else max(self.hi, high)
        self.lo = low if self.lo is None else min(self.lo, low)
        if slot < 0:
            return
        while len(self.today) < slot:  # a missing bar: carry the range forward
            self.today.append(self.today[-1] if self.today else 0.0)
        r = self.hi - self.lo
        if len(self.today) == slot:
            self.today.append(r)
        else:
            self.today[slot] = r

    def ratio(self, slot: int, lookback: int, min_days: int) -> float | None:
        """Today's range by ``slot`` / the usual range by that slot. None with too little history."""
        past = [d[slot] for d in list(self.days)[-lookback:] if len(d) > slot and d[slot] > 0]
        if len(past) < min_days or slot >= len(self.today):
            return None
        usual = sum(past) / len(past)
        return round(self.today[slot] / usual, 3) if usual > 0 else None

    def seed(self, days: list[list[float]]) -> None:
        self.days.clear()
        self.days.extend(d for d in days if d)


def profiles_from_bars(bars, bar_minutes: int = 5) -> dict[str, list[list[float]]]:
    """Range-so-far paths per symbol per regular session, oldest first (live warm-up)."""
    from .clock import et_time, session_day, parse_hhmm

    start, end = parse_hhmm("09:30"), parse_hhmm("16:00")
    by: dict[str, dict[str, RangeProfile]] = {}
    for b in sorted(bars, key=lambda x: x.ts):
        t = et_time(b.ts)
        if not (start <= t < end):
            continue
        prof = by.setdefault(b.symbol, {}).setdefault(session_day(b.ts), RangeProfile())
        prof.update(slot_of(t, bar_minutes), b.high, b.low)
    return {s: [p.today for _, p in sorted(days.items())] for s, days in by.items()}


def slot_of(t, bar_minutes: int = 5) -> int:
    """Bar index from 09:30 ET (``t`` is the bar's start time)."""
    return (t.hour * 60 + t.minute - 570) // bar_minutes
