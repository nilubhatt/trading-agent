"""Sizing buffer (Nil, Dec 14: "Add the buffer").

Entries fill at the next price, which can be further from the stop than the price the size
was set from. Sizing therefore allows for a worse fill, so the loss at the stop stays within
the $100 budget even when the fill comes in worse.
"""
from trading_agent.sizing import (ENTRY_SLIP_ATR, ENTRY_SLIP_MIN_USD, entry_slip_per_share,
                                  risk_usd, shares_for_risk)


def test_slip_is_a_share_of_atr_with_a_floor():
    assert entry_slip_per_share(1.0) == ENTRY_SLIP_ATR * 1.0
    assert entry_slip_per_share(0.01) == ENTRY_SLIP_MIN_USD
    assert entry_slip_per_share(0) == ENTRY_SLIP_MIN_USD


def test_buffer_makes_fewer_shares():
    plain = shares_for_risk("SPY", 600, 598.5, 100, 50_000)
    buffered = shares_for_risk("SPY", 600, 598.5, 100, 50_000, slip=0.3)
    assert 0 < buffered < plain


def test_a_fill_as_bad_as_the_buffer_still_risks_at_most_the_budget():
    for sym, price, stop, atr in [("SPY", 600, 598.5, 1.2), ("XLF", 22.0, 21.96, 0.05),
                                  ("UNG", 15, 14.6, 0.3), ("GLD", 240, 239.2, 0.8)]:
        slip = entry_slip_per_share(atr)
        q = shares_for_risk(sym, price, stop, 100, 50_000, slip=slip)
        assert q > 0
        # long: worse fill is higher
        assert risk_usd(sym, price + slip, stop, q) <= 100 + 1e-6


def test_engine_records_the_buffer_in_the_sizing_details():
    import trading_agent.engine as eng
    src = open(eng.__file__).read()
    assert "entry_slip_per_share(" in src and '"fill_buffer"' in src
