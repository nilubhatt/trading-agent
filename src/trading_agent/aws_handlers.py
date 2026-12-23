"""AWS Lambda entry points (see infra/template.yaml).

Which secrets each function gets is decided by its IAM role in the template, not here:

* Tick / EndOfDay (trading):  Alpaca paper keys + settings-signing key (to check signatures)
* Review (API version only):  Claude API key. No Alpaca keys, no signing key.
* Validate:                   settings-signing key (to sign accepted changes). No Alpaca keys,
                              no Claude key: it runs no AI.
* TradingView webhook:        the webhook passphrase only. It queues alerts; it cannot trade.
* Trading desk (web app):     Alpaca paper keys for READ calls only (a read-only wrapper hides the
                              trading calls), the desk's Google client id and allowed accounts. No
                              signing key, no Claude key. It records desk orders; the Tick runner
                              carries them out through the risk gate.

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
    "QUIVER_KEY_PARAM": "QUIVER_API_KEY",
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
    from .live.runner import desk_tick, tick
    from .live.state import S3StateStore

    if (event or {}).get("source") == "desk":  # the trading desk asks for a quick look at its orders
        try:
            sent = datetime.fromisoformat(str(event.get("sent")))
        except ValueError:
            sent = None
        if sent is None or (datetime.now(timezone.utc) - sent).total_seconds() > 90:
            return {"skipped": "old or unmarked desk nudge"}  # a nudge held back while a tick ran
        return desk_tick(AlpacaPaperBroker(), S3StateStore(), _files())
    return tick(AlpacaPaperBroker(), S3StateStore(), _files())


_desk = None
_desk_config: dict = {"at": 0.0, "value": ("", set())}


def _desk_settings() -> tuple[str, set]:
    """The desk's Google client id and allowed accounts, re-read from SSM every minute so Nil can add
    or change them without a redeploy."""
    import time

    if time.monotonic() - _desk_config["at"] < 60:
        return _desk_config["value"]
    import boto3

    from .desk.auth import parse_allowed

    ssm = boto3.client("ssm")

    def get(var):
        name = os.environ.get(var)
        if not name:
            return ""
        try:
            return ssm.get_parameter(Name=name, WithDecryption=True)["Parameter"]["Value"].strip()
        except ssm.exceptions.ParameterNotFound:
            return ""

    value = (get("DESK_CLIENT_ID_PARAM"), parse_allowed(get("DESK_ALLOWED_PARAM")))
    _desk_config.update(at=time.monotonic(), value=value)
    return value


def desk_handler(event, context):
    """The trading desk web app (Function URL): pages, sign-in and the desk API."""
    global _desk
    if _desk is None:
        _load_secrets()
        from .desk import api, auth
        from .live.broker import AlpacaPaperBroker

        _desk = api.Desk(files=_files(), runner=api.S3Runner(), broker=api.ReadOnlyBroker(AlpacaPaperBroker()),
                         sessions=auth.Sessions(api.S3Bytes()), keys=auth.GoogleKeys(), config=_desk_settings,
                         nudge=api.lambda_nudge(os.environ.get("TICK_FUNCTION")),
                         user=os.environ.get("DESK_USER_NAME", "nil"))
    return _desk.handle(event or {})


def premarket_handler(event, context):
    """04:00, 08:00 and 09:15 ET on weekdays: write the morning market bias, and place the overnight hold's sale at
    the opening auction (a sale of shares already held; it never buys)."""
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
    try:  # the overnight hold's sale at the opening auction (only funds bought on an earlier day)
        from .live import overnight
        overnight.place_open_sales(broker, _files(), day)
    except Exception:  # noqa: BLE001  the first minutes of the session sell them instead
        pass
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
        send_report(files, day, rep)
    return json.loads(json.dumps({"day": day, "status": outcome.get("status")}, default=str))


def send_report(files, day: str, rep: dict, sender=None) -> dict:
    """Email the evening report and record what happened in reports/<day>.email.json (synced to
    the repo), so a report that never arrives shows why instead of failing silently (Dec 14)."""
    from datetime import datetime, timezone
    from .report import daily
    rec = {"day": day, "at": datetime.now(timezone.utc).isoformat(), "subject": rep.get("subject")}
    try:
        resp = (sender or daily.send_ses)(rep)
        rec["sent"] = True
        if isinstance(resp, dict) and resp.get("MessageId"):
            rec["message_id"] = resp["MessageId"]
    except Exception as e:  # noqa: BLE001  the report is saved either way
        rec["sent"] = False
        rec["error"] = f"{type(e).__name__}: {str(e)[:300]}"
    files.write(f"reports/{day}.email.json", json.dumps(rec, indent=1), f"Report email {day}")
    return rec


def history_handler(event, context):
    """Nightly, never trades: load Alpaca history since 2016 into S3 (resumable), then replay the
    whole account over it, check invariants and replays, and write the past-data test results."""
    _load_secrets()
    from . import history_run
    from .live.broker import AlpacaPaperBroker

    budget = max(60.0, context.get_remaining_time_in_millis() / 1000 - 60) if context else 780.0
    return json.loads(json.dumps(history_run.run(_files(), AlpacaPaperBroker(), budget_s=budget), default=str))


def knowledge_handler(event, context):
    """Knowledge SMEs (never trades): the analyst catalogs new or changed knowledge-base sources,
    then the senior trading expert re-ranks what to test. Writes only knowledge-base/sme/."""
    _load_secrets()
    from .knowledge import sme
    from .review.reviewers.api import ClaudeApiAgents

    analyst, senior = ClaudeApiAgents(effort="medium"), ClaudeApiAgents(effort="high")

    def call(role, prompt, schema):
        return (senior if role == "kb_senior" else analyst)(role, prompt, schema)

    budget = max(60.0, context.get_remaining_time_in_millis() / 1000 - 300) if context else 600.0
    return json.loads(json.dumps(sme.run(_files(), call, budget_s=budget), default=str))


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
