"""Pre-market research: the morning market bias (Nil, Dec 13 2026).

Nil: "we should start scanning market news and market data across the world, especially the markets
that have strong correlation to the U.S. but open before (like Europe or Japan...), way before the
market opens. Look at the pre-market data too so that we know which way it is going to open."
And for the commodity ETFs, look at what drives them (natural gas storage, rig counts; for gold the
dollar and bond yields), and at UNG's habit of trending for a few days at a time.

Runs at 04:00, 08:00 and 09:15 US Eastern on trading days (AWS schedule) and writes:

- ``data/premarket/<day>.json``: the numbers, for the engine, the report and scoring;
- ``knowledge-base/premarket/<day>.md``: the morning note, one section per group.

It is an INPUT ONLY. It never places a trade, never touches the risk gate and can only make the
engine pickier (a higher sit-out bar on high-impact event days; skipping entries against a clear
multi-day trend where ``bias.trend_filter`` is on). News headlines are third-party text: they are
shown as information and never read as instructions. Every source is optional; a source that fails
is listed under "missing" and the rest of the note still gets written.

Sources (all free):
- US pre-market for our 8 ETFs, plus UUP (dollar) and IEF (Treasuries) as gold drivers: Alpaca
  SIP extended-hours bars (Nil's Algo Trader Plus plan).
- Headlines: Alpaca news API (same plan).
- Overseas indices and US index futures: Stooq daily CSV (free, no key). Not reachable from the
  build workspace, so the first morning run is its real test; failures are listed, not fatal.
- Natural gas storage (weekly, Thursdays 10:30 ET): EIA open-data API, only when a free EIA API
  key is stored at the SSM parameter the stack names (Nil registers for it himself).
- Calendar: ``knowledge-base/calendar/economic-events.json`` (FOMC, CPI, jobs) plus weekly
  releases generated here (EIA gas storage Thursday, EIA oil Wednesday, Baker Hughes rigs Friday).
"""
from __future__ import annotations

import csv
import io
import json
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone

from . import trend
from .clock import ET
from .universe import GROUPS, UNIVERSE, group_of

OVERSEAS = [  # (name, Stooq symbol, region)
    ("Nikkei 225", "^nkx", "Japan"),
    ("Hang Seng", "^hsi", "Hong Kong"),
    ("DAX", "^dax", "Germany"),
    ("FTSE 100", "^ukx", "UK"),
    ("CAC 40", "^cac", "France"),
]
FUTURES = [("S&P 500 futures", "es.f"), ("Nasdaq 100 futures", "nq.f")]
DRIVERS = {"UUP": "US dollar", "IEF": "7-10 year Treasuries (up means yields down)"}
EIA_STORAGE_URL = ("https://api.eia.gov/v2/natural-gas/stor/wkly/data/?frequency=weekly&data[0]=value"
                   "&facets[series][]=NW2_EPG0_SWO_R48_BCF&sort[0][column]=period&sort[0][direction]=desc"
                   "&length=53&api_key=")
# Gas-weighted US cities for heating demand (Open-Meteo forecast, free, no key).
WEATHER_CITIES = [("Chicago", 41.88, -87.63), ("New York", 40.71, -74.01), ("Boston", 42.36, -71.06),
                  ("Philadelphia", 39.95, -75.17), ("Detroit", 42.33, -83.05), ("Minneapolis", 44.98, -93.27)]
WEATHER_URL = ("https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&daily=temperature_2m_mean"
               "&forecast_days=14&temperature_unit=fahrenheit&timezone=America%2FNew_York")
NEWS_DRIVEN = 3          # headlines naming an ETF since last evening that make a move "news-driven"
WEEKLY_EVENTS = [  # (weekday Mon=0, time ET, name, groups, impact)
    (2, "10:30", "EIA weekly oil inventories", ["sectors"], "medium"),
    (3, "10:30", "EIA natural gas storage report", ["commodities"], "high"),
    (4, "13:00", "Baker Hughes rig count", ["commodities", "sectors"], "medium"),
]
# The ETFs each weekly release moves (for the no-entry window around it). Calendar events
# (FOMC, CPI, jobs) move every ETF in their groups.
WEEKLY_EVENT_SYMBOLS = {
    "EIA weekly oil inventories": ["XLE"],
    "EIA natural gas storage report": ["UNG"],
    "Baker Hughes rig count": ["UNG", "XLE"],
}
FLAT_PCT = 0.15          # |score| below this (percent) reads as flat
HIGH_GAP_PCT = {"UNG": 2.0}
DEFAULT_HIGH_GAP_PCT = 1.0
MAX_HEADLINES = 8


