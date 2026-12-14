"""Ordinary sessions vs big-news sessions (Nil, Dec 14 2026: "strategies that fail on big events days
like 2008 crash or Covid lockdown or Iran war.. are all fine.. those days requires purely news
trading... these rules should cover rest 95% of trading sessions").

Chart rules are judged on ordinary sessions. Flagged sessions are reported apart (never hidden);
later the news layer decides whether to sit them out. This rule was written on Dec 14 2026 BEFORE
looking at how any rule did on these days, and it is not to be tuned to results.

A session of an ETF is flagged when any of these holds:

1. News-shock windows (dated list below; every date is in the 2016-2024 design years). These are
   the sessions where the news itself drove the market. Live, the news layer has to recognise them.
2. Price shock known by the open: SPY's prior session range was at least 2.5x its average range
   over the 20 sessions before it, or SPY opened 1.5% or more away from its prior close.
3. Big report days for that ETF's biggest holdings (earnings released before the open or after the
   prior close, from SEC 8-K filings): mega-cap tech for QQQ and XLK, big banks for XLF, Exxon and
   Chevron for XLE.

Scheduled macro days (FOMC, CPI, jobs) are handled by the existing -nomacro variants instead.
"""

from __future__ import annotations

from datetime import date, timedelta

# (first day, last day inclusive, what happened)
NEWS_SHOCKS = [
    ("2016-01-04", "2016-01-07", "China circuit breakers, oil collapse"),
    ("2016-06-24", "2016-06-28", "Brexit vote result"),
    ("2016-11-09", "2016-11-09", "US election result"),
    ("2018-02-05", "2018-02-09", "volatility blow-up (VIX funds)"),
    ("2018-12-24", "2018-12-26", "Christmas Eve sell-off and rebound"),
    ("2020-01-03", "2020-01-08", "US strike on Soleimani, Iran missile response"),
    ("2020-02-24", "2020-04-30", "Covid crash and lockdowns"),
    ("2022-02-24", "2022-03-09", "Russia invades Ukraine"),
    ("2023-03-10", "2023-03-17", "Silicon Valley Bank and bank failures"),
    ("2024-04-12", "2024-04-15", "Iran's strike on Israel"),
    ("2024-08-05", "2024-08-05", "yen carry-trade unwind"),
    ("2024-10-01", "2024-10-01", "Iran's missile attack on Israel"),
]

REPORT_FAMILY = {"QQQ": ("earnings_mega_tech",), "XLK": ("earnings_mega_tech",),
                 "XLF": ("earnings_banks",), "XLE": ("earnings_energy",)}

RANGE_X = 2.5
GAP_PCT = 0.015


def _shock_days() -> dict[str, str]:
    out = {}
    for a, b, why in NEWS_SHOCKS:
        d, e = date.fromisoformat(a), date.fromisoformat(b)
        while d <= e:
            out[d.isoformat()] = why
            d += timedelta(days=1)
    return out


def flags(by_sym: dict) -> dict[str, dict[str, str]]:
    """ETF -> {session day: reason} for every flagged session (only what was known by the open)."""
    shocks = _shock_days()
    spy = {}
    days = by_sym.get("SPY", [])
    for d in days:
        p = d.prior
        if len(p) < 21:
            continue
        rng = [x["high"] - x["low"] for x in p[-21:]]
        last, avg = rng[-1], sum(rng[:-1]) / 20
        pc = p[-1]["close"]
        fo = d.first_open
        if avg and last >= RANGE_X * avg:
            spy[d.day] = f"SPY's prior session range was {last / avg:.1f}x normal"
        elif pc and fo and abs(fo / pc - 1) >= GAP_PCT:
            spy[d.day] = f"SPY opened {100 * (fo / pc - 1):+.1f}% from its prior close"
    out: dict[str, dict[str, str]] = {}
    for sym, ds in by_sym.items():
        f = out.setdefault(sym, {})
        fam = REPORT_FAMILY.get(sym, ())
        for d in ds:
            if d.day in shocks:
                f[d.day] = shocks[d.day]
            elif d.day in spy:
                f[d.day] = spy[d.day]
            else:
                hit = [k for k in fam if k in (d.tags or {})]
                if hit:
                    f[d.day] = "big report day: " + ", ".join(t for k in hit for t in d.tags[k].get("tickers", []))
    return out


def share_flagged(by_sym: dict, fl: dict) -> dict[str, float]:
    return {s: len(fl.get(s, {})) / len(ds) for s, ds in by_sym.items() if ds}
