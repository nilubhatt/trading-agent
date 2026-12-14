"""Stage 1: chart-only patterns, written down before the scan (Nil, Dec 14: "if we can find the
patterns from the chart awesome... That will keep it simple").

Each hypothesis is a rule that, on one session of one ETF, either says nothing or gives a direction
(+1 / -1), the slot to enter (the open of the bar after the signal is complete, so nothing is
known early) and the slot to leave (15:55 unless stated: flat by the close). The scan tests both
ways: a reliably negative result means "fade it". Every rule runs on all days and, as its own
counted variant, with scheduled macro days (FOMC, CPI, jobs report) skipped, the stage-1 use of
events as a simple filter.

Ideas come from well-documented intraday effects (intraday momentum: Gao, Han, Li and Zhou 2018;
opening range and narrow-range days: Crabel 1990; gap behaviour; failed breakouts: Al Brooks) and
from the course notes. Changing a rule after the scan has run makes it a new hypothesis with a new
id, and it is counted again.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from .days import EXIT_SLOT, Day, slot_of

MACRO = ("fomc", "fomc_unscheduled", "cpi", "jobs")


@dataclass(frozen=True)
class Hypothesis:
    id: str
    words: str
    fn: Callable[[Day], tuple | list | None]
    source: str = ""
    fixed_dir: bool = False      # full-form trades with stops and targets: only "follow" counts
    macro_variant: bool = True   # also run with Fed, CPI and jobs days skipped


def _sgn(x: float) -> int:
    return 1 if x > 0 else -1 if x < 0 else 0


def _ret(side: int, entry: int, exit_: int = EXIT_SLOT):
    return (side, entry, exit_) if side and entry < exit_ else None


# -- rules ------------------------------------------------------------------------------------------
def momentum_first_half_hour(overnight: bool):
    def f(d: Day):
        c = d.close_upto(slot_of("09:55"))
        ref = d.prev_close if overnight else d.first_open
        if c is None or ref is None:
            return None
        return _ret(_sgn(c - ref), slot_of("15:30"))
    return f


def orb(tf: int, before: str = "14:00"):
    def f(d: Day):
        bars = d.tf(tf)
        if len(bars) < 3:
            return None
        hi, lo = bars[0].high, bars[0].low
        for b in bars[1:]:
            if b.end + 1 > slot_of(before):
                return None
            if b.close > hi:
                return _ret(1, b.end + 1)
            if b.close < lo:
                return _ret(-1, b.end + 1)
        return None
    return f


def gap_bucket(tf: int, lo_atr: float, hi_atr: float | None):
    def f(d: Day):
        atr, pc, op = d.atr(), d.prev_close, d.first_open
        if not atr or pc is None or op is None:
            return None
        g = (op - pc) / atr
        if abs(g) < lo_atr or (hi_atr is not None and abs(g) >= hi_atr):
            return None
        bars = d.tf(tf)
        return _ret(_sgn(g), bars[0].end + 1) if bars else None
    return f


def gap_and_go(tf: int):
    def f(d: Day):
        atr, pc, op = d.atr(), d.prev_close, d.first_open
        bars = d.tf(tf)
        if not atr or pc is None or op is None or not bars:
            return None
        g = op - pc
        if abs(g) < 0.25 * atr or _sgn(bars[0].close - bars[0].open) != _sgn(g):
            return None
        return _ret(_sgn(g), bars[0].end + 1)
    return f


def trend_day(minutes: int, min_range_atr: float):
    def f(d: Day):
        end = minutes // 5 - 1
        atr, r, c = d.atr(), d.range_upto(end), d.close_upto(end)
        if not atr or not r or c is None or r[0] - r[1] < min_range_atr * atr:
            return None
        pos = (c - r[1]) / (r[0] - r[1])
        side = 1 if pos >= 0.75 else -1 if pos <= 0.25 else 0
        return _ret(side, end + 1)
    return f


def prior_level_break(tf: int):
    def f(d: Day):
        if not d.prior:
            return None
        ph, pl = d.prior[-1]["high"], d.prior[-1]["low"]
        for b in d.tf(tf):
            if b.end + 1 > slot_of("14:00"):
                return None
            if b.close > ph:
                return _ret(1, b.end + 1)
            if b.close < pl:
                return _ret(-1, b.end + 1)
        return None
    return f


def three_bars(tf: int):
    def f(d: Day):
        bars = d.tf(tf)
        for i in range(2, len(bars)):
            if bars[i].end + 1 > slot_of("12:00"):
                return None
            s = [_sgn(b.close - b.open) for b in bars[i - 2:i + 1]]
            if s[0] and s[0] == s[1] == s[2]:
                return _ret(s[0], bars[i].end + 1)
        return None
    return f


def vwap_trend_at_1030(d: Day):
    e = slot_of("10:25")
    v_now, v_early, c = d.vwap_upto(e), d.vwap_upto(slot_of("09:55")), d.close_upto(e)
    if None in (v_now, v_early, c):
        return None
    if c > v_now and v_now > v_early:
        return _ret(1, e + 1)
    if c < v_now and v_now < v_early:
        return _ret(-1, e + 1)
    return None


def vwap_pullback(tf: int):
    def f(d: Day):
        t = vwap_trend_at_1030(d)
        if not t:
            return None
        side = t[0]
        for b in d.tf(tf):
            if b.start <= slot_of("10:25") or b.end + 1 > slot_of("14:30"):
                continue
            v = d.vwap_upto(b.end)
            if v is None:
                continue
            touched = b.low <= v if side > 0 else b.high >= v
            held = b.close > v if side > 0 else b.close < v
            if touched and held:
                return _ret(side, b.end + 1)
        return None
    return f


def nr7_orb(d: Day):
    p = d.prior[-7:]
    if len(p) < 7:
        return None
    rng = [x["high"] - x["low"] for x in p]
    if rng[-1] > min(rng):
        return None
    return orb(15, "14:00")(_with_first_30(d))


def _with_first_30(d: Day) -> Day:
    """Same day, read as 30-minute opening range via 15-minute bars: merge the first two."""
    bars = d.tf(15)
    if len(bars) < 2:
        return d
    from .days import TfBar
    first = TfBar(bars[0].start, bars[1].end, bars[0].open, max(bars[0].high, bars[1].high),
                  min(bars[0].low, bars[1].low), bars[1].close, bars[0].volume + bars[1].volume)
    clone = Day(d.symbol, d.day, d.o, d.h, d.l, d.c, d.v, d.prior, d.tags)
    clone._tf[15] = [first] + bars[2:]
    return clone


def late_extension(min_atr: float, max_atr: float | None):
    def f(d: Day):
        e = slot_of("13:55")
        atr, op, c = d.atr(), d.first_open, d.close_upto(e)
        if not atr or op is None or c is None:
            return None
        m = (c - op) / atr
        if abs(m) < min_atr or (max_atr is not None and abs(m) >= max_atr):
            return None
        return _ret(_sgn(m), e + 1)
    return f


def prior_strong_close(d: Day):
    if len(d.prior) < 15:
        return None
    p, atr = d.prior[-1], d.atr()
    rng = p["high"] - p["low"]
    if not atr or rng < 0.8 * atr:
        return None
    pos = (p["close"] - p["low"]) / rng
    side = 1 if pos >= 0.9 else -1 if pos <= 0.1 else 0
    return _ret(side, 1)


def lunch_reversal(d: Day):
    c, op = d.close_upto(slot_of("11:55")), d.first_open
    if c is None or op is None:
        return None
    return _ret(_sgn(c - op), slot_of("12:00"), slot_of("14:00"))


def last_hour(d: Day):
    c, op = d.close_upto(slot_of("14:55")), d.first_open
    if c is None or op is None:
        return None
    return _ret(_sgn(c - op), slot_of("15:00"))


def inside_day_break(d: Day):
    if len(d.prior) < 2:
        return None
    a, b = d.prior[-2], d.prior[-1]
    if not (b["high"] < a["high"] and b["low"] > a["low"]):
        return None
    return prior_level_break(15)(d)


def failed_breakout(tf: int):
    """Brooks: most breakouts of the prior day's extreme fail. A bar closes beyond the prior day's
    high (low), then one of the next two bars closes back inside: signal is the breakout's way."""
    def f(d: Day):
        if not d.prior:
            return None
        ph, pl = d.prior[-1]["high"], d.prior[-1]["low"]
        bars = d.tf(tf)
        for i, b in enumerate(bars):
            if b.end + 1 > slot_of("14:00"):
                return None
            s = 1 if b.close > ph else -1 if b.close < pl else 0
            if not s:
                continue
            for nb in bars[i + 1:i + 3]:
                if (s > 0 and nb.close < ph) or (s < 0 and nb.close > pl):
                    return _ret(s, nb.end + 1)
            return None
        return None
    return f