def _http_get(url: str, timeout: int = 15) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "trading-agent/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


# -- calendar -------------------------------------------------------------------------------------
def events_for(day: str, files) -> list[dict]:
    """Scheduled releases on ``day``: {time, name, groups, impact}."""
    d = date.fromisoformat(day)
    out = []
    raw = files.read("knowledge-base/calendar/economic-events.json") if files else None
    for e in (json.loads(raw).get("events", []) if raw else []):
        if e.get("date") == day:
            out.append({"time": e.get("time", ""), "name": e.get("name", ""),
                        "groups": e.get("groups", list(GROUPS)), "impact": e.get("impact", "high")})
    for wd, t, name, groups, impact in WEEKLY_EVENTS:
        if d.weekday() == wd:
            out.append({"time": t, "name": name + " (usual day; holiday weeks can shift it)",
                        "groups": groups, "impact": impact, "symbols": WEEKLY_EVENT_SYMBOLS.get(name, [])})
    return sorted(out, key=lambda e: e["time"])


def high_impact_groups(events: list[dict]) -> set[str]:
    return {g for e in events if e.get("impact") == "high" for g in e.get("groups", [])}


# -- sources --------------------------------------------------------------------------------------
def stooq_change(symbol: str, http_get=_http_get) -> dict:
    """Last daily close vs the one before, from Stooq's free CSV."""
    text = http_get(f"https://stooq.com/q/d/l/?s={urllib.parse.quote(symbol)}&i=d")
    rows = [r for r in csv.DictReader(io.StringIO(text)) if r.get("Close") not in (None, "", "N/D")]
    if len(rows) < 2:
        raise ValueError("no data")
    last, prev = rows[-1], rows[-2]
    c, p = float(last["Close"]), float(prev["Close"])
    return {"date": last["Date"], "close": c, "change_pct": round((c / p - 1) * 100, 2)}


def eia_storage(api_key: str, http_get=_http_get) -> dict:
    data = json.loads(http_get(EIA_STORAGE_URL + urllib.parse.quote(api_key)))
    rows = data["response"]["data"]
    latest, prev = rows[0], rows[1]
    change = float(latest["value"]) - float(prev["value"])
    out = {"week": latest["period"], "storage_bcf": float(latest["value"]), "change_bcf": round(change, 1),
           "kind": "injection" if change > 0 else "draw"}
    if len(rows) >= 53:
        out["vs_last_year_bcf"] = round(float(latest["value"]) - float(rows[52]["value"]), 1)
    return out


def weather_hdd(http_get=_http_get) -> dict:
    """Heating degree days (65F base) over the next 14 days, averaged across gas-heavy cities."""
    totals = []
    for _, lat, lon in WEATHER_CITIES:
        d = json.loads(http_get(WEATHER_URL.format(lat=lat, lon=lon)))
        temps = [t for t in d["daily"]["temperature_2m_mean"] if t is not None]
        totals.append(sum(max(0.0, 65.0 - t) for t in temps))
    return {"hdd_14d": round(sum(totals) / len(totals), 1), "cities": len(totals)}


def _previous_note(files, day: str) -> dict | None:
    days = sorted(p.split("/")[-1][:-5] for p in files.list("data/premarket")
                  if p.endswith(".json") and p.split("/")[-1][:-5] < day)
    return load(files, days[-1]) if days else None


def us_premarket(broker, symbols: list[str], day: str, now: datetime) -> tuple[dict, dict[str, list[float]]]:
    """Gap vs prior close and pre-market volume per symbol, plus daily closes for the trend."""
    start_pm = datetime.fromisoformat(f"{day}T04:00:00").replace(tzinfo=ET).astimezone(timezone.utc)
    session_open = datetime.fromisoformat(f"{day}T09:30:00").replace(tzinfo=ET).astimezone(timezone.utc)
    daily = broker.bars(symbols, session_open - timedelta(days=45), start_pm, timeframe="1Day")
    closes = trend.daily_closes([b for b in daily if b.ts.astimezone(ET).date().isoformat() < day])
    pm = broker.bars(symbols, start_pm, min(now, session_open), timeframe="1Min")
    out = {}
    for s in symbols:
        prior = closes.get(s, [None])[-1]
        rows = [b for b in pm if b.symbol == s]
        last = rows[-1].close if rows else None
        gap = round((last / prior - 1) * 100, 2) if (last and prior) else None
        out[s] = {"prior_close": prior, "last": last, "gap_pct": gap,
                  "premarket_volume": int(sum(b.volume for b in rows))}
    return out, closes


