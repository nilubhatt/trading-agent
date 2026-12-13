"""AWS Lambda entry points (AWS always-on version). See infra/template.yaml.

Secrets are read from AWS Secrets Manager at cold start and placed in the process
environment; they are never logged or written anywhere.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone

_loaded = False


def _load_secrets() -> None:
    global _loaded
    if _loaded:
        return
    import boto3

    sm = boto3.client("secretsmanager")
    for env_name, secret_id in (
        ("ALPACA", os.environ.get("ALPACA_SECRET_ID")),
        ("GITHUB", os.environ.get("GITHUB_SECRET_ID")),
        ("ANTHROPIC", os.environ.get("ANTHROPIC_SECRET_ID")),
    ):
        if not secret_id:
            continue
        try:
            value = json.loads(sm.get_secret_value(SecretId=secret_id)["SecretString"])
        except sm.exceptions.ResourceNotFoundException:
            continue
        for k, v in value.items():  # e.g. {"ALPACA_KEY_ID": "...", "ALPACA_SECRET_KEY": "..."}
            os.environ.setdefault(k, v)
    _loaded = True


def _deps():
    _load_secrets()
    from .live.broker import AlpacaPaperBroker
    from .live.state import S3StateStore
    from .storage import GitHubFileStore

    return AlpacaPaperBroker(), S3StateStore(), GitHubFileStore(os.environ["GITHUB_REPO"])


def tick_handler(event, context):
    from .live.runner import tick

    broker, store, files = _deps()
    return tick(broker, store, files)


def end_of_day_handler(event, context):
    from .live.runner import end_of_day

    broker, store, files = _deps()
    return end_of_day(broker, store, files)


def review_handler(event, context):
    """Runs only when the stack's ReviewMode is 'api'. Also sends the daily report."""
    _load_secrets()
    from .report import daily
    from .review import loop
    from .review.reviewers.api import ClaudeApiReviewer
    from .storage import GitHubFileStore

    files = GitHubFileStore(os.environ["GITHUB_REPO"])
    from .clock import session_day

    day = event.get("day") or session_day(datetime.now(timezone.utc))
    outcome = {"status": "skipped"}
    if files.read(f"data/trades/{day}.json") is not None:
        loop.prepare(files, day)
        outcome = loop.run_review(files, day, ClaudeApiReviewer())
        rep = daily.build(files, day)
        daily.save(files, day, rep)
        if os.environ.get("REPORT_TO"):
            daily.send_ses(rep)
    return json.loads(json.dumps(outcome, default=str))