def opening_drive(d: Day):
    e = slot_of("09:55")
    atr, r, c, op = d.atr(), d.range_upto(e), d.close_upto(e), d.first_open
    if not atr or not r or c is None or op is None or abs(c - op) < 0.3 * atr or r[0] == r[1]:
        return None
    pos = (c - r[1]) / (r[0] - r[1])
    if c > op and pos >= 0.8:
        return _ret(1, e + 1)
    if c < op and pos <= 0.2:
        return _ret(-1, e + 1)
    return None


# -- the registry -----------------------------------------------------------------------------------
def _stage1() -> list[Hypothesis]:
    H = Hypothesis
    hs = [
        H("C01a", "Overnight plus first half hour direction, traded 15:30 to the close", momentum_first_half_hour(True),
          "Gao, Han, Li, Zhou 2018 (market intraday momentum)"),
        H("C01b", "First half hour direction (from the open), traded 15:30 to the close", momentum_first_half_hour(False),
          "Gao et al. 2018 variant"),
    ]
    for tf in (5, 15, 60):
        hs += [
            H(f"C02_{tf}", f"Opening range = first {tf}-min bar; first {tf}-min close beyond it, before 14:00", orb(tf),
              "Crabel 1990, opening range breakout"),
            H(f"C03_{tf}", f"Gap of 0.25 ATR or more and the first {tf}-min bar closes the gap's way: go with the gap",
              gap_and_go(tf), "gap and go"),
            H(f"C04s_{tf}", f"Small gap (0.1-0.5 ATR): gap's way, entered after the first {tf}-min bar",
              gap_bucket(tf, 0.1, 0.5), "gap fill vs continuation"),
            H(f"C04l_{tf}", f"Large gap (0.5 ATR or more): gap's way, entered after the first {tf}-min bar",
              gap_bucket(tf, 0.5, None), "gap fill vs continuation"),
            H(f"C06_{tf}", f"First {tf}-min close beyond the prior day's high or low, before 14:00", prior_level_break(tf),
              "prior-day levels (course: support and resistance)"),
        ]
    for tf in (5, 15):
        hs += [
            H(f"C07_{tf}", f"Three {tf}-min bars in a row the same colour before noon", three_bars(tf), "short-term momentum"),
            H(f"C08p_{tf}", f"VWAP trend at 10:30, then a {tf}-min pullback to VWAP that holds, before 14:30",
              vwap_pullback(tf), "VWAP pullback"),
            H(f"C15_{tf}", f"Breakout of the prior day's extreme on {tf}-min bars that closes back inside within two bars",
              failed_breakout(tf), "Al Brooks, failed breakouts"),
        ]
    hs += [
        H("C05_60", "Trend day: first hour range 0.5 ATR or more and closing in its top or bottom quarter",
          trend_day(60, 0.5), "Crabel / trend-day studies"),
        H("C05_30", "Trend day early: first 30 min range 0.35 ATR or more and closing in its top or bottom quarter",
          trend_day(30, 0.35), "Crabel / trend-day studies"),
        H("C08", "Price and VWAP both trending at 10:30", vwap_trend_at_1030, "VWAP trend"),
        H("C09", "Narrow-range day (smallest of 7) then a 30-min opening range breakout", nr7_orb, "Crabel 1990, NR7"),
        H("C10a", "Move from the open of 0.5-1 ATR by 14:00: its way to the close", late_extension(0.5, 1.0), "late-day trend"),
        H("C10b", "Move from the open of 1 ATR or more by 14:00: its way to the close", late_extension(1.0, None), "late-day trend"),
        H("C11", "Prior day closed in its top or bottom tenth on a wide range: that way, open to close",
          prior_strong_close, "next-day continuation"),
        H("C12", "Morning direction (open to noon), traded 12:00 to 14:00", lunch_reversal, "lunch reversal"),
        H("C13", "Direction from the open at 15:00, traded to the close", last_hour, "last-hour drift"),
        H("C14", "Inside day, then the first 15-min close beyond the prior day's high or low", inside_day_break,
          "inside-day breakout"),
        H("C16", "Opening drive: first 30 min moves 0.3 ATR or more and closes near its extreme", opening_drive,
          "opening drive"),
    ]
    return hs


