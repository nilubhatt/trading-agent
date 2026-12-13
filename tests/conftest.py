import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest


@pytest.fixture(autouse=True)
def _test_signing_key(monkeypatch):
    # A throwaway key so tests can sign and verify settings. The real key lives only in AWS SSM.
    monkeypatch.setenv("PARAMS_SIGNING_KEY", "test-only-signing-key-0123456789")
    monkeypatch.delenv("TRADING_AGENT_ALLOW_UNSIGNED", raising=False)
