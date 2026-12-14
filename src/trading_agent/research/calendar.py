"""Event tags for every session since 2016, each defined before any price is looked at.

Two kinds:

* Rule-based (computed here): FOMC decisions (dates from the Federal Reserve's calendars, checked
  against federalreserve.gov by ``sources.check_fomc``), EIA natural gas storage (Thursday 10:30
  ET), Baker Hughes rig count (Friday 13:00 ET), monthly options expiry (third Friday), quarterly
  "quad witching", and the turn of the month. Weeks where a holiday can move a weekly release are
  left out rather than guessed.
* Fetched (``sources.py``, run in GitHub Actions where the internet is open): CPI and jobs report
  release days from bls.gov's archive, big-company earnings release times from SEC EDGAR 8-K
  filings (item 2.02), and daily insider-purchase counts from SEC's insider transaction data sets.
  Each fetched file says where it came from; a missing file means that source is skipped.

Every tag carries the time the information became public (ET), so a pattern can only act after it.
"""

from __future__ import annotations

import json
from datetime import date, timedelta

# FOMC statement days (statement at 14:00 ET). Scheduled meetings only; unscheduled actions are
# kept apart because nobody could plan for them. Source: federalreserve.gov FOMC calendars.
FOMC_SCHEDULED = {
    2016: ["01-27", "03-16", "04-27", "06-15", "07-27", "09-21", "11-02", "12-14"],
    2017: ["02-01", "03-15", "05-03", "06-14", "07-26", "09-20", "11-01", "12-13"],
    2018: ["01-31", "03-21", "05-02", "06-13", "08-01", "09-26", "11-08", "12-19"],
    2019: ["01-30", "03-20", "05-01", "06-19", "07-31", "09-18", "10-30", "12-11"],
    2020: ["01-29", "04-29", "06-10", "07-29", "09-16", "11-05", "12-16"],  # Mar 17-18 replaced by Mar 15
    2021: ["01-27", "03-17", "04-28", "06-16", "07-28", "09-22", "11-03", "12-15"],
    2022: ["01-26", "03-16", "05-04", "06-15", "07-27", "09-21", "11-02", "12-14"],
    2023: ["02-01", "03-22", "05-03", "06-14", "07-26", "09-20", "11-01", "12-13"],
    2024: ["01-31", "03-20", "05-01", "06-12", "07-31", "09-18", "11-07", "12-18"],
    2025: ["01-29", "03-19", "05-07", "06-18", "07-30", "09-17", "10-29", "12-10"],
    2026: ["01-28", "03-18", "04-29", "06-17", "07-29", "09-16", "10-28", "12-09"],
}
FOMC_UNSCHEDULED = ["2020-03-03", "2020-03-15"]  # emergency cuts (Mar 15 was a Sunday)

EVENTS_DIR = "knowledge-base/research/patterns/events"

