"""Sign-in for the trading desk: Google account, then a desk session.

1. The page shows Google's "Sign in with Google" button (Google Identity Services). Google hands the
   page an ID token: a JSON Web Token signed by Google that names the account.
2. ``verify_google_token`` checks it here with the standard library only: RS256 signature against
   Google's published keys, issuer, audience (our OAuth client id), expiry, and a verified email that
   is on the allow-list (SSM, set by Nil; never in code or the repo).
3. ``Sessions`` then issues a random desk session token. Only its SHA-256 is stored (in the private
   state bucket, ``state/desk/sessions/``), so a leaked bucket listing cannot sign anyone in. Every API
   call carries the token in the Authorization header (not a cookie, so other sites cannot ride on it).
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time
import urllib.request
from dataclasses import dataclass

GOOGLE_CERTS = "https://www.googleapis.com/oauth2/v3/certs"
GOOGLE_ISSUERS = ("accounts.google.com", "https://accounts.google.com")
SESSION_HOURS = 12
CLOCK_SKEW_S = 120
# DER prefix of DigestInfo for SHA-256 (RFC 8017, section 9.2, note 1)
_SHA256_PREFIX = bytes.fromhex("3031300d060960864801650304020105000420")


class AuthError(Exception):
    pass


def _b64url(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _int(s: str) -> int:
    return int.from_bytes(_b64url(s), "big")


def rsa_sha256_verify(n: int, e: int, message: bytes, signature: bytes) -> bool:
    """RSASSA-PKCS1-v1_5 with SHA-256 (what RS256 means), verified with plain integers."""
    k = (n.bit_length() + 7) // 8
    if len(signature) != k or k < len(_SHA256_PREFIX) + 32 + 11:
        return False
    s = int.from_bytes(signature, "big")
    if s >= n:
        return False
    em = pow(s, e, n).to_bytes(k, "big")
    t = _SHA256_PREFIX + hashlib.sha256(message).digest()
    expected = b"\x00\x01" + b"\xff" * (k - len(t) - 3) + b"\x00" + t
    return hmac.compare_digest(em, expected)


class GoogleKeys:
    """Google's current signing keys, cached for as long as Google says (at least 5 minutes)."""

    def __init__(self, fetch=None):
        self._fetch = fetch or self._http
        self._keys: dict[str, tuple[int, int]] = {}
        self._until = 0.0

    @staticmethod
    def _http() -> tuple[dict, int]:
        with urllib.request.urlopen(GOOGLE_CERTS, timeout=5) as r:
            cc = r.headers.get("Cache-Control", "")
            age = 3600
            for part in cc.split(","):
                part = part.strip()
                if part.startswith("max-age="):
                    try:
                        age = int(part[8:])
                    except ValueError:
                        pass
            return json.loads(r.read()), age

    def get(self, kid: str) -> tuple[int, int] | None:
        if kid not in self._keys or time.time() > self._until:
            data, age = self._fetch()
            self._keys = {k["kid"]: (_int(k["n"]), _int(k["e"])) for k in data.get("keys", [])
                          if k.get("kty") == "RSA" and k.get("kid")}
            self._until = time.time() + max(300, min(age, 86400))
        return self._keys.get(kid)


def verify_google_token(token: str, client_id: str, allowed: set[str], keys: GoogleKeys,
                        now: float | None = None) -> str:
    """Return the signed-in email, lower case, or raise AuthError with a plain reason."""
    if not client_id:
        raise AuthError("Google sign-in is not set up yet")
    if not allowed:
        raise AuthError("no account is allowed yet")
    try:
        h64, p64, s64 = token.split(".")
        header, claims, sig = json.loads(_b64url(h64)), json.loads(_b64url(p64)), _b64url(s64)
    except Exception:
        raise AuthError("not a Google sign-in token")
    if header.get("alg") != "RS256":
        raise AuthError("unexpected token type")
    key = keys.get(str(header.get("kid", "")))
    if key is None:
        raise AuthError("token signed with an unknown key")
    if not rsa_sha256_verify(key[0], key[1], f"{h64}.{p64}".encode(), sig):
        raise AuthError("token signature does not check out")
    now = time.time() if now is None else now
    if claims.get("iss") not in GOOGLE_ISSUERS:
        raise AuthError("token not issued by Google")
    aud = claims.get("aud")
    if aud != client_id and not (isinstance(aud, list) and client_id in aud):
        raise AuthError("token is for another app")
    if float(claims.get("exp", 0)) < now - CLOCK_SKEW_S:
        raise AuthError("sign-in expired, try again")
    if float(claims.get("iat", now)) > now + CLOCK_SKEW_S:
        raise AuthError("token from the future")
    email = str(claims.get("email", "")).strip().lower()
    if not email or claims.get("email_verified") not in (True, "true"):
        raise AuthError("Google account has no verified email")
    if email not in allowed:
        raise AuthError("this Google account is not allowed on the desk")
    return email


def parse_allowed(raw: str | None) -> set[str]:
    return {x.strip().lower() for x in (raw or "").replace(";", ",").replace("\n", ",").split(",") if "@" in x}


@dataclass
class Session:
    who: str
    expires: float


class Sessions:
    """Desk sessions. ``store`` has get(key) -> bytes|None, put(key, bytes), delete(key)."""

    def __init__(self, store, ttl_hours: float = SESSION_HOURS):
        self.store = store
        self.ttl = ttl_hours * 3600
        self._cache: dict[str, tuple[float, Session | None]] = {}

    @staticmethod
    def _key(token: str) -> str:
        return "state/desk/sessions/" + hashlib.sha256(token.encode()).hexdigest() + ".json"

    def create(self, who: str, now: float | None = None) -> tuple[str, Session]:
        now = time.time() if now is None else now
        token = secrets.token_urlsafe(32)
        s = Session(who, now + self.ttl)
        self.store.put(self._key(token), json.dumps({"who": who, "expires": s.expires}).encode())
        return token, s

    def check(self, token: str | None, now: float | None = None) -> Session | None:
        now = time.time() if now is None else now
        if not token or len(token) < 20 or len(token) > 200:
            return None
        hit = self._cache.get(token)
        if hit and hit[0] > now:
            s = hit[1]
        else:
            raw = self.store.get(self._key(token))
            s = None
            if raw:
                try:
                    d = json.loads(raw)
                    s = Session(str(d["who"]), float(d["expires"]))
                except (ValueError, KeyError, TypeError):
                    s = None
            self._cache[token] = (now + 30, s)
        if s is None or s.expires < now:
            return None
        return s

    def end(self, token: str) -> None:
        self._cache.pop(token, None)
        self.store.delete(self._key(token))
