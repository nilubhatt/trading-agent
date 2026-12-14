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

    def get(url, pause=0.0, tries=3):
        calls.append(url)
        if "20220701" in url:
            raise RuntimeError("timeout")
        return _reply([("2022-02-24", 90)])

    out = src.fetch_gdelt(2022, 2022, get=get, sleep=lambda s: None)
    assert len(calls) == 2 * len(src.GDELT_THEMES)
    assert out["daily"]["russia_ukraine"]["2022-02-24"]["n"] == 90
    assert len(out["errors"]) == len(src.GDELT_THEMES) and "timeout" in out["errors"][0]
    assert "startdatetime=20220101000000" in calls[0] and "mode=timelinevolraw" in calls[0]


def test_gdelt_stops_asking_after_six_failures_in_a_row():
    calls = []

    def get(url, pause=0.0, tries=3):
        calls.append(url)
        raise RuntimeError("429")

    out = src.fetch_gdelt(2017, 2024, get=get, sleep=lambda s: None)
    assert len(calls) == 6 and out["daily"]["iran"] == {}
    assert any("not asked" in e for e in out["errors"])


def test_gdelt_resumes_and_skips_windows_an_earlier_run_filled():
    full = {f"2022-{m:02d}-{d:02d}": {"n": 1, "all": 10} for m in range(1, 7) for d in range(1, 29)}
    calls = []

    def get(url, pause=0.0, tries=3):
        calls.append(url)
        return _reply([("2022-08-01", 7)])

    out = src.fetch_gdelt(2022, 2022, get=get, existing={"daily": {"iran": full}}, sleep=lambda s: None)
    iran = [c for c in calls if "iran" in c]
    assert len(iran) == 1 and "startdatetime=20220701" in iran[0]
    assert out["daily"]["iran"]["2022-01-01"]["n"] == 1 and out["daily"]["iran"]["2022-08-01"]["n"] == 7


def test_gdelt_waits_longer_after_each_refusal():
    waits = []

    def get(url, pause=0.0, tries=3):
        raise RuntimeError("HTTP Error 429: Too Many Requests")

    src.fetch_gdelt(2017, 2024, get=get, sleep=waits.append)
    assert waits == [30.0, 60.0, 120.0, 240.0, 300.0]


def test_gdelt_stops_asking_once_the_time_budget_is_used():
    calls = []

    def get(url, pause=0.0, tries=3):
        calls.append(url)
        return _reply([("2022-02-24", 1)])

    out = src.fetch_gdelt(2017, 2024, get=get, sleep=lambda s: None, budget_s=30)
    assert len(calls) == 5 and any("not asked" in e for e in out["errors"])


def test_merge_attention_keeps_every_day_from_both_runs():
    a = {"fetched_at": "2026-12-14T22:00:00+00:00", "daily": {"iran": {"2022-01-01": {"n": 1, "all": 9}}}}
    b = {"fetched_at": "2026-12-15T06:00:00+00:00", "daily": {"iran": {"2022-01-01": {"n": 2, "all": 9}},
                                                            "gold": {"2022-01-02": {"n": 3, "all": 9}}}}
    m = src.merge_attention(a, b)
    assert m["daily"]["iran"]["2022-01-01"]["n"] == 2 and m["daily"]["gold"]["2022-01-02"]["n"] == 3
    assert src.merge_attention(None, b) is b


def test_nightly_news_counts_run_only_inside_aws(monkeypatch):
    from trading_agent import history_run
    monkeypatch.delenv("AWS_LAMBDA_FUNCTION_NAME", raising=False)
    assert history_run._news_counts(object(), 240) == {"status": "skipped"}