STAGE1 = _stage1()


def _brooks() -> list[Hypothesis]:
    from . import brooks as bk
    hs = []
    for tf in (5, 15, 60):
        for rid, (words, _) in bk.RULES.items():
            hs.append(Hypothesis(f"{rid}s_{tf}", f"{words}; {tf}-min bars; scan form (enter next bar, hold to 15:55)",
                                 bk.scan_form(tf, rid), bk.SOURCE, macro_variant=False))
            hs.append(Hypothesis(f"{rid}f_{tf}", f"{words}; {tf}-min bars; Brooks's stop entry, stop, 2x target",
                                 bk.full_form(tf, rid), bk.SOURCE, fixed_dir=True, macro_variant=False))
    return hs


BROOKS = _brooks()


def _brooks_open() -> list[Hypothesis]:
    from . import brooks_open as bo
    return [Hypothesis(f"{rid}_5", f"{words}; 5-min bars", fn, bo.SOURCE, fixed_dir=rid in bo.FULL,
                       macro_variant=False) for rid, (words, fn) in bo.RULES.items()]


BROOKS_OPEN = _brooks_open()


def _brooks_more() -> list[Hypothesis]:
    from . import brooks_more as bm
    return [Hypothesis(f"{rid}_5", f"{words}; 5-min bars", fn, bm.SOURCE, fixed_dir=rid in bm.FULL,
                       macro_variant=False) for rid, (words, fn) in bm.RULES.items()]


