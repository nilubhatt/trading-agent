"""AWS Lambda entry points (see infra/template.yaml).

Which secrets each function gets is decided by its IAM role in the template, not here:

* Tick / EndOfDay (trading):  Alpaca paper keys + settings-signing key (to check signatures)
* Review (API version only):  Claude API key. No Alpaca keys, no signing key.
* Validate:                   settings-signing key (to sign accepted changes). No Alpaca keys,
                              no Claude key: it runs no AI.
* TradingView webhook:        the webhook passphrase only. It queues alerts; it cannot trade.

Secrets are SSM Parameter Store SecureStrings, read once at cold start into the process
environment. They are never logged or written anywhere. Files the system reads and writes live
under ``repo/`` in the private S3 bucket (``S3FileStore``); no GitHub token is used in AWS.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone

_loaded = False

# environment variable that holds the SSM parameter name -> environment variable to fill
PARAMS = {
    "ALPACA_KEY_ID_PARAM": "ALPACA_KEY_ID",
    "ALPACA_SECRET_KEY_PARAM": "ALPACA_SECRET_KEY",
    "ANTHROPIC_KEY_PARAM": "ANTHROPIC_API_KEY",
    "SIGNING_KEY_PARAM": "PARAMS_SIGNING_KEY",
    "TV_WEBHOOK_SECRET_PARAM": "TV_WEBHOOK_SECRET",
    "EIA_KEY_PARAM": "EIA_API_KEY",
}


def _load_secrets() -> None:
    global _loaded
    if _loaded:
        return
    import boto3

    ssm = boto3.client("ssm")
    for name_var, env_name in PARAMS.items():
        param = os.environ.get(name_var)
        if not param or os.environ.get(env_name):
            continue
        try:
            value = ssm.get_parameter(Name=param, WithDecryption=True)["Parameter"]["Value"]
        except ssm.exceptions.ParameterNotFound:
            continue
        os.environ[env_name] = value.strip()
    _loaded = True


def _files():
    from .storage import S3FileStore

    return S3FileStore()


def _today(event) -> str:
    from .clock import session_day

    return (event or {}).get("day") or session_day(datetime.now(timezone.utc))


def tick_handler(event, context):
    _load_secrets()
    from .live.broker import AlpacaPaperBroker
    from .live.runner import tick
    from .live.state import S3StateStore

    return tick(AlpacaPaperBroker(), S3StateStore(), _files())


def premarket_handler(event, context):
    """04:00, 08:00 and 09:15 ET on weekdays: write the morning market bias. Never trades."""
    _load_secrets()
    from . import premarket
    from .live.broker import AlpacaPaperBroker

    broker = AlpacaPaperBroker()
    now = datetime.now(timezone.utc)
    day = (event or {}).get("day")
    if not day:
        clk = broker.clock()
        from .clock import ET
        day = now.astimezone(ET).date().isoformat()
        if not clk.is_open and clk.next_open.astimezone(ET).date().isoformat() != day:
            return {"skipped": f"no session on {day}"}
    b = premarket.run(broker, _files(), day, now, eia_key=os.environ.get("EIA_API_KEY"))
    return {"day": day, "groups": {g: i["direction"] for g, i in b["groups"].items()}, "missing": b["missing"]}


def end_of_day_handler(event, context):
    _load_secrets()
    from .live.broker import AlpacaPaperBroker
    from .live.runner import end_of_day
    from .live.state import S3StateStore

    return end_of_day(AlpacaPaperBroker(), S3StateStore(), _files())


def review_handler(event, context):
    """API version only: run the three review agents. They write files; they change nothing live."""
    _load_secrets()
    from .review.orchestrator import run_agents
    from .review.reviewers.api import ClaudeApiAgents

    files, day = _files(), _today(event)
    if files.read(f"review/inbox/{day}/packet.md") is None:
        return {"status": "no packet for today (market closed or end of day did not run)", "day": day}
    if files.read(f"review/inbox/{day}/critiques.json") is not None:
        return {"status": "agents already ran", "day": day}
    run_agents(files, day, ClaudeApiAgents())
    return {"status": "agents finished; the validator runs when the critic's file lands", "day": day}


def validate_handler(event, context):
    """Deterministic validator, then the daily report. Triggered when the critic's file lands in
    S3 (either version), with a scheduled fallback in the evening. Runs once per day."""
    _load_secrets()
    from .report import daily
    from .review.validator import validate_day

    files = _files()
    day = _today(event)
    for rec in (event or {}).get("Records", []):  # S3 trigger: .../review/inbox/<day>/critiques.json
        key = rec.get("s3", {}).get("object", {}).get("key", "")
        parts = key.split("/")
        if len(parts) >= 4 and parts[-1] == "critiques.json":
            day = parts[-2]
    if files.read(f"data/trades/{day}.json") is None:
        return {"status": "no trading day recorded", "day": day}
    if files.read(f"review/outcomes/{day}.json") is not None and not (event or {}).get("force"):
        return {"status": "already validated", "day": day}
    outcome = validate_day(files, day)
    rep = daily.build(files, day)
    daily.save(files, day, rep)
    if os.environ.get("REVIEW_MODE") == "api" and os.environ.get("REPORT_TO"):
        daily.send_ses(rep)
    return json.loads(json.dumps({"day": day, "status": outcome.get("status")}, default=str))


def history_handler(event, context):
    """Nightly, never trades: load Alpaca history since 2016 into S3 (resumable), then replay the
    whole account over it, check invariants and replays, and write the past-data test results."""
    _load_secrets()
    from . import history_run
    from .live.broker import AlpacaPaperBroker

    budget = max(60.0, context.get_remaining_time_in_millis() / 1000 - 60) if context else 780.0
    return json.loads(json.dumps(history_run.run(_files(), AlpacaPaperBroker(), budget_s=budget), default=str))


def tradingview_webhook_handler(event, context):
    """Public HTTPS endpoint (Lambda function URL) for TradingView alerts. Checks the sender's
    address and the passphrase, records the request and queues valid alerts. The minute runner
    trades them through the engine and the risk gate; this function has no broker keys."""
    _load_secrets()
    from .tradingview import TRADINGVIEW_IPS, handle_request

    ips = os.environ.get("TV_ALLOWED_IPS", "tradingview").strip()
    allowed = TRADINGVIEW_IPS if ips == "tradingview" else None if ips == "any" else tuple(
        x.strip() for x in ips.split(",") if x.strip())
    return handle_request(event or {}, _files(), os.environ.get("TV_WEBHOOK_SECRET"), allowed)
