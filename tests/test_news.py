"""News build-ups (research/news.py): only days before the session are used; themes map to ETFs."""

from datetime import date, timedelta

from trading_agent.research import news
from trading_agent.research.days import Day, EXIT_SLOT, SLOTS


def _att(theme, spike_days, base=10, spike=60):
    start = date(2022, 1, 1)
    daily = {}
    for i in range(60):
        d = (start + timedelta(days=i)).isoformat()
        daily[d] = {"n": spike if d in spike_days else base, "all": 1000}
    return {"daily": {theme: daily}}


def test_surge_counts_from_the_next_session_only():
    att = _att("russia_ukraine", {"2022-02-10"})
    t = news.news_tags(att, ["2022-02-10", "2022-02-11", "2022-02-14"])
    assert "2022-02-10" not in t                       # the day itself isn't complete yet
    assert t["2022-02-11"]["news_surge"] == ["russia_ukraine"]
    assert "news_surge" not in t.get("2022-02-14", {})  # the last day before the 14th is the 13th


def test_build_up_needs_five_days_still_rising():
    days = {f"2022-02-{x:02d}" for x in range(5, 10)}
    att = _att("natgas", days, spike=30)
    t = news.news_tags(att, ["2022-02-10"])
    assert t["2022-02-10"]["news_build"] == ["natgas"]


def _day(sym, tags):
    o = [100.0 + 0.01 * s for s in range(SLOTS)]
    prior = [{"day": "2022-02-09", "open": 99, "high": 101, "low": 98, "close": 98.0},
             {"day": "2022-02-10", "open": 98, "high": 101, "low": 97, "close": 99.5}]
    return Day(sym, "2022-02-11", o, [x + 0.05 for x in o], [x - 0.05 for x in o], o, [1] * SLOTS, prior, tags)


def test_rules_trade_only_the_linked_etfs():
    tags = {"news_surge": ["natgas"]}
    assert news.n1(_day("UNG", tags)) == (1, 1, EXIT_SLOT)
    assert news.n1(_day("XLK", tags)) is None
    assert news.n4(_day("UNG", tags))[0] == 1