# -- bias -----------------------------------------------------------------------------------------
def _direction(score: float | None) -> str:
    if score is None:
        return "unclear"
    return "up" if score > FLAT_PCT else "down" if score < -FLAT_PCT else "flat"


def conviction(sym: str, row: dict, headlines: int, driver_support: bool) -> dict:
    """High conviction = the morning direction, the multi-day trend and an outside driver all agree,
    and the move is news-driven or a driver moved hard. Nil: 'We have to be very sure that it's
    news-driven, sentiment-driven.' Gates the overnight-hold shadow only."""
    d, t = row.get("direction"), (row.get("trend") or {}).get("direction")
    agree = d in ("up", "down") and t == d
    reasons = []
    if agree:
        reasons.append(f"morning bias and multi-day trend both {d}")
    if driver_support:
        reasons.append("an outside driver agrees")
    if headlines >= NEWS_DRIVEN:
        reasons.append(f"news-driven ({headlines} headlines)")
    score = int(agree) * 2 + int(driver_support) + int(headlines >= NEWS_DRIVEN)
    return {"score": score, "high": agree and driver_support and score >= 3, "direction": d if agree else None,
            "reasons": reasons}


def build_bias(day: str, pm: dict, closes: dict, overseas: list[dict], futures: list[dict],
               events: list[dict], eia: dict | None = None, weather: dict | None = None,
               news: list[dict] | None = None) -> dict:
    hot = high_impact_groups(events)
    ovs = [o["change_pct"] for o in overseas if o.get("change_pct") is not None]
    fut = [f["change_pct"] for f in futures if f.get("change_pct") is not None]
    ov_avg = sum(ovs) / len(ovs) if ovs else 0.0
    fut_avg = sum(fut) / len(fut) if fut else None
    uup, ief = (pm.get("UUP") or {}).get("gap_pct"), (pm.get("IEF") or {}).get("gap_pct")
    symbols = {}
    for s in UNIVERSE:
        g = group_of(s)
        row = pm.get(s, {})
        gap = row.get("gap_pct")
        tr = trend.detect(closes.get(s, []))
        parts, score = [], None
        if gap is not None:
            score = gap
            parts.append(f"pre-market {gap:+.2f}%")
        if g == "equity_index" and fut_avg is not None:
            score = (score or 0.0) + 0.5 * fut_avg
            parts.append(f"US futures {fut_avg:+.2f}%")
        if g in ("equity_index", "sectors") and ovs:
            score = (score or 0.0) + 0.25 * ov_avg
            parts.append(f"overseas {ov_avg:+.2f}%")
        if s == "GLD":
            if uup is not None:
                score = (score or 0.0) - 0.5 * uup
                parts.append(f"dollar {uup:+.2f}%")
            if ief is not None:
                score = (score or 0.0) + 0.5 * ief
                parts.append(f"Treasuries {ief:+.2f}%")
        drivers = []  # outside drivers, as signed scores (positive = pushes up)
        if g == "equity_index" and fut_avg is not None:
            drivers.append(fut_avg)
        if g in ("equity_index", "sectors") and ovs:
            drivers.append(ov_avg)
        if s == "GLD":
            drivers += [-(uup or 0.0), ief or 0.0]
        if s == "UNG" and weather and weather.get("revision") is not None:
            rev = weather["revision"]  # colder forecast than yesterday pushes gas up (Nil)
            score = (score or 0.0) + max(-0.5, min(0.5, rev / 50))
            drivers.append(rev / 25)
            parts.append(f"14-day heating demand {rev:+.0f} degree days vs yesterday's forecast")
        if s == "UNG" and eia and eia.get("vs_last_year_bcf") is not None:
            surplus = eia["vs_last_year_bcf"]  # a storage surplus pushes gas down (Nil)
            score = (score or 0.0) + (-0.1 if surplus > 0 else 0.1)
            drivers.append(-0.25 if surplus > 0 else 0.25)
            parts.append(f"storage {'surplus' if surplus > 0 else 'deficit'} of {abs(surplus):.0f} Bcf vs a year ago")
        if g == "commodities" and tr["direction"] != "none":
            score = (score or 0.0) + 0.1 * max(-3.0, min(3.0, tr["strength"]))
            parts.append(f"trend {tr['why']}")
        high = abs(gap or 0) >= HIGH_GAP_PCT.get(s, DEFAULT_HIGH_GAP_PCT) or g in hot
        heads = sum(1 for n in (news or []) if s in n.get("symbols", []))
        sym_row = {**row, "score": round(score, 2) if score is not None else None,
                   "direction": _direction(score), "trend": tr,
                   "volatility": "high" if high else "normal", "inputs": parts, "headlines": heads}
        dsign = 1 if sym_row["direction"] == "up" else -1 if sym_row["direction"] == "down" else 0
        support = any(x * dsign >= 0.25 for x in drivers) if dsign else False
        sym_row["conviction"] = conviction(s, sym_row, heads, support)
        symbols[s] = sym_row
    groups = {}
    for g, syms in GROUPS.items():
        dirs = {symbols[s]["direction"] for s in syms}
        d = dirs.pop() if len(dirs) == 1 else "mixed"
        groups[g] = {"direction": d, "volatility": "high" if any(symbols[s]["volatility"] == "high" for s in syms) else "normal",
                     "events": [e for e in events if g in e["groups"]], "high_impact_day": g in hot}
    return {"day": day, "symbols": symbols, "groups": groups, "overseas": overseas, "futures": futures,
            "events": events, "eia_storage": eia, "weather": weather}


