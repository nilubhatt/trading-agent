"""Trading desk sign-in: Google ID token checks and desk sessions."""

import base64
import json

import pytest

from trading_agent.desk import auth

crypto = pytest.importorskip("cryptography")
from cryptography.hazmat.primitives import hashes  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import padding, rsa  # noqa: E402

NOW = 1_800_000_000
CLIENT = "123-abc.apps.googleusercontent.com"
ALLOWED = {"nil@example.com"}


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def _int64(i: int) -> str:
    return _b64(i.to_bytes((i.bit_length() + 7) // 8, "big"))


@pytest.fixture(scope="module")
def key():
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


def _keys(key, kid="k1"):
    pub = key.public_key().public_numbers()
    calls = []

    def fetch():
        calls.append(1)
        return {"keys": [{"kty": "RSA", "kid": kid, "n": _int64(pub.n), "e": _int64(pub.e)}]}, 3600
    k = auth.GoogleKeys(fetch)
    k.calls = calls
    return k


def _token(key, kid="k1", alg="RS256", **over):
    claims = {"iss": "https://accounts.google.com", "aud": CLIENT, "exp": NOW + 600, "iat": NOW - 10,
              "email": "Nil@Example.com", "email_verified": True, "sub": "1"}
    claims.update(over)
    claims = {k: v for k, v in claims.items() if v is not None}
    h = _b64(json.dumps({"alg": alg, "kid": kid, "typ": "JWT"}).encode())
    p = _b64(json.dumps(claims).encode())
    sig = key.sign(f"{h}.{p}".encode(), padding.PKCS1v15(), hashes.SHA256())
    return f"{h}.{p}.{_b64(sig)}"


def test_good_token_gives_lower_case_email(key):
    keys = _keys(key)
    assert auth.verify_google_token(_token(key), CLIENT, ALLOWED, keys, now=NOW) == "nil@example.com"
    auth.verify_google_token(_token(key), CLIENT, ALLOWED, keys, now=NOW)
    assert len(keys.calls) == 1  # keys cached


@pytest.mark.parametrize("over,why", [
    ({"aud": "other.apps.googleusercontent.com"}, "another app"),
    ({"iss": "https://evil.example"}, "not issued by Google"),
    ({"exp": NOW - 1000}, "expired"),
    ({"iat": NOW + 1000}, "future"),
    ({"email_verified": False}, "no verified email"),
    ({"email": None}, "no verified email"),
    ({"email": "someone@example.com"}, "not allowed"),
])
def test_bad_claims_are_refused(key, over, why):
    with pytest.raises(auth.AuthError, match=why):
        auth.verify_google_token(_token(key, **over), CLIENT, ALLOWED, _keys(key), now=NOW)


def test_bad_signature_unknown_key_and_wrong_alg(key):
    other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    with pytest.raises(auth.AuthError, match="signature"):
        auth.verify_google_token(_token(other), CLIENT, ALLOWED, _keys(key), now=NOW)
    with pytest.raises(auth.AuthError, match="unknown key"):
        auth.verify_google_token(_token(key, kid="nope"), CLIENT, ALLOWED, _keys(key), now=NOW)
    with pytest.raises(auth.AuthError, match="unexpected"):
        auth.verify_google_token(_token(key, alg="none"), CLIENT, ALLOWED, _keys(key), now=NOW)
    h, p, s = _token(key).split(".")
    forged = _b64(json.dumps({**json.loads(auth._b64url(p)), "email": "x@example.com"}).encode())
    with pytest.raises(auth.AuthError, match="signature"):
        auth.verify_google_token(f"{h}.{forged}.{s}", CLIENT, ALLOWED | {"x@example.com"}, _keys(key), now=NOW)
    with pytest.raises(auth.AuthError):
        auth.verify_google_token("garbage", CLIENT, ALLOWED, _keys(key), now=NOW)


def test_not_set_up():
    with pytest.raises(auth.AuthError, match="not set up"):
        auth.verify_google_token("a.b.c", "", ALLOWED, auth.GoogleKeys(lambda: ({}, 1)))
    with pytest.raises(auth.AuthError, match="no account"):
        auth.verify_google_token("a.b.c", CLIENT, set(), auth.GoogleKeys(lambda: ({}, 1)))


def test_parse_allowed():
    assert auth.parse_allowed(" A@x.com, b@y.com;\nnot-an-email ") == {"a@x.com", "b@y.com"}
    assert auth.parse_allowed(None) == set()


class DictStore:
    def __init__(self):
        self.d = {}

    def get(self, k):
        return self.d.get(k)

    def put(self, k, b):
        self.d[k] = b

    def delete(self, k):
        self.d.pop(k, None)


def test_sessions_store_only_a_hash_and_expire():
    store = DictStore()
    s = auth.Sessions(store, ttl_hours=1)
    token, sess = s.create("nil", now=NOW)
    assert sess.who == "nil"
    assert all(token not in k and token.encode() not in v for k, v in store.d.items())
    assert s.check(token, now=NOW + 60).who == "nil"
    assert s.check(token, now=NOW + 3601) is None
    assert s.check("x" * 40, now=NOW) is None and s.check(None) is None and s.check("short") is None
    fresh = auth.Sessions(store)
    assert fresh.check(token, now=NOW + 10).who == "nil"
    fresh.end(token)
    assert auth.Sessions(store).check(token, now=NOW + 10) is None
