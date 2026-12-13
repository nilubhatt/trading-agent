# tradingview: trades from Nil's TradingView alerts

- **Source:** alerts Nil sets up in TradingView, sent to the webhook (docs/SETUP.md).
- **Entry:** whatever the alert says (buy, sell, exit) on one of our ETFs, within a minute of the
  alert, if it is still under 3 minutes old.
- **Initial stop:** the alert's `stop`, or `stop_atr_mult` ATRs from the price (default 1.5).
- **Size and exits:** the engine's, as for every strategy: the ETF's risk budget, breakeven, the
  trailing stop, flat by the close. The alert's quantity is ignored.
- **Turned on:** only by Nil (`sign-params --enable`). The nightly review cannot turn it on,
  because the validator cannot backtest alerts it has never seen. It may tune `stop_atr_mult`.
- **Review:** judge it on live results only, per group, against the same ETF's buy-and-hold.
  Note which alert setups (the `note` field) work and which don't.