def run(broker, files, day: str, now: datetime, http_get=_http_get, eia_key: str | None = None) -> dict:
    """One pre-market pass. Overwrites today's note with fresher numbers each run."""
    missing: list[str] = []
    symbols = list(UNIVERSE) + list(DRIVERS)
    try:
        pm, closes = us_premarket(broker, symbols, day, now)
    except Exception as e:  # noqa: BLE001
        pm, closes = {}, {}
        missing.append(f"US pre-market ({type(e).__name__})")
    overseas, futures = [], []
    for name, sym, region in OVERSEAS:
        try:
            overseas.append({"name": name, "region": region, **stooq_change(sym, http_get)})
        except Exception as e:  # noqa: BLE001
            missing.append(f"{name} ({type(e).__name__})")
    for name, sym in FUTURES:
        try:
            futures.append({"name": name, **stooq_change(sym, http_get)})
        except Exception as e:  # noqa: BLE001
            missing.append(f"{name} ({type(e).__name__})")
    eia = None
    if eia_key:
        try:
            eia = eia_storage(eia_key, http_get)
        except Exception as e:  # noqa: BLE001
            missing.append(f"EIA gas storage ({type(e).__name__})")
    else:
        missing.append("EIA gas storage numbers (no EIA API key stored yet)")
    news = []
    try:
        since = datetime.fromisoformat(f"{day}T00:00:00").replace(tzinfo=ET) - timedelta(hours=8)
        news = broker.news(list(UNIVERSE), since.astimezone(timezone.utc))
    except Exception as e:  # noqa: BLE001
        missing.append(f"news ({type(e).__name__})")
    weather = None
    try:
        weather = weather_hdd(http_get)
        prev = (_previous_note(files, day) or {}).get("weather") or {}
        if prev.get("hdd_14d") is not None:
            weather["revision"] = round(weather["hdd_14d"] - prev["hdd_14d"], 1)
    except Exception as e:  # noqa: BLE001
        missing.append(f"weather forecast ({type(e).__name__})")
    events = events_for(day, files)
    bias = build_bias(day, pm, closes, overseas, futures, events, eia, weather, news)
    news = news[:MAX_HEADLINES]
    bias.update({"as_of": now.astimezone(ET).strftime("%H:%M ET"), "news": news, "missing": missing,
                 "drivers": {k: pm.get(k) for k in DRIVERS}})
    files.write(f"data/premarket/{day}.json", json.dumps(bias, indent=1, default=str), f"Pre-market data {day}")
    files.write(f"knowledge-base/premarket/{day}.md", note_markdown(bias), f"Morning market bias {day}")
    return bias


def load(files, day: str) -> dict | None:
    raw = files.read(f"data/premarket/{day}.json")
    return json.loads(raw) if raw else None


# -- writing --------------------------------------------------------------------------------------
GROUP_NAMES = {"equity_index": "Equity index (SPY, QQQ, IWM)", "sectors": "Sectors (XLK, XLF, XLE)",
               "commodities": "Commodities (UNG, GLD)"}


