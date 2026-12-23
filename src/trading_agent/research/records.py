"""Common records for every test (knowledge-base/rules/test-records.md).

A test module may provide ``records(result) -> dict`` returning
``{"versions": [{"key", "stage", "count": "old"|"fresh", "passed", "summary": {...},
"daily": {day: usd}, "trades": [{...}]}], "rule_page": str}``; the cand handler then writes
knowledge-base/research/records/<prefix>-<stamp>/index.jsonl, daily.csv.gz and trades.csv.gz.
"""

from __future__ import annotations

import csv
import gzip
import io
import json
import subprocess

ROOT = "knowledge-base/research/records"
TRADE_FIELDS = ["key", "sym", "side", "entry_ts", "exit_ts", "entry_price", "exit_price", "qty", "costs", "net",
                "exit_reason", "tags"]


def _commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:  # noqa: BLE001
        return ""


def _gz(text: str) -> bytes:
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as f:
        f.write(text.encode())
    return buf.getvalue()


def build(rec: dict, prefix: str, stamp: str, design_years: list[str]) -> dict[str, bytes]:
    """File name -> bytes for one run's records."""
    folder = f"{ROOT}/{prefix}-{stamp}"
    commit = _commit()
    index, daily, trades = [], io.StringIO(), io.StringIO()
    dw = csv.writer(daily)
    dw.writerow(["date", "key", "net_usd"])
    tw = csv.DictWriter(trades, fieldnames=TRADE_FIELDS, extrasaction="ignore")
    tw.writeheader()
    for v in rec.get("versions", []):
        index.append({"key": v["key"], "stage": v.get("stage", prefix), "count": v.get("count", "fresh"),
                      "passed": bool(v.get("passed")), "summary": v.get("summary", {}), "rule_page": rec.get("rule_page", ""),
                      "commit": commit, "design_years": design_years,
                      "files": {"daily": f"{folder}/daily.csv.gz", "trades": f"{folder}/trades.csv.gz"}})
        for d in sorted(v.get("daily", {})):
            dw.writerow([d, v["key"], round(v["daily"][d], 2)])
        for t in v.get("trades", []):
            row = {**t, "key": v["key"]}
            if isinstance(row.get("tags"), (dict, list)):
                row["tags"] = json.dumps(row["tags"], sort_keys=True)
            tw.writerow(row)
    return {f"{folder}/index.jsonl": "".join(json.dumps(x, sort_keys=True) + "\n" for x in index).encode(),
            f"{folder}/daily.csv.gz": _gz(daily.getvalue()), f"{folder}/trades.csv.gz": _gz(trades.getvalue())}
