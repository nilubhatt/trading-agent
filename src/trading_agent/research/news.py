"""Stage 2 start: news build-ups over days (Nil, Dec 14: "news are many time have a buildup so
identifying key trends and tracking it through gives a good reading").

Input: knowledge-base/research/patterns/events/news-attention.json (GDELT daily article counts per
theme, research/sources.py). Every number below was written on Dec 14 before the counts were fetched.

For a session S the features use only UTC days before S (a day's count is complete by 7-8 PM New York):
- share(day) = theme articles / all articles monitored that day (so GDELT's growth over the years
  doesn't look like a build-up);
- surge: share on the last day before S >= 3 x the median share of the 20 days before that day;
- build-up: the mean share of the 5 days before S >= 2 x the median share of the 20 days before those
  5, and the last of the 5 days >= the first (still building, not fading).
Each theme counts only for the ETFs it plausibly moves (THEME_ETFS).
"""

from __future__ import annotations

import statistics

from .days import EXIT_SLOT, Day, slot_of

SURGE_X = 3.0
BUILD_X = 2.0
BASE_DAYS = 20
BUILD_DAYS = 5

THEME_ETFS = {
    "iran": ("XLE", "GLD", "SPY"),
    "russia_ukraine": ("XLE", "UNG", "GLD", "SPY"),
    "oil_opec": ("XLE",),
    "natgas": ("UNG",),
    "fed_rates": ("SPY", "QQQ", "IWM", "XLF", "GLD"),
    "bank_stress": ("XLF", "IWM", "SPY"),
    "gold": ("GLD",),
    "chips": ("XLK", "QQQ"),
    "outbreak": ("SPY", "QQQ", "IWM", "XLE"),
    "trade_war": ("SPY", "QQQ", "XLK", "IWM"),
}


def _shares(series: dict[str, dict]) -> list[tuple[str, float]]:
    return [(d, v["n"] / v["all"]) for d, v in sorted(series.items()) if v.get("all")]


def news_tags(att: dict, sessions: list[str]) -> dict[str, dict]:
    """{session: {"news_surge": [themes], "news_build": [themes]}} using only days before each session."""
    out: dict[str, dict] = {}
    for theme, series in (att.get("daily") or {}).items():
        sh = _shares(series)
        days = [d for d, _ in sh]
        vals = [v for _, v in sh]
        j = 0
        for s in sessions:
            while j < len(days) and days[j] < s:
                j += 1
            k = j  # days[:k] are strictly before the session
            if k >= BASE_DAYS + 1:
                base = statistics.median(vals[k - 1 - BASE_DAYS:k - 1])
                if base > 0 and vals[k - 1] >= SURGE_X * base:
                    out.setdefault(s, {}).setdefault("news_surge", []).append(theme)
            if k >= BASE_DAYS + BUILD_DAYS:
                last5 = vals[k - BUILD_DAYS:k]
                base = statistics.median(vals[k - BUILD_DAYS - BASE_DAYS:k - BUILD_DAYS])
                if base > 0 and statistics.fmean(last5) >= BUILD_X * base and last5[-1] >= last5[0]:
                    out.setdefault(s, {}).setdefault("news_build", []).append(theme)
    return out


def _hit(d: Day, kind: str) -> bool:
    return any(d.symbol in THEME_ETFS.get(t, ()) for t in (d.tags or {}).get(kind, []))


def _prior_way(d: Day, back: int) -> int:
    if len(d.prior) < back + 1:
        return 0
    a, b = d.prior[-1 - back]["close"], d.prior[-1]["close"]
    return 1 if b > a else -1 if b < a else 0


def _first_half_hour(d: Day) -> int:
    o, c = d.open_at(0), d.open_at(slot_of("10:00"))
    if not o or not c:
        return 0
    return 1 if c > o else -1 if c < o else 0


def n1(d: Day):
    """Surge on a linked theme: the ETF's prior-day way, open to 15:55 (the scan also tests the fade)."""
    if not _hit(d, "news_surge"):
        return None
    w = _prior_way(d, 1)
    return (w, 1, EXIT_SLOT) if w else None


def n2(d: Day):
    """Build-up on a linked theme: the ETF's 5-day way, open to 15:55."""
    if not _hit(d, "news_build"):
        return None
    w = _prior_way(d, 5)
    return (w, 1, EXIT_SLOT) if w else None


def n3(d: Day):
    """Build-up on a linked theme: the first half hour's way, 10:00 to 15:55."""
    if not _hit(d, "news_build"):
        return None
    w = _first_half_hour(d)
    return (w, slot_of("10:00"), EXIT_SLOT) if w else None


def n4(d: Day):
    """Surge on a linked theme: the first half hour's way, 10:00 to 15:55."""
    if not _hit(d, "news_surge"):
        return None
    w = _first_half_hour(d)
    return (w, slot_of("10:00"), EXIT_SLOT) if w else None


RULES = {
    "N1": ("News surge on a linked theme: prior day's way, 09:35 to 15:55", n1),
    "N2": ("News build-up over 5 days on a linked theme: the 5-day way, 09:35 to 15:55", n2),
    "N3": ("News build-up on a linked theme: first half hour's way, 10:00 to 15:55", n3),
    "N4": ("News surge on a linked theme: first half hour's way, 10:00 to 15:55", n4),
}
SOURCE = "Nil Dec 14 (news build-ups), GDELT daily article counts"
