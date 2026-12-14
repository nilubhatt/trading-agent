"""Congress trades (Quiver): kept slim, fetched once a day, never leaks the key."""

import json

from trading_agent.research import quiver as Q
from trading_agent.storage import LocalFileStore


def test_refresh_writes_slim_rows_once_a_day_and_hides_the_key(tmp_path):
    files = LocalFileStore(tmp_path)
    assert Q.refresh(files, None, "2026-12-15")["status"] == "no key yet"
    calls = []

    def get(url, key):
        calls.append(url)
        return [{"Representative": "A", "ReportDate": "2024-03-01T00:00:00", "TransactionDate": "2024-02-01",
                 "Ticker": "NVDA", "Transaction": "Purchase", "Range": "$1,001 - $15,000", "Amount": 1001,
                 "House": "Senate", "Party": "D", "ExcessReturn": 3.2}, {"Ticker": None}]
    out = Q.refresh(files, "secret-key-123", "2026-12-15", get=get)
    assert out == {"status": "fetched", "rows": 1}
    data = json.loads(files.read(Q.OUT_PATH))
    assert data["rows"][0]["ReportDate"] == "2024-03-01" and "ExcessReturn" not in data["rows"][0]
    assert Q.refresh(files, "secret-key-123", "2026-12-15", get=get)["status"] == "already fetched"
    assert len(calls) == 1

    def bad(url, key):
        raise RuntimeError(f"HTTP 401 for key {key}")
    assert Q.refresh(files, "secret-key-123", "2026-12-16", get=bad)["status"] == "error"
    assert "secret-key-123" not in files.read(Q.OUT_PATH)
