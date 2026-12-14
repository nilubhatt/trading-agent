"""GDELT news-attention fetch (research/sources.py): parsing and error handling, no network."""

import json

from trading_agent.research import sources as src


def _reply(days):
    return json.dumps({"timeline": [{"series": "Article Count",
                                     "data": [{"date": d.replace("-", "") + "T000000Z", "value": v, "norm": 1000}
                                              for d, v in days]}]})


def test_gdelt_rows_and_fetch_keep_one_count_per_day():
    assert src.gdelt_rows(json.loads(_reply([("2022-02-23", 5), ("2022-02-24", 90)]))) == {
        "2022-02-23": {"n": 5, "all": 1000}, "2022-02-24": {"n": 90, "all": 1000}}
    calls = []

    def get(url, pause=0.0):
        calls.append(url)
        if "20220701" in url:
            raise RuntimeError("timeout")
        return _reply([("2022-02-24", 90)])

    out = src.fetch_gdelt(2022, 2022, get=get)
    assert len(calls) == 2 * len(src.GDELT_THEMES)
    assert out["daily"]["russia_ukraine"]["2022-02-24"]["n"] == 90
    assert len(out["errors"]) == len(src.GDELT_THEMES) and "timeout" in out["errors"][0]
    assert "startdatetime=20220101000000" in calls[0] and "mode=timelinevolraw" in calls[0]


def test_gdelt_stops_asking_after_six_failures_in_a_row():
    calls = []

    def get(url, pause=0.0):
        calls.append(url)
        raise RuntimeError("429")

    out = src.fetch_gdelt(2017, 2024, get=get)
    assert len(calls) == 6 and out["daily"]["iran"] == {}
    assert any("skipped" in e for e in out["errors"])
