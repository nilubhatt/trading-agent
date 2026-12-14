"""Fetch the public event sources (run in GitHub Actions; the internet is open there).

Only free, official, legally published sources, read the way the publisher offers them:

* bls.gov news release archives: CPI and Employment Situation release days (the archive file
  names carry the release date, e.g. ``cpi_01152016.htm``). Released 08:30 ET.
* SEC EDGAR company submissions: 8-K filings with item 2.02 ("Results of Operations") for a short
  list of companies that move our ETFs. EDGAR's acceptance time is when the result was public.
* SEC insider transaction data sets (Forms 3, 4, 5, one zip per quarter): per filing day, how many
  companies had an open-market insider purchase (code P) and the dollars bought and sold.
* federalreserve.gov FOMC calendars: used only to check our FOMC date list.

Each fetcher writes one JSON file under ``calendar.EVENTS_DIR`` with its source and fetch time. A
failure is recorded, not hidden, and the scan then skips that source.
"""

from __future__ import annotations

import csv
import io
import json
import os
import re
import time
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone

from . import calendar as cal

UA = "trading-agent-research/1.0 (private non-commercial research script)"
# SEC's fair-access rule asks every script to declare a name and contact email in its User-Agent, and
# www.sec.gov refuses downloads without one (the insider data sets came back 403 on Dec 14). Nil sets
# it himself as the GitHub repository SECRET SEC_USER_AGENT (e.g. "trading-agent research name@example.com"),
# so GitHub masks it in run logs; a repository variable of the same name still works. It is never
# written in code, logs, reports or the knowledge base.
SEC_UA = os.environ.get("SEC_USER_AGENT", "").strip()

# SEC central index keys (CIK) for the 8-K earnings list.
CIKS = {
    "AAPL": 320193, "MSFT": 789019, "NVDA": 1045810, "AMZN": 1018724, "GOOGL": 1652044, "META": 1326801,
    "TSLA": 1318605, "AVGO": 1730168, "JPM": 19617, "BAC": 70858, "WFC": 72971, "C": 831001,
    "GS": 886982, "MS": 895421, "XOM": 34088, "CVX": 93410,
}


def _get(url: str, binary: bool = False, tries: int = 3, pause: float = 0.25):
    last = None
    for i in range(tries):
        try:
            ua = SEC_UA if (SEC_UA and "sec.gov" in url) else UA
            req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            time.sleep(pause)  # SEC asks for no more than 10 requests a second
            return data if binary else data.decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001 - network: retry, then report
            last = e
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"{url}: {last}")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# -- BLS --------------------------------------------------------------------------------------------
BLS_PAGES = {"cpi": "https://www.bls.gov/bls/news-release/cpi.htm",
             "jobs": "https://www.bls.gov/bls/news-release/empsit.htm"}
BLS_PREFIX = {"cpi": "cpi", "jobs": "empsit"}


def parse_bls_archive(html: str, prefix: str) -> list[str]:
    days = set()
    for mm, dd, yyyy in re.findall(rf"{prefix}_(\d{{2}})(\d{{2}})(\d{{4}})\.(?:htm|pdf)", html):
        try:
            days.add(datetime(int(yyyy), int(mm), int(dd)).date().isoformat())
        except ValueError:
            continue
    return sorted(days)


def fetch_bls() -> dict:
    out: dict = {"source": "bls.gov news release archives", "fetched": _now()}
    for kind, url in BLS_PAGES.items():
        out[kind] = [d for d in parse_bls_archive(_get(url), BLS_PREFIX[kind]) if d >= "2015-01-01"]
    return out


# -- SEC EDGAR 8-K item 2.02 -------------------------------------------------------------------------
def earnings_rows(sub: dict, ticker: str) -> list[dict]:
    """Rows from one EDGAR submissions block (``filings.recent`` or an older page)."""
    rows = []
    forms, items, acc = sub.get("form", []), sub.get("items", []), sub.get("acceptanceDateTime", [])
    for i, f in enumerate(forms):
        if f != "8-K" or i >= len(items) or "2.02" not in (items[i] or ""):
            continue
        # EDGAR writes Eastern time with a "Z" suffix; it is not UTC.
        ts = acc[i][:19]
        rows.append({"ticker": ticker, "date": ts[:10], "time": ts[11:16]})
    return rows


