"""Ordinary vs big-news sessions: flags use only what was known by the open; scans and lead checks
judge on ordinary sessions and report the flagged ones apart."""

from test_brooks_rules import _walk

from trading_agent.research import ordinary as od
from trading_agent.research import scan as rs
from trading_agent.research.days import build_days


def test_news_shock_windows_and_report_days_are_flagged():
    by = build_days(_walk(60, 3))
    d = by["SPY"][30]
    od_days = od._shock_days()
    assert "2020-03-16" in od_days and "2022-02-24" in od_days and "2025-06-13" not in od_days
    assert all(k < "2025-01-01" for k in od_days)  # the vault is never named
    # a QQQ day with mega-cap earnings before the open is a big report day; SPY's same day is not
    by["QQQ"] = [type(d)("QQQ", d.day, d.o, d.h, d.l, d.c, d.v, prior=d.prior, tags={"earnings_mega_tech": {"tickers": ["NVDA"]}})]
    fl = od.flags(by)
    assert "NVDA" in fl["QQQ"][d.day]
    assert fl["SPY"].get(d.day) is None or "report" not in fl["SPY"][d.day]


def test_price_shock_uses_only_the_prior_session_and_the_open():
    by = build_days(_walk(80, 4))
    days = by["SPY"]
    d = days[40]
    p = [dict(x) for x in d.prior]
    p[-1]["high"], p[-1]["low"] = p[-1]["close"] * 1.05, p[-1]["close"] * 0.95  # a huge prior range
    d.prior = p
    assert "prior session range" in od.flags(by)["SPY"][d.day]
    # the same day's own later bars never matter: changing them leaves the flag as it was
    before = od.flags(by)["SPY"].get(days[41].day)
    days[41].h = [x * 1.2 if x else x for x in days[41].h]
    assert od.flags(by)["SPY"].get(days[41].day) == before


def test_ordinary_scan_leaves_flagged_days_out_and_marks_ids(tmp_path):
    bars = _walk(120, 6)
    res = rs.scan(bars, None, ["SPY"], log=lambda *_: None, only="C13", ordinary=True)
    assert res["ordinary_only"] and all(r["variant"].endswith("~ord") for r in res["results"])
    assert "Ordinary sessions only" in rs.report(res)


def test_lead_check_on_ordinary_days_reports_flagged_days_apart():
    from trading_agent.research import ladder as rl
    bars = _walk(140, 7)  # 2016: the January 2016 shock window is inside
    res = rl.check(bars, None, ["C13~ord|SPY"], runs=20)
    r = res[0]
    assert r["ordinary_only"] and r["flagged"]["sessions"] >= 4
    assert "Big-news sessions left out" in rl.report(res, "x")


def test_ladder_fade_lead_turns_the_trades_round(tmp_path):
    from test_brooks_rules import _walk
    from trading_agent.research import ladder
    from trading_agent.storage import LocalFileStore
    files = LocalFileStore(tmp_path)
    bars = _walk(300, 31)
    follow, fade = ladder.check(bars, files, ["Q75s_5|SPY", "Q75s_5|SPY|fade"], runs=20)
    assert follow["trades"] == fade["trades"] > 100
    # both ways pay the spread, so the two totals add up to minus the costs
    assert follow["net_bps_total"] + fade["net_bps_total"] < 0
