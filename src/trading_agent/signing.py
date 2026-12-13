"""Signed settings: the live runner only trades settings the deterministic validator (or Nil)
has signed.

Why: the nightly review agents can write files in the repo, including ``config/params.json``.
That must not be enough to change what trades. Every accepted change is signed with a secret
key that only the validator Lambda, the trading Lambda (to check) and Nil hold, never the
review agents. The signature is an HMAC-SHA256 of the canonical JSON of the settings, stored
in ``config/params.sig``.

When the runner starts a session it checks the signature. If it is missing or wrong, it
ignores the file, uses the last settings that did verify (kept in its private S3 state), or
the built-in defaults if there are none, and writes an alert in the journal.

The key comes from the SSM SecureString ``/trading-app/params-signing-key``, loaded into the
``PARAMS_SIGNING_KEY`` environment variable. It is never in the repo, code or logs.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os

from . import params as params_mod

SIG_PATH = "config/params.sig"
PARAMS_PATH = "config/params.json"
ENV_KEY = "PARAMS_SIGNING_KEY"
ALLOW_UNSIGNED_ENV = "TRADING_AGENT_ALLOW_UNSIGNED"  # tests and local backtests only


class SignatureError(Exception):
    pass


def _key(key: str | None) -> bytes:
    k = key if key is not None else os.environ.get(ENV_KEY, "")
    if len(k) < 16:
        raise SignatureError("no signing key available (needs at least 16 characters)")
    return k.encode()


def sign(params: dict, key: str | None = None) -> str:
    return hmac.new(_key(key), params_mod.canonical(params).encode(), hashlib.sha256).hexdigest()


def verify(params: dict, signature: str | None, key: str | None = None) -> bool:
    if not signature:
        return False
    try:
        expected = sign(params, key)
    except SignatureError:
        return False
    return hmac.compare_digest(expected, signature.strip())


def sig_document(params: dict, who: str, key: str | None = None) -> str:
    return json.dumps({"version": params.get("version"), "signed_by": who,
                       "hmac_sha256": sign(params, key)}, indent=1) + "\n"


def write_signed(files, params: dict, who: str, message: str, key: str | None = None) -> None:
    """Validate, then write params and their signature (signature last, so a half-finished write
    leaves an unsigned file the runner ignores)."""
    params_mod.validate(params)
    doc = sig_document(params, who, key)
    files.write(PARAMS_PATH, params_mod.dumps(params), message)
    files.write(SIG_PATH, doc, f"Sign settings v{params.get('version')} ({who})")


def read_verified(files, key: str | None = None) -> tuple[dict | None, str]:
    """Return (params, note). params is None when the file is missing, invalid or unsigned."""
    text = files.read(PARAMS_PATH)
    if not text:
        return None, "no settings file"
    try:
        params = params_mod.merged(json.loads(text))
    except (ValueError, KeyError) as e:
        return None, f"settings file invalid: {e}"
    raw = json.loads(text)
    if os.environ.get(ALLOW_UNSIGNED_ENV) == "1":
        return params, "unsigned settings allowed (test mode)"
    sig_text = files.read(SIG_PATH)
    try:
        sig = json.loads(sig_text)["hmac_sha256"] if sig_text else None
    except (ValueError, KeyError, TypeError):
        sig = None
    if not verify(raw, sig, key):
        return None, "settings signature missing or wrong"
    return params, f"settings v{params.get('version')} signature verified"