MEGA_TECH = ("AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "AVGO")
BANKS = ("JPM", "BAC", "WFC", "C", "GS", "MS")
ENERGY = ("XOM", "CVX")


def fomc_days() -> dict[str, str]:
    out = {f"{y}-{md}": "scheduled" for y, mds in FOMC_SCHEDULED.items() for md in mds}
    out.update({d: "unscheduled" for d in FOMC_UNSCHEDULED})
    return out


# -- holidays ---------------------------------------------------------------------------------------
def _nth_weekday(y: int, m: int, weekday: int, n: int) -> date:
    d = date(y, m, 1)
    d += timedelta(days=(weekday - d.weekday()) % 7)
    return d + timedelta(weeks=n - 1)


def _last_weekday(y: int, m: int, weekday: int) -> date:
    d = date(y, m + 1, 1) - timedelta(days=1) if m < 12 else date(y, 12, 31)
    return d - timedelta(days=(d.weekday() - weekday) % 7)


def _observed(d: date) -> date:
    if d.weekday() == 5:
        return d - timedelta(days=1)
    if d.weekday() == 6:
        return d + timedelta(days=1)
    return d


def federal_holidays(y: int) -> set[date]:
    h = {_observed(date(y, 1, 1)), _nth_weekday(y, 1, 0, 3), _nth_weekday(y, 2, 0, 3), _last_weekday(y, 5, 0),
         _observed(date(y, 7, 4)), _nth_weekday(y, 9, 0, 1), _nth_weekday(y, 10, 0, 2),
         _observed(date(y, 11, 11)), _nth_weekday(y, 11, 3, 4), _observed(date(y, 12, 25))}
    if y >= 2021:
        h.add(_observed(date(y, 6, 19)))
    if _observed(date(y + 1, 1, 1)).year == y:  # Jan 1 on a Saturday is observed Dec 31
        h.add(_observed(date(y + 1, 1, 1)))
    return h


def _week(d: date) -> list[date]:
    mon = d - timedelta(days=d.weekday())
    return [mon + timedelta(days=i) for i in range(5)]


def _holiday_week(d: date, sessions: set[str], upto: int) -> bool:
    """True if a federal holiday or a market closure falls on Monday..weekday ``upto`` of d's week."""
    hol = federal_holidays(d.year) | federal_holidays(d.year - 1) | federal_holidays(d.year + 1)
    return any(x in hol or x.isoformat() not in sessions for x in _week(d)[:upto + 1])


# -- rule-based tags --------------------------------------------------------------------------------
def rule_tags(sessions: list[str]) -> dict[str, dict]:
    """Session day -> {tag: info}. ``sessions`` are the days the market was open (from the bars)."""
    ss = set(sessions)
    days = sorted(sessions)
    out: dict[str, dict] = {d: {} for d in days}
    fomc = fomc_days()
    for d in days:
        dd = date.fromisoformat(d)
        kind = fomc.get(d)
        if kind == "scheduled":
            out[d]["fomc"] = {"time": "14:00"}
        elif kind == "unscheduled":
            out[d]["fomc_unscheduled"] = {}
        if dd.weekday() == 3 and not _holiday_week(dd, ss, 3):
            out[d]["eia_gas"] = {"time": "10:30"}
        if dd.weekday() == 4 and not _holiday_week(dd, ss, 4):
            out[d]["baker_hughes"] = {"time": "13:00"}
        if dd.weekday() == 4 and 15 <= dd.day <= 21:
            out[d]["opex"] = {}
            if dd.month in (3, 6, 9, 12):
                out[d]["quad_witching"] = {}
    for i, d in enumerate(days):  # turn of the month: last session and first three of the next month
        nxt = days[i + 1] if i + 1 < len(days) else None
        if nxt and nxt[:7] != d[:7]:
            out[d]["month_end"] = {}
            for j in range(1, 4):
                if i + j < len(days) and days[i + j][:7] == nxt[:7]:
                    out[days[i + j]]["month_start"] = {"n": j}
    # the day after a scheduled FOMC day
    for i, d in enumerate(days[:-1]):
        if "fomc" in out[d]:
            out[days[i + 1]]["fomc_next_day"] = {"fomc_day": d}
    return out


# -- fetched tags -----------------------------------------------------------------------------------
def _read(files, name: str):
    text = files.read(f"{EVENTS_DIR}/{name}") if files else None
    return json.loads(text) if text else None


def add_fetched_tags(tags: dict[str, dict], files) -> dict[str, str]:
    """Merge the fetched sources into ``tags``. Returns a note per source (used or why not)."""
    notes: dict[str, str] = {}
    days = sorted(tags)
    nxt = {d: days[i + 1] for i, d in enumerate(days[:-1])}

    bls = _read(files, "bls-releases.json")
    if bls:
        for kind in ("cpi", "jobs"):
            n = 0
            for d in bls.get(kind, []):
                if d in tags:
                    tags[d][kind] = {"time": "08:30"}
                    n += 1
            notes[kind] = f"{n} release days from {bls.get('source', 'bls.gov')}"
    else:
        notes["cpi"] = notes["jobs"] = "not fetched yet"

    ern = _read(files, "earnings-8k.json")
    if ern:
        for row in ern.get("filings", []):
            day, hhmm, tk = row["date"], row["time"], row["ticker"]
            # public at the filing time: before 09:30 -> that session; after 16:00 -> the next session;
            # during the session -> that session after that time (kept as intraday)
            if hhmm < "09:30":
                target, when = day, "before_open"
            elif hhmm >= "16:00":
                target, when = nxt.get(day) or _next_session(day, days), "after_prior_close"
            else:
                target, when = day, "intraday"
            if not target or target not in tags:
                continue
            fam = "mega_tech" if tk in MEGA_TECH else "banks" if tk in BANKS else "energy" if tk in ENERGY else None
            if fam is None:
                continue
            key = f"earnings_{fam}" if when != "intraday" else f"earnings_{fam}_intraday"
            tags[target].setdefault(key, {"tickers": []})["tickers"].append(tk)
        notes["earnings"] = f"{len(ern.get('filings', []))} 8-K item 2.02 filings from SEC EDGAR"
    else:
        notes["earnings"] = "not fetched yet"

    ins = _read(files, "insider-purchases.json")
    if ins:
        tag_insider(tags, ins.get("daily", {}))
        from . import filings
        for d, kinds in filings.filing_tags(ins.get("daily", {}), days).items():
            if d in tags:
                tags[d].update(kinds)
        notes["insider"] = f"{len(ins.get('daily', {}))} filing days from SEC insider transaction data sets"
    else:
        notes["insider"] = "not fetched yet"
    att = _read(files, "news-attention.json")
    if att and att.get("daily"):
        from . import news
        nt = news.news_tags(att, days)
        for d, kinds in nt.items():
            if d in tags:
                tags[d].update(kinds)
        notes["news"] = f"news surges or build-ups on {len(nt)} sessions ({att.get('source', 'GDELT')})"
    else:
        notes["news"] = "not fetched yet"
    return notes


def _next_session(day: str, days: list[str]) -> str | None:
    for d in days:
        if d > day:
            return d
    return None


def tag_insider(tags: dict[str, dict], daily: dict[str, dict], window: int = 250, min_hist: int = 120) -> None:
    """Filings are public on their filing date; we use them from the next session's open. A day is
    "high" when the latest filing day's count of companies with open-market insider purchases is in
    the top fifth of the trailing ``window`` filing days, "low" in the bottom fifth. Only earlier
    filing days enter the window (no look-ahead)."""
    fdays = sorted(daily)
    counts = [daily[d].get("buy_issuers", 0) for d in fdays]
    sessions = sorted(tags)
    j = 0
    for s in sessions:
        while j < len(fdays) and fdays[j] < s:
            j += 1
        k = j - 1  # last filing day strictly before the session
        if k < min_hist:
            continue
        hist = sorted(counts[max(0, k - window):k])
        x = counts[k]
        lo, hi = hist[len(hist) // 5], hist[(4 * len(hist)) // 5]
        if x > hi:
            tags[s]["insider_buy_high"] = {"filing_day": fdays[k], "issuers": x}
        elif x < lo:
            tags[s]["insider_buy_low"] = {"filing_day": fdays[k], "issuers": x}


def build(sessions: list[str], files=None) -> tuple[dict[str, dict], dict[str, str]]:
    tags = rule_tags(sessions)
    notes = add_fetched_tags(tags, files)
    return tags, notes