def fetch_earnings(first_day: str = "2015-06-01") -> dict:
    out = {"source": "SEC EDGAR submissions, 8-K item 2.02", "fetched": _now(), "filings": [], "errors": {}}
    for tk, cik in CIKS.items():
        try:
            j = json.loads(_get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json"))
            out.setdefault("names", {})[tk] = j.get("name")
            blocks = [j["filings"]["recent"]]
            for f in j["filings"].get("files", []):
                if f.get("filingTo", "9999") >= first_day:
                    blocks.append(json.loads(_get(f"https://data.sec.gov/submissions/{f['name']}")))
            for b in blocks:
                out["filings"] += [r for r in earnings_rows(b, tk) if r["date"] >= first_day]
        except Exception as e:  # noqa: BLE001
            out["errors"][tk] = str(e)[:200]
    out["filings"] = sorted({(r["date"], r["time"], r["ticker"]): r for r in out["filings"]}.values(),
                            key=lambda r: (r["date"], r["time"], r["ticker"]))
    return out


# -- SEC insider transaction data sets -------------------------------------------------------------
INSIDER_URL = "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{y}q{q}_form345.zip"


def _date(s: str) -> str | None:
    s = (s or "").strip()
    for fmt in ("%d-%b-%Y", "%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(s.title() if "-" in s and s[3:6].isalpha() else s, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def insider_daily_from_zip(blob: bytes) -> dict[str, dict]:
    """Per filing day: companies with an open-market purchase (code P), dollars bought (P) and sold (S).
    Form 4 (and 4/A) only, non-derivative transactions."""
    z = zipfile.ZipFile(io.BytesIO(blob))
    names = {n.upper().split("/")[-1]: n for n in z.namelist()}
    sub = csv.DictReader(io.TextIOWrapper(z.open(names["SUBMISSION.TSV"]), "utf-8", "replace"), delimiter="\t")
    filing: dict[str, tuple[str, str]] = {}
    for r in sub:
        if (r.get("DOCUMENT_TYPE") or "").strip() not in ("4", "4/A"):
            continue
        d = _date(r.get("FILING_DATE", ""))
        if d:
            filing[r["ACCESSION_NUMBER"]] = (d, r.get("ISSUERCIK", ""))
    out: dict[str, dict] = {}
    buyers: dict[str, set] = {}
    tr = csv.DictReader(io.TextIOWrapper(z.open(names["NONDERIV_TRANS.TSV"]), "utf-8", "replace"), delimiter="\t")
    for r in tr:
        f = filing.get(r.get("ACCESSION_NUMBER", ""))
        code = (r.get("TRANS_CODE") or "").strip()
        if not f or code not in ("P", "S"):
            continue
        d, issuer = f
        try:
            usd = float(r.get("TRANS_SHARES") or 0) * float(r.get("TRANS_PRICEPERSHARE") or 0)
        except ValueError:
            usd = 0.0
        row = out.setdefault(d, {"buy_issuers": 0, "buy_usd": 0.0, "sell_usd": 0.0})
        if code == "P":
            row["buy_usd"] += usd
            buyers.setdefault(d, set()).add(issuer)
        else:
            row["sell_usd"] += usd
    for d, s in buyers.items():
        out[d]["buy_issuers"] = len(s)
    for row in out.values():
        row["buy_usd"], row["sell_usd"] = round(row["buy_usd"]), round(row["sell_usd"])
    return out


def fetch_insider(first_year: int = 2015, last_year: int | None = None) -> dict:
    last_year = last_year or datetime.now(timezone.utc).year
    out = {"source": "SEC insider transaction data sets (Forms 3, 4, 5)", "fetched": _now(), "daily": {},
           "quarters": [], "errors": {}}
    for y in range(first_year, last_year + 1):
        for q in range(1, 5):
            key = f"{y}q{q}"
            try:
                daily = insider_daily_from_zip(_get(INSIDER_URL.format(y=y, q=q), binary=True))
                for d, row in daily.items():
                    cur = out["daily"].setdefault(d, {"buy_issuers": 0, "buy_usd": 0, "sell_usd": 0})
                    for k in cur:
                        cur[k] += row[k]
                out["quarters"].append(key)
            except Exception as e:  # noqa: BLE001 - the current quarter is not published yet
                out["errors"][key] = str(e)[:200]
    out["daily"] = dict(sorted(out["daily"].items()))
    return out


# -- FOMC check -------------------------------------------------------------------------------------
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"


def fomc_page_days(html: str, year: int) -> set[str]:
    """Statement days named on a federalreserve.gov calendar page for one year (last day of each
    "Month d-d" meeting). Loose on purpose: used only to flag differences for a person to check."""
    out = set()
    for mon, d1, d2 in re.findall(rf"({MONTHS})\s*(?:/[A-Za-z]+\s*)?(\d{{1,2}})(?:\s*-\s*(\d{{1,2}}))?", html):
        m = MONTHS.split("|").index(mon) + 1
        try:
            out.add(datetime(year, m, int(d2 or d1)).date().isoformat())
        except ValueError:
            continue
    return out


def check_fomc() -> dict:
    ours = cal.fomc_days()
    out = {"source": "federalreserve.gov", "fetched": _now(), "missing_on_fed_page": [], "errors": {}}
    for y in range(2016, 2027):
        url = (f"https://www.federalreserve.gov/monetarypolicy/fomchistorical{y}.htm" if y <= 2020
               else "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm")
        try:
            html = _get(url)
            if y > 2020:  # the current page holds several years: cut out this year's panel
                i = html.find(f"{y} FOMC Meetings")
                j = html.find(f"{y - 1} FOMC Meetings")
                html = html[i:j if j > i else None] if i >= 0 else ""
            seen = fomc_page_days(html, y)
            for d, kind in ours.items():
                if d.startswith(str(y)) and kind == "scheduled" and d not in seen:
                    out["missing_on_fed_page"].append(d)
        except Exception as e:  # noqa: BLE001
            out["errors"][str(y)] = str(e)[:200]
    return out


# -- GDELT news attention (free, public) ------------------------------------------------------------
# Daily count of worldwide online news articles matching each theme, from the GDELT DOC 2.0 API
# (coverage starts January 2017). A day's count is complete at the end of that UTC day (7-8 PM New
# York), so a session may use counts up to the day before it: this is how news build-ups over days are
# tracked (Nil, Dec 14). Themes were written before looking at any result.
GDELT_URL = ("https://api.gdeltproject.org/api/v2/doc/doc?query={q}&mode=timelinevolraw&format=json"
             "&timelinesmooth=0&startdatetime={a}000000&enddatetime={b}235959")
GDELT_THEMES = {
    "iran": '(iran OR iranian) (missile OR strike OR attack OR sanctions)',
    "russia_ukraine": '(ukraine OR russia) (invasion OR troops OR attack)',
    "oil_opec": '(opec OR "oil prices" OR "crude oil")',
    "natgas": '"natural gas" (prices OR storage OR lng OR pipeline)',
    "fed_rates": '"federal reserve" (rates OR "rate hike" OR "rate cut")',
    "bank_stress": '(bank OR banks) (collapse OR failure OR crisis OR bailout)',
    "gold": '("gold prices" OR "price of gold")',
    "chips": '(semiconductor OR chipmaker OR chips) (export OR ban OR shortage OR tariff)',
    "outbreak": '(pandemic OR outbreak OR coronavirus OR covid)',
    "trade_war": '(tariff OR tariffs OR "trade war")',
}


def gdelt_rows(js: dict) -> dict[str, dict]:
    """{YYYY-MM-DD: {"n": matching articles, "all": all articles monitored}} from one API reply."""
    out = {}
    for series in js.get("timeline", []):
        for pt in series.get("data", []):
            d = pt.get("date", "")
            if len(d) >= 8:
                day = f"{d[:4]}-{d[4:6]}-{d[6:8]}"
                out[day] = {"n": int(pt.get("value", 0) or 0), "all": int(pt.get("norm", 0) or 0)}
    return out


def _window_done(rows: dict, a: str, b: str) -> bool:
    """A half-year window already holds most of its days (from an earlier run)."""
    lo, hi = f"{a[:4]}-{a[4:6]}-{a[6:]}", f"{b[:4]}-{b[4:6]}-{b[6:]}"
    return sum(1 for d in rows if lo <= d <= hi) >= 150


def fetch_gdelt(first_year: int = 2017, last_year: int | None = None, get=None, existing: dict | None = None,
                sleep=time.sleep, budget_s: float = 75 * 60) -> dict:
    """Daily article counts per theme. Resumes: windows already filled by an earlier run are skipped,
    so a run that GDELT throttles part-way is finished by the next one. GDELT allows about one request
    every 5 seconds; after a refusal we wait longer each time (30 s, 60 s, ... up to 5 min) and stop
    after 6 refusals in a row or when the time budget is used, keeping what we have."""
    get = get or _get
    last_year = min(last_year or datetime.now(timezone.utc).year, datetime.now(timezone.utc).year)
    old = (existing or {}).get("daily", {}) if isinstance(existing, dict) else {}
    daily: dict[str, dict] = {}
    errors = []
    in_a_row = 0
    spent = 0.0
    stopped = False
    for name, q in GDELT_THEMES.items():
        rows: dict[str, dict] = dict(old.get(name, {}))
        for y in range(first_year, last_year + 1):
            for a, b in ((f"{y}0101", f"{y}0630"), (f"{y}0701", f"{y}1231")):
                if _window_done(rows, a, b):
                    continue
                if not stopped and spent >= budget_s:
                    stopped = True
                if stopped:
                    errors.append(f"{name} {a}: not asked (stopped early; next run fills it)")
                    continue
                url = GDELT_URL.format(q=urllib.parse.quote(q), a=a, b=b)
                body = ""
                try:
                    body = get(url, pause=6.0, tries=1)
                    rows.update(gdelt_rows(json.loads(body)))
                    in_a_row = 0
                    spent += 6.0
                except Exception as e:  # noqa: BLE001 - one window missing is reported, not fatal
                    why = str(e)[-100:] if not body else f"not JSON: {body[:100]!r}"
                    errors.append(f"{name} {a}: {why}")
                    in_a_row += 1
                    if in_a_row >= 6 or spent >= budget_s:
                        stopped = True
                        continue
                    wait = min(300.0, 30.0 * 2 ** (in_a_row - 1))
                    sleep(wait)
                    spent += wait
        daily[name] = dict(sorted(rows.items()))
    return {"source": "GDELT DOC 2.0 API, daily article counts (timelinevolraw)", "fetched_at": _now(),
            "themes": GDELT_THEMES, "usable_from": "the session after each UTC day", "daily": daily,
            "errors": errors}


def merge_attention(a: dict | None, b: dict | None) -> dict | None:
    """Union of two news-attention files (e.g. the GitHub run's and the nightly AWS run's), per theme
    and day; on the same day the later fetch wins."""
    if not a or not b:
        return a or b
    first, second = sorted((a, b), key=lambda x: x.get("fetched_at", ""))
    out = dict(second)
    out["daily"] = {}
    for t in set(first.get("daily", {})) | set(second.get("daily", {})):
        rows = dict(first.get("daily", {}).get(t, {}))
        rows.update(second.get("daily", {}).get(t, {}))
        out["daily"][t] = dict(sorted(rows.items()))
    return out


def fetch_all(files, only: list[str] | None = None) -> dict:
    """Run each fetcher, write its file, return a summary for the log."""
    jobs = {"bls-releases.json": fetch_bls, "earnings-8k.json": fetch_earnings,
            "insider-purchases.json": fetch_insider, "fomc-check.json": check_fomc,
            "news-attention.json": fetch_gdelt}
    summary = {}
    for name, fn in jobs.items():
        if only and name.split(".")[0] not in only:
            continue
        try:
            if name == "news-attention.json":   # resumes from what earlier runs got
                prev = files.read(f"{cal.EVENTS_DIR}/{name}")
                data = fn(existing=json.loads(prev) if prev else None)
            else:
                data = fn()
            files.write(f"{cal.EVENTS_DIR}/{name}", json.dumps(data, indent=0, sort_keys=True), f"Events: {name}")
            summary[name] = {k: (len(v) if isinstance(v, (list, dict)) else v) for k, v in data.items()}
        except Exception as e:  # noqa: BLE001
            summary[name] = {"error": str(e)[:300]}
    return summary
