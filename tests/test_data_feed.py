import pytest
from trading_agent.live.broker import AlpacaPaperBroker


def _b(**kw):
    return AlpacaPaperBroker(key_id="k", secret="s", **kw)


def test_default_feed_is_sip(monkeypatch):
    monkeypatch.delenv("ALPACA_DATA_FEED", raising=False)
    assert _b().feed == "sip"


def test_env_selects_feed(monkeypatch):
    monkeypatch.setenv("ALPACA_DATA_FEED", "IEX")
    assert _b().feed == "iex"


def test_argument_wins_over_env(monkeypatch):
    monkeypatch.setenv("ALPACA_DATA_FEED", "iex")
    assert _b(data_feed="sip").feed == "sip"


def test_unknown_feed_refused(monkeypatch):
    monkeypatch.setenv("ALPACA_DATA_FEED", "otc")
    with pytest.raises(RuntimeError):
        _b()
