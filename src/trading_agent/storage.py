"""Where the knowledge base, bar data, journal and params live.

``FileStore`` hides whether we are writing to a local checkout of the repo (laptop, Duet
routine, tests) or to the private S3 bucket the AWS Lambdas use (synced with GitHub by a
scheduled GitHub Actions job). Every knowledge-base write goes through this interface.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Protocol


class FileStore(Protocol):
    def read(self, path: str) -> str | None: ...
    def write(self, path: str, content: str, message: str) -> None: ...
    def append(self, path: str, content: str, message: str) -> None: ...
    def list(self, directory: str) -> list[str]: ...


class LocalFileStore:
    def __init__(self, root: str | Path):
        self.root = Path(root)

    def read(self, path: str) -> str | None:
        p = self.root / path
        return p.read_text() if p.exists() else None

    def write(self, path: str, content: str, message: str = "") -> None:
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)

    def append(self, path: str, content: str, message: str = "") -> None:
        self.write(path, (self.read(path) or "") + content, message)

    def list(self, directory: str) -> list[str]:
        d = self.root / directory
        return sorted(str(p.relative_to(self.root)) for p in d.iterdir()) if d.exists() else []


class S3FileStore:
    """The repo's files as the AWS Lambdas see them: objects under ``repo/`` in the private state
    bucket. No GitHub token is needed anywhere in AWS. A scheduled GitHub Actions job copies
    files between this prefix and the GitHub repo (see ``.github/workflows/sync.yml`` and
    ``sync_paths.py``), signing in to AWS with GitHub's OIDC identity, not a stored key.
    """

    def __init__(self, bucket: str | None = None, prefix: str = "repo/"):
        import boto3  # available in the Lambda runtime

        self.s3 = boto3.client("s3")
        self.bucket = bucket or os.environ["STATE_BUCKET"]
        self.prefix = prefix

    def read(self, path: str) -> str | None:
        try:
            obj = self.s3.get_object(Bucket=self.bucket, Key=self.prefix + path)
        except self.s3.exceptions.NoSuchKey:
            return None
        return obj["Body"].read().decode()

    def write(self, path: str, content: str, message: str = "") -> None:
        self.s3.put_object(Bucket=self.bucket, Key=self.prefix + path, Body=content.encode(),
                           ContentType="text/plain; charset=utf-8")

    def append(self, path: str, content: str, message: str = "") -> None:
        self.write(path, (self.read(path) or "") + content, message)

    def list(self, directory: str) -> list[str]:
        base = self.prefix + directory.rstrip("/") + "/"
        out: set[str] = set()
        for page in self.s3.get_paginator("list_objects_v2").paginate(Bucket=self.bucket, Prefix=base, Delimiter="/"):
            for o in page.get("Contents", []):
                out.add(o["Key"][len(self.prefix):])
            for cp in page.get("CommonPrefixes", []):
                out.add(cp["Prefix"][len(self.prefix):].rstrip("/"))
        return sorted(out)
