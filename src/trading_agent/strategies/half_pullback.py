"""50% pullback of an intraday trend leg with a symmetric 1:1 bracket (index ETFs). OFF by default.

Candidate 4 of the senior expert's ranked list (knowledge-base/sme/ranked.md, Dec 21 2026). The rule was
written before any test in ``knowledge-base/strategies/half_pullback/README.md``; this module follows it.
No tunable settings (``param_space`` is empty): only Nil can turn it on.

Bull leg (bear is the mirror), 5-minute regular-hours bars numbered from 1 (bar 1 = 09:30-09:35):
- H = a k=2 swing high at bar h (high strictly above the 2 bars on each side) that is the day's high,
  confirmed at the close of bar h+2, with h+2 in bars 7-66.
- L = the most recent k=2 swing low of the day before bar h. Needs H - L >= 3.0 x R20 (R20 = mean range of
  the last 20 bars, carried across days, at the confirmation bar) and, at bar h, at least 14 of the last
  20 closes above the 20-bar EMA (EMA of 5-minute closes, carried across days).
- M = L + 0.5 x (H - L), on a whole cent (a half cent goes deeper into the pullback). If no bar after h up
  to the confirmation bar traded at or below M, a buy limit at M is live for the next 12 bars (never past
  the bar ending 15:55); it is cancelled once a bar trades above H (a bar that does both counts as above H
  first) and fills only on a bar whose low is at least 1 cent through M.
- Stop 1 cent below L, target H + 1 cent counted only when traded through.

``LegScanner`` finds those orders and their fill bars; the history test's step 1 (research/half_pullback_test.py)
uses the same scanner, so the measurement and the trading test see exactly the same orders.

Live engine adaptation (the engine has no resting limit orders): on the bar that would fill the limit, emit
a market Signal at that bar's close (filled at the next open), stop 1 cent beyond L; skip if that close is not
beyond L or the risk from that close is more than 1.5 x R20. ``half_pullback`` exits once a bar closes beyond
the target (out at the next open), else 15:55; ``half_pullback_close`` (the control) holds to 15:55. At most
2 trades per ETF per day; skip scheduled FOMC days, days that opened 1.5%+ from the prior close and days after
an outsized day (prior range > 2.5 x the 20 days before it).
"""

from __future__ import annotations

from ..clock import et_time, session_day
from ..models import Side, Signal
from ..research.calendar import fomc_days
from .base import BarContext, Strategy
from .registry import register

EMA_N = 20
ALPHA = 2 / (EMA_N + 1)
TREND_BARS, TREND_MIN = 20, 14
K = 2                          # swing points: strictly beyond the 2 bars on each side
FIRST_CONFIRM, LAST_CONFIRM = 7, 66
LEG_R = 3.0
LIVE_BARS = 12
LAST_BAR = 77                  # the bar ending 15:55 (flat by 15:55)
MAX_RISK_R = 1.5
MAX_TRADES = 2
GAP_MAX = 0.015
BIG_DAY_X = 2.5
RANGE_DAYS = 20
_FOMC = {d for d, kind in fomc_days().items() if kind == "scheduled"}


def cents(x: float) -> int:
    return int(round(x * 100))


def bar_number(ts) -> int:
    t = et_time(ts)
    return (t.hour * 60 + t.minute - 570) // 5 + 1


class MB:
    """A bar seen from one side, in whole cents: for the bear side prices are negated and high/low swap."""
    __slots__ = ("high", "low", "close")

    def __init__(self, b, s: int):
        if s > 0:
            self.high, self.low, self.close = cents(b.high), cents(b.low), cents(b.close)
        else:
            self.high, self.low, self.close = -cents(b.low), -cents(b.high), -cents(b.close)


