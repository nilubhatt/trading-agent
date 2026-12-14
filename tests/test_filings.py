"""Insider-filing rules (research/filings.py): only filing days before the session, sane tags."""

from datetime import date, timedelta

from trading_agent.research import filings, hypotheses as hy
from trading_agent.research.days import EXIT_SLOT, SLOTS, Day


def _daily(n=300, spike=None, sell_dry=None):
    start = date(2021, 1, 4)
    out = {}
    for i in range(n):
        d = (start + timedelta(days=i)).isoformat()
        buys = 10 + (i % 7)
        out[d] = {"buy_issuers": buys * (4 if spike and d in spike else 1), "buy_usd": 1e6 * (1 + i % 5),
                  "sell_usd": 1e3 if sell_dry and d in sell_dry else 5e7}
    return out


def test_tags_use_only_filing_days_before_the_session():
    daily = _daily()
    days = sorted(daily)
    s = days[200]
    t1 = filings.filing_tags(daily, [s]).get(s, {})
    changed = dict(daily)
    changed[s] = {"buy_issuers": 9999, "buy_usd": 9e12, "sell_usd": 0}   # the session's own filings
    for d in days[201:]:
        changed[d] = {"buy_issuers": 0, "buy_usd": 0, "sell_usd": 9e12}
    assert filings.filing_tags(changed, [s]).get(s, {}) == t1


def test_surge_and_ratio_tags_fire_from_the_next_session():
    days = sorted(_daily())
    spike = set(days[200:205])
    daily = _daily(spike=spike, sell_dry=spike)
    t = filings.filing_tags(daily, [days[201], days[205]])
    assert not t.get(days[201], {}).get("insider_surge")        # only 1 spike day is before it
    assert t[days[205]]["insider_surge"] and t[days[205]]["insider_ratio_high"]


def test_rules_trade_open_to_close_on_tagged_days_only():
    o = [100.0] * SLOTS
    mk = lambda tags: Day("SPY", "2022-02-11", o, o, o, o, [1] * SLOTS, [], tags)
    ids = {h.id for h in hy.FILINGS}
    assert ids == {"I1", "I2", "I3", "I4", "I5"}
    for h in hy.FILINGS:
        assert h.fn(mk({})) is None
    assert hy.FILINGS[4].fn(mk({"insider_surge": True})) == (1, 1, EXIT_SLOT)