BROOKS_MORE = _brooks_more()


def _news() -> list[Hypothesis]:
    from . import news
    return [Hypothesis(rid, words, fn, news.SOURCE, macro_variant=False) for rid, (words, fn) in news.RULES.items()]


NEWS = _news()


def _filings() -> list[Hypothesis]:
    from . import filings
    return [Hypothesis(rid, words, fn, filings.SOURCE, macro_variant=False) for rid, (words, fn) in filings.RULES.items()]


FILINGS = _filings()


def _scalps() -> list[Hypothesis]:
    from . import scalp as sc
    return [Hypothesis(f"{rid}_{round(st * 1e4)}{sc.SUFFIX[ex]}",
                       f"{words}; {sc.stop_label(st)} stop; exit: {sc.EXITS[ex]}; 5-min bars",
                       sc.hypothesis_fn(rid, st, ex), "Nil's 0.1% scalping goal (Dec 14)", fixed_dir=True,
                       macro_variant=False)
            for rid, (words, _) in sc.RULES.items() for ex in sc.EXITS for st in sc.STOPS]


SCALPS = _scalps()


def variants() -> list[tuple[str, Hypothesis, bool]]:
    """(variant id, hypothesis, skip macro days). Each variant on each ETF is one counted test."""
    out = []
    for h in STAGE1 + BROOKS + BROOKS_OPEN + BROOKS_MORE + NEWS + FILINGS + SCALPS:
        out.append((h.id, h, False))
        if h.macro_variant:
            out.append((h.id + "-nomacro", h, True))
    return out
