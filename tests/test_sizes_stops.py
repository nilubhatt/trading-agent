"""Sizes and stops (research/sizes_stops_test.py): the stop simulation on hand-made days."""

from trading_agent.research import sizes_stops_test as ss

DAYS = ["2020-01-02", "2020-01-03", "2020-01-06", "2020-01-07"]


def test_night_counts_toward_the_day_stop_and_blocks_the_pair():
    on = [{"day": "2020-01-02", "exit_day": "2020-01-03", "net": -1500.0, "notional": 5000.0}]
    pair = [{"day": "2020-01-03", "ts": "a", "net": 300.0, "notional": 50_000.0}]
    t = ss.simulate(DAYS, on, pair, 1.0, 1.0, "T")
    x = ss.simulate(DAYS, on, pair, 1.0, 1.0, "X")
    assert t["daily"][1] == -1500.0 and t["day_stops"] == 1
    assert x["daily"][1] == -1200.0 and x["day_stops"] == 0


def test_a_day_stop_skips_the_evening_buy():
    on = [{"day": "2020-01-03", "exit_day": "2020-01-06", "net": 100.0, "notional": 5000.0}]
    pair = [{"day": "2020-01-03", "ts": "a", "net": -1200.0, "notional": 1.0}]
    s = ss.simulate(DAYS, on, pair, 1.0, 1.0, "T")
    assert s["daily"][2] == 0.0          # the weekend hold was never bought
    n = ss.simulate(DAYS, on, pair, 1.0, 1.0, "N")
    assert n["daily"][2] == 100.0


def test_total_stop_ends_trading_and_halt_cost_counts_what_followed():
    pair = [{"day": d, "ts": "a", "net": v, "notional": 1.0} for d, v in zip(DAYS, [-6000.0, -5000.0, 400.0, 300.0])]
    s = ss.simulate(DAYS, [], pair, 1.0, 1.0, "L3")   # 3% day stop doesn't bind a single trade; 20% total
    assert s["halted_on"] is None
    s = ss.simulate(DAYS, [], pair, 1.0, 1.0, "T")
    assert s["halted_on"] == "2020-01-03" and s["daily"][2:] == [0.0, 0.0]
    st = ss.stats(s, DAYS, ["2020"], ss.simulate(DAYS, [], pair, 1.0, 1.0, "N")["daily"])
    assert st["halt_cost"] == 700.0


def test_weekend_split():
    on = [{"day": "2020-01-03", "exit_day": "2020-01-06", "net": -10.0},
          {"day": "2020-01-06", "exit_day": "2020-01-07", "net": 5.0},
          {"day": "2019-12-24", "exit_day": "2019-12-26", "net": 2.0}]
    w = ss.weekends(on)
    assert w["weekend"]["n"] == 1 and w["single"]["n"] == 1 and w["holiday"]["n"] == 1


def test_uptrend_rule():
    closes = [100.0 + i for i in range(150)]
    assert ss._uptrend(closes, 149) and not ss._uptrend(closes, 50)