class LegScanner:
    """Bar-by-bar finder of the rule's 50% pullback limit orders and the bars that fill them.

    ``on_bar`` returns one event per order that a bar fills (low 1 cent through M, without first trading
    beyond H). An order is used up by its fill bar whatever the caller then does with it (one per leg).
    Prices in events are real dollars: ``extreme`` = H (bull) or the leg's low (bear), ``start`` = L or
    the leg's swing high, ``mid`` = M, ``stop`` = 1 cent beyond start, ``target`` = 1 cent beyond extreme.
    """

    def __init__(self):
        self.days: list[dict] = []
        self.ema: float | None = None
        self.ranges: list[float] = []
        self.sides: list[int] = []      # +1 close above the EMA, -1 below, last 20 bars (across days)
        self.seq: list = []

    def start_day(self) -> None:
        if self.seq:
            prev = self.seq
            self.days.append({"open": prev[0].open, "high": max(x.high for x in prev),
                              "low": min(x.low for x in prev), "close": prev[-1].close})
            del self.days[:-(RANGE_DAYS + 5)]
        self.seq = []
        self.day: dict[int, object] = {}         # bar number -> bar
        self.trend: dict[int, tuple[int, int]] = {}
        self.ordinary: bool | None = None
        self.orders: dict[int, dict | None] = {1: None, -1: None}

    def _ordinary_day(self, b) -> bool:
        if len(self.days) < RANGE_DAYS + 1:
            return False
        if session_day(b.ts) in _FOMC:
            return False
        prev = self.days[-1]
        if prev["close"] and abs(self.seq[0].open / prev["close"] - 1) >= GAP_MAX:
            return False
        avg = sum(d["high"] - d["low"] for d in self.days[-RANGE_DAYS - 1:-1]) / RANGE_DAYS
        return not (avg > 0 and prev["high"] - prev["low"] > BIG_DAY_X * avg)

    def r20(self) -> float:
        return sum(self.ranges) / len(self.ranges) if self.ranges else 0.0

    def _swing(self, i: int, s: int, high: bool) -> MB | None:
        if any(j not in self.day for j in range(i - K, i + K + 1)):
            return None
        mb = {j: MB(self.day[j], s) for j in range(i - K, i + K + 1)}
        c = mb[i]
        others = [mb[j] for j in mb if j != i]
        if high and all(c.high > o.high for o in others):
            return c
        if not high and all(c.low < o.low for o in others):
            return c
        return None

    def _leg(self, s: int, n: int, r20: float) -> dict | None:
        h = n - K
        if h < 1 + K:
            return None
        top = self._swing(h, s, True)
        if top is None:
            return None
        H = top.high
        if any(MB(self.day[j], s).high > H for j in self.day if j < h):
            return None                                   # not the day's high
        up, dn = self.trend.get(h, (0, 0))
        if (up if s > 0 else dn) < TREND_MIN:
            return None
        L = None
        for i in range(h - 1, K, -1):                     # the most recent swing low before H
            low = self._swing(i, s, False)
            if low is not None:
                L = low.low
                break
        if L is None or H - L < LEG_R * r20 * 100:
            return None
        M = (H + L) // 2                                  # half a cent goes deeper into the pullback
        if any(MB(self.day[j], s).low <= M for j in range(h + 1, n + 1) if j in self.day):
            return None                                   # already traded at M before the order
        return {"s": s, "h": h, "H": H, "L": L, "M": M, "placed": n, "last": min(n + LIVE_BARS, LAST_BAR)}

    def on_bar(self, b) -> list[dict]:
        self.ema = b.close if self.ema is None else self.ema + ALPHA * (b.close - self.ema)
        self.ranges.append(b.high - b.low)
        del self.ranges[:-20]
        self.sides.append(1 if b.close > self.ema else -1 if b.close < self.ema else 0)
        del self.sides[:-TREND_BARS]
        n = bar_number(b.ts)
        self.seq.append(b)
        self.day[n] = b
        if len(self.sides) >= TREND_BARS:
            self.trend[n] = (sum(1 for x in self.sides if x > 0), sum(1 for x in self.sides if x < 0))
        if self.ordinary is None:
            self.ordinary = self._ordinary_day(b)
        if not self.ordinary:
            return []
        r20 = self.r20()
        events = []
        for s in (1, -1):
            o = self.orders[s]
            if o is None:
                continue
            if n > o["last"]:
                self.orders[s] = None
                continue
            m = MB(b, s)
            if m.high > o["H"]:
                self.orders[s] = None                     # traded beyond H first: cancelled
            elif m.low <= o["M"] - 1:
                self.orders[s] = None
                events.append({"side": s, "bar": n, "h": o["h"], "placed": o["placed"],
                               "extreme": round(s * o["H"] / 100, 2), "start": round(s * o["L"] / 100, 2),
                               "mid": round(s * o["M"] / 100, 2), "stop": round(s * (o["L"] - 1) / 100, 2),
                               "target": round(s * (o["H"] + 1) / 100, 2), "r20": r20,
                               "H_c": o["H"], "L_c": o["L"], "M_c": o["M"]})
            elif n >= o["last"]:
                self.orders[s] = None
        if FIRST_CONFIRM <= n <= LAST_CONFIRM and r20 > 0:
            for s in (1, -1):
                o = self._leg(s, n, r20)
                if o is not None:
                    self.orders[s] = o
        return events


@register
class HalfPullback(Strategy):
    name = "half_pullback"
    summary = "Buy (sell) the 50% pullback of an intraday trend leg, stop beyond the leg's start, target its extreme (index ETFs)"
    source = "Senior expert's candidate 4 (Dec 21 2026): Brooks lessons 44-46 (50% pullback is a 60/40 1:1 bet), Nison 50% retracement; not yet tested"
    param_space = {}
    use_target = True

    def __init__(self, params: dict, symbol: str):
        super().__init__(params, symbol)
        self.scan = LegScanner()
        self.trades = 0
        self.target: float | None = None

    def start_day(self) -> None:
        self.scan.start_day()
        self.trades = 0
        self.target = None

    def on_bar(self, ctx: BarContext) -> Signal | None:
        events = self.scan.on_bar(ctx.bar)       # every fill uses up its order, taken or not
        for ev in events:
            if not ctx.entries_allowed or self.trades >= MAX_TRADES:
                continue
            s = ev["side"]
            c = cents(ctx.bar.close)
            if s * c <= s * cents(ev["start"]):
                continue                                  # close not beyond the leg's start
            risk = s * (ctx.bar.close - ev["stop"])
            if risk <= 0 or risk > MAX_RISK_R * ev["r20"]:
                continue
            self.target = ev["target"]
            word = "bull" if s > 0 else "bear"
            return Signal(ctx.symbol, Side.LONG if s > 0 else Side.SHORT, ev["stop"],
                          f"50% pullback of the {word} leg {ev['start']:.2f}-{ev['extreme']:.2f}: traded through "
                          f"{ev['mid']:.2f}; stop {ev['stop']:.2f}, target {ev['target']:.2f}", self.name)
        return None

    def on_trade_opened(self, trade) -> None:
        self.trades += 1

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        if not self.use_target or self.target is None:
            return True
        c, t = cents(ctx.bar.close), cents(self.target)
        reached = c < t if trade.side.sign < 0 else c > t
        return not reached        # False = out at the next open: the leg's extreme was traded through


@register
class HalfPullbackClose(HalfPullback):
    name = "half_pullback_close"
    summary = "half_pullback, held to 15:55 (no target): the control"
    source = "Control version of the pre-registered 50% pullback (Dec 21 2026); not yet tested"
    use_target = False
