"""Politicians and big funds, part 1: company insiders' own trades (SEC Forms 4), market-wide.

Nil, Dec 14: "need to look at the filings if key politicians and hedge fund billionaires... They give
out what's cooking". Insiders (officers, directors, 10% owners) must file a Form 4 within two business
days of a trade; SEC publishes the filings the day they come in. We use each filing only from the
session AFTER its filing day, so nothing here was unknown at the time.

What these rules ask: when many companies' insiders are buying their own shares with their own money
(open-market purchases, code P), does the market or a sector ETF move that day? The research on this
(e.g. aggregate insider buying ahead of market rebounds) is about weeks and months, not one session,
and we stay flat by the close, so a weak or no result is the expected outcome. Every number below was
written on Dec 14 before the data was fetched.

Fund holdings (13F) come out up to 45 days after each quarter, so they are not used for intraday
trading here. Members of Congress: Quiver Quant data once Nil's one-month trial key is stored.
"""

from __future__ import annotations

import statistics

from .days import EXIT_SLOT, Day

WINDOW = 250      # trailing filing days for "high" / "low"
MIN_HIST = 120
RATIO_DAYS = 5    # filing days in the buy-ratio window
SURGE_BASE = 60   # filing days in the surge baseline
SURGE_X = 2.0


def filing_tags(daily: dict[str, dict], sessions: list[str]) -> dict[str, dict]:
    """{session: {"insider_ratio_high": True, "insider_ratio_low": True, "insider_surge": True}} from
    filing days strictly before each session."""
    fdays = sorted(daily)
    buy = [float(daily[d].get("buy_usd", 0)) for d in fdays]
    sell = [float(daily[d].get("sell_usd", 0)) for d in fdays]
    cnt = [float(daily[d].get("buy_issuers", 0)) for d in fdays]
    ratio = []
    for k in range(len(fdays)):
        a = sum(buy[max(0, k - RATIO_DAYS + 1):k + 1])
        b = sum(sell[max(0, k - RATIO_DAYS + 1):k + 1])
        ratio.append(a / (a + b) if a + b > 0 else 0.0)
    out: dict[str, dict] = {}
    j = 0
    for s in sorted(sessions):
        while j < len(fdays) and fdays[j] < s:
            j += 1
        k = j - 1
        if k < MIN_HIST:
            continue
        hist = sorted(ratio[max(0, k - WINDOW):k])
        lo, hi = hist[len(hist) // 5], hist[(4 * len(hist)) // 5]
        tag = {}
        if ratio[k] > hi:
            tag["insider_ratio_high"] = True
        elif ratio[k] < lo:
            tag["insider_ratio_low"] = True
        if k >= SURGE_BASE + RATIO_DAYS:
            base = statistics.median(cnt[k - RATIO_DAYS - SURGE_BASE + 1:k - RATIO_DAYS + 1])
            if base > 0 and statistics.fmean(cnt[k - RATIO_DAYS + 1:k + 1]) >= SURGE_X * base:
                tag["insider_surge"] = True
        if tag:
            out[s] = tag
    return out


def _on(d: Day, key: str):
    return (1, 1, EXIT_SLOT) if (d.tags or {}).get(key) else None


RULES = {
    "I1": ("Many companies' insiders bought on the last filing day (top fifth of the year): long, 09:35 to 15:55",
           lambda d: _on(d, "insider_buy_high")),
    "I2": ("Few companies' insiders bought on the last filing day (bottom fifth): long, 09:35 to 15:55",
           lambda d: _on(d, "insider_buy_low")),
    "I3": ("Insider buying vs selling over 5 filing days in the top fifth of the year: long, 09:35 to 15:55",
           lambda d: _on(d, "insider_ratio_high")),
    "I4": ("Insider buying vs selling over 5 filing days in the bottom fifth: long, 09:35 to 15:55",
           lambda d: _on(d, "insider_ratio_low")),
    "I5": ("Insider buying spree: companies buying over 5 filing days >= 2x the usual: long, 09:35 to 15:55",
           lambda d: _on(d, "insider_surge")),
}
SOURCE = "Nil Dec 14 (politicians and big funds); SEC insider transaction data sets (Form 4)"
