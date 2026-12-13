"""Run-to-run state for the live runner (it runs once a minute, so it must remember).

The engine object is pickled whole. Only our own code ever writes this blob, to a private
S3 bucket or a local file, and ``STATE_SCHEMA`` is bumped whenever the engine's shape
changes so an old blob is discarded instead of half-loaded.
"""

from __future__ import annotations

import os
import pickle
from pathlib import Path
from typing import Protocol

STATE_SCHEMA = 2  # 2: per-instrument engine, risk gate, signed settings


class StateStore(Protocol):
    def load(self) -> dict | None: ...
    def save(self, state: dict) -> None: ...


def _decode(raw: bytes | None) -> dict | None:
    if not raw:
        return None
    state = pickle.loads(raw)
    return state if state.get("schema") == STATE_SCHEMA else None


class LocalStateStore:
    def __init__(self, path: str | Path):
        self.path = Path(path)

    def load(self) -> dict | None:
        return _decode(self.path.read_bytes()) if self.path.exists() else None

    def save(self, state: dict) -> None:
        state["schema"] = STATE_SCHEMA
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_bytes(pickle.dumps(state))
        tmp.replace(self.path)


class S3StateStore:
    def __init__(self, bucket: str | None = None, key: str = "state/runner.pkl"):
        import boto3  # available in the Lambda runtime

        self.s3 = boto3.client("s3")
        self.bucket = bucket or os.environ["STATE_BUCKET"]
        self.key = key

    def load(self) -> dict | None:
        try:
            obj = self.s3.get_object(Bucket=self.bucket, Key=self.key)
        except self.s3.exceptions.NoSuchKey:
            return None
        return _decode(obj["Body"].read())

    def save(self, state: dict) -> None:
        state["schema"] = STATE_SCHEMA
        self.s3.put_object(Bucket=self.bucket, Key=self.key, Body=pickle.dumps(state))