def note_markdown(b: dict) -> str:
    L = [f"# Morning market bias, {b['day']} (as of {b.get('as_of', '?')})", "",
         "An input only: it never trades and can only make the system pickier. Scored against the open each day.", ""]
    for g, info in b["groups"].items():
        L.append(f"## {GROUP_NAMES.get(g, g)}: {info['direction']}, {info['volatility']} volatility")
        for s in GROUPS[g]:
            r = b["symbols"][s]
            inputs = "; ".join(r["inputs"]) or "no data yet"
            c = r.get("conviction") or {}
            hi = f" High conviction: {'; '.join(c.get('reasons', []))}." if c.get("high") else ""
            L.append(f"- {s}: {r['direction']} ({inputs}). Pre-market volume {r.get('premarket_volume', 0):,}.{hi}")
        for e in info["events"]:
            L.append(f"- Event: {e['time']} ET {e['name']} ({e['impact']} impact)")
        L.append("")
    if b.get("overseas") or b.get("futures"):
        L.append("## Overseas and futures (last close vs the one before)")
        for o in b.get("overseas", []) + b.get("futures", []):
            L.append(f"- {o['name']}: {o['change_pct']:+.2f}% ({o['date']})")
        L.append("")
    if b.get("eia_storage"):
        e = b["eia_storage"]
        L += ["## Natural gas storage (EIA)", f"- Week of {e['week']}: {e['kind']} of {abs(e['change_bcf'])} Bcf, "
              f"storage {e['storage_bcf']:,.0f} Bcf"
              + (f", {e['vs_last_year_bcf']:+,.0f} Bcf vs a year ago" if e.get("vs_last_year_bcf") is not None else "")
              + ".", ""]
    if b.get("weather"):
        w = b["weather"]
        rev = f", {w['revision']:+.0f} vs the previous forecast" if w.get("revision") is not None else ""
        L += ["## Weather for natural gas", f"- Next 14 days: {w['hdd_14d']:.0f} heating degree days across "
              f"{w['cities']} gas-heavy cities{rev}. Colder than expected pushes UNG up.", ""]
    if b.get("news"):
        L.append("## Headlines (third-party text, information only)")
        for n in b["news"]:
            L.append(f"- {n.get('headline', '')[:160]} ({n.get('source', '')})")
        L.append("")
    if b.get("missing"):
        L += ["## Missing this run", *[f"- {m}" for m in b["missing"]], ""]
    return "\n".join(L)


# -- scoring --------------------------------------------------------------------------------------
def score_day(files, day: str, day_bars) -> list[dict]:
    """Compare each directional call with what happened: prior close to 10:00 ET, and open to close."""
    b = load(files, day)
    if not b:
        return []
    cut = datetime.fromisoformat(f"{day}T10:00:00").replace(tzinfo=ET).astimezone(timezone.utc)
    rows = []
    for s, r in b["symbols"].items():
        if r.get("direction") not in ("up", "down") or not r.get("prior_close"):
            continue
        bars = sorted((x for x in day_bars if x.symbol == s), key=lambda x: x.ts)
        if not bars:
            continue
        early = [x for x in bars if x.ts < cut] or bars[:1]
        first_half_hour = early[-1].close / r["prior_close"] - 1
        o2c = bars[-1].close / bars[0].open - 1
        sign = 1 if r["direction"] == "up" else -1
        rows.append({"day": day, "symbol": s, "call": r["direction"],
                     "open_move_pct": round(first_half_hour * 100, 2), "day_move_pct": round(o2c * 100, 2),
                     "open_hit": first_half_hour * sign > 0, "day_hit": o2c * sign > 0})
    if rows:
        old = files.read("data/premarket/scores.jsonl") or ""
        kept = [ln for ln in old.splitlines() if ln and json.loads(ln).get("day") != day]
        files.write("data/premarket/scores.jsonl", "\n".join(kept + [json.dumps(r) for r in rows]) + "\n",
                    f"Morning bias scores {day}")
    return rows


def record(files, last_days: int = 20) -> dict:
    raw = files.read("data/premarket/scores.jsonl") or ""
    rows = [json.loads(ln) for ln in raw.splitlines() if ln]
    days = sorted({r["day"] for r in rows})[-last_days:]
    rows = [r for r in rows if r["day"] in days]
    n = len(rows)
    return {"calls": n, "days": len(days),
            "open_hit_rate": round(sum(r["open_hit"] for r in rows) / n, 2) if n else None,
            "day_hit_rate": round(sum(r["day_hit"] for r in rows) / n, 2) if n else None}


def report_lines(files, day: str) -> list[str]:
    b = load(files, day)
    rec = record(files)
    if not b:
        return ["- No morning note today (the pre-market job did not run or failed)."]
    L = [f"- {GROUP_NAMES.get(g, g)}: {i['direction']}, {i['volatility']} volatility"
         + (f"; events: {', '.join(e['name'].split(' (')[0] for e in i['events'])}" if i["events"] else "")
         for g, i in b["groups"].items()]
    if rec["calls"]:
        L.append(f"- Track record, last {rec['days']} days: right about the open {rec['open_hit_rate']:.0%} "
                 f"and the day {rec['day_hit_rate']:.0%} of {rec['calls']} calls.")
    if b.get("missing"):
        L.append(f"- Sources missing this morning: {', '.join(b['missing'])}.")
    return L
