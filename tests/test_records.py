"""Common test records (research/records.py): one index line per version, daily and trade files, readable back."""

import csv
import gzip
import io
import json

from trading_agent.research import records


def test_build_writes_index_daily_and_trades():
    rec = {"rule_page": "knowledge-base/strategies/x/README.md", "versions": [
        {"key": "X|A", "stage": "x", "count": "fresh", "passed": False, "summary": {"net": 1.0},
         "daily": {"2016-01-05": 1.5, "2016-01-04": -0.5},
         "trades": [{"sym": "SPY", "side": 1, "entry_ts": "t0", "exit_ts": "t1", "net": 1.0, "tags": {"always_in": "long"}}]}]}
    out = records.build(rec, "x", "2026-12-23", ["2016"])
    idx = [json.loads(x) for x in out["knowledge-base/research/records/x-2026-12-23/index.jsonl"].decode().splitlines()]
    assert idx[0]["key"] == "X|A" and idx[0]["count"] == "fresh" and idx[0]["design_years"] == ["2016"]
    daily = list(csv.reader(io.StringIO(gzip.decompress(out["knowledge-base/research/records/x-2026-12-23/daily.csv.gz"]).decode())))
    assert daily[0] == ["date", "key", "net_usd"] and daily[1][0] == "2016-01-04"
    trades = list(csv.DictReader(io.StringIO(gzip.decompress(out["knowledge-base/research/records/x-2026-12-23/trades.csv.gz"]).decode())))
    assert trades[0]["key"] == "X|A" and json.loads(trades[0]["tags"]) == {"always_in": "long"}
