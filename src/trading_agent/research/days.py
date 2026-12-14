"""One session of one ETF, ready for pattern questions, on 5-, 15- or 60-minute bars.

Built from the stored 5-minute bars. Everything a pattern reads about earlier sessions (prior
closes, daily ATR, narrow-range days) uses completed sessions only. Bars are slots from 09:30 ET:
slot 0 is 09:30-09:35, slot 77 is 15:55-16:00.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ..clock import session_day, to_et
from ..universe import costs_for

SLOTS = 78
EXIT_SLOT = 77  # trades leave at the open of the 15:55 bar (flat by the close)
TIMEFRAMES = (5, 15, 60)


def slot_of(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return (int(h) * 60 + int(m) - 570) // 5


def hhmm(slot: int) -> str:
    m = 570 + 5 * slot
    return f"{m // 60:02d}:{m % 60:02d}"


@dataclass
class TfBar:
    start: int  # first 5-minute slot
    end: int  # last 5-minute slot (inclusive)
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass
class Day:
    symbol: str
    day: str
    o: list  # per slot, None when the bar is missing
    h: list
    l: list
    c: list
    v: list
    prior: list = field(default_factory=list)  # completed sessions, oldest first: dicts day/open/high/low/close
    tags: dict = field(default_factory=dict)
    prev: object = field(default=None, repr=False, compare=False)  # the session before (same ETF)
    _tf: dict = field(default_factory=dict, repr=False)

    # -- prices -------------------------------------------------------------------------------
    def open_at(self, slot: int) -> float | None:
        for s in range(slot, SLOTS):
            if self.o[s] is not None:
                return self.o[s]
        return None

    def close_upto(self, slot: int) -> float | None:
        """Last close at or before ``slot`` (known at the end of that bar)."""
        for s in range(slot, -1, -1):
            if self.c[s] is not None:
                return self.c[s]
        return None

    @property
    def first_open(self) -> float | None:
        return self.open_at(0)

    @property
    def prev_close(self) -> float | None:
        return self.prior[-1]["close"] if self.prior else None

    def atr(self, n: int = 14) -> float | None:
        """Daily average true range over the last ``n`` completed sessions."""
        p = self.prior[-(n + 1):]
        if len(p) < n + 1:
            return None
        trs = [max(b["high"], a["close"]) - min(b["low"], a["close"]) for a, b in zip(p, p[1:])]
        return sum(trs) / len(trs)

    def range_upto(self, slot: int) -> tuple[float, float] | None:
        hs = [x for x in self.h[:slot + 1] if x is not None]
        ls = [x for x in self.l[:slot + 1] if x is not None]
        return (max(hs), min(ls)) if hs and ls else None

    def vwap_upto(self, slot: int) -> float | None:
        pv = vol = 0.0
        for s in range(slot + 1):
            if self.c[s] is not None and self.v[s]:
                pv += (self.h[s] + self.l[s] + self.c[s]) / 3 * self.v[s]
                vol += self.v[s]
        return pv / vol if vol else None

    def tf(self, minutes: int) -> list[TfBar]:
        """Bars of ``minutes`` aligned to 09:30 (the last 60-minute bar is 15:30-16:00)."""
        if minutes in self._tf:
            return self._tf[minutes]
        k = minutes // 5
        out = []
        for a in range(0, SLOTS, k):
            idx = [s for s in range(a, min(a + k, SLOTS)) if self.o[s] is not None]
            if not idx:
                continue
            out.append(TfBar(a, min(a + k, SLOTS) - 1, self.o[idx[0]], max(self.h[s] for s in idx),
                             min(self.l[s] for s in idx), self.c[idx[-1]], sum(self.v[s] or 0 for s in idx)))
        self._tf[minutes] = out
        return out

    def cost_bps(self, price: float) -> float:
        """Round trip: half the spread on each side, in basis points of the entry price."""
        return 2 * costs_for(self.symbol).half_spread / price * 1e4

    def complete(self) -> bool:
        return sum(1 for x in self.o if x is not None) >= SLOTS - 3


def build_days(bars, prior_keep: int = 25) -> dict[str, list[Day]]:
    """Symbol -> its sessions, oldest first."""
    by: dict[tuple[str, str], list] = {}
    for b in bars:
        by.setdefault((b.symbol, session_day(b.ts)), []).append(b)
    out: dict[str, list[Day]] = {}
    for (sym, d) in sorted(by):
        rows = by[(sym, d)]
        o, h, l, c, v = ([None] * SLOTS for _ in range(5))
        for b in rows:
            t = to_et(b.ts)
            s = (t.hour * 60 + t.minute - 570) // 5
            if 0 <= s < SLOTS:
                o[s], h[s], l[s], c[s], v[s] = b.open, b.high, b.low, b.close, b.volume
        out.setdefault(sym, []).append(Day(sym, d, o, h, l, c, v))
    for sym, days in out.items():
        hist: list[dict] = []
        for n, dy in enumerate(days):
            dy.prev = days[n - 1] if n else None
            dy.prior = hist[-prior_keep:]
            hs = [x for x in dy.h if x is not None]
            if hs:
                hist.append({"day": dy.day, "open": dy.first_open, "high": max(hs),
                             "low": min(x for x in dy.l if x is not None), "close": dy.close_upto(SLOTS - 1)})
    return out
