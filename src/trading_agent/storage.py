"""Where the knowledge base, bar data, journal and params live.

``FileStore`` hides whether we are writing to a local checkout of the repo (laptop, Duet
routine, tests) or straight to GitHub through its API (the AWS Lambdas, which have no
checkout). Every knowledge-base write goes through this interface.
"""

from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request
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


class GitHubFileStore:
    """Reads and commits files through the GitHub contents API.

    Needs a fine-grained personal access token limited to this one repository with
    "Contents: read and write". The token is read from the environment (set from AWS Secrets
    Manager), never from code or config.
    """

    API = "https://api.github.com"

    def __init__(self, repo: str, token: str | None = None, branch: str = "main"):
        self.repo = repo
        self.branch = branch
        self.token = token or os.environ["GITHUB_TOKEN"]

    def _req(self, method: str, url: str, body: dict | None = None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method=method, headers={
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "trading-agent",
        })
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read() or b"null")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            raise

    def _get(self, path: str):
        return self._req("GET", f"{self.API}/repos/{self.repo}/contents/{path}?ref={self.branch}")

    def read(self, path: str) -> str | None:
        meta = self._get(path)
        if not meta or isinstance(meta, list):
            return None
        return base64.b64decode(meta["content"]).decode()

    def write(self, path: str, content: str, message: str = "") -> None:
        meta = self._get(path)
        body = {"message": message or f"Update {path}", "branch": self.branch,
                "content": base64.b64encode(content.encode()).decode()}
        if meta and not isinstance(meta, list):
            body["sha"] = meta["sha"]
        self._req("PUT", f"{self.API}/repos/{self.repo}/contents/{path}", body)

    def append(self, path: str, content: str, message: str = "") -> None:
        self.write(path, (self.read(path) or "") + content, message)

    def list(self, directory: str) -> list[str]:
        meta = self._get(directory)
        return sorted(m["path"] for m in meta) if isinstance(meta, list) else []
