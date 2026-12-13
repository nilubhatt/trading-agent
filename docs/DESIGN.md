# Design

## Shared engine
`Engine` is used by both the backtester (`SimBroker`) and the live runner
(`AlpacaPaperBroker`). It takes bars and returns actions (enter, move stop, exit); the broker
fills them and calls back. So a backtest and a live day run the same decisions.

## Bars and timing
Strategies see 5-minute bars, built from 1-minute bars. Live, a Lambda runs every minute from
09:00 to 15:59 ET, warms the ATR on pre-session data, feeds each completed 5-minute bar, and
pickles the engine to S3 between ticks.

## Fills (backtest)
Signal on a bar's close, filled at the next bar's open plus half the spread. Stops are checked
against each bar's range before the strategy sees it; a gap through a stop fills at the open,
plus stop slippage. Sells pay SEC and FINRA TAF fees. These are deliberately pessimistic.

## Orders (live)
Entry is a market order with an attached broker-side stop (OTO), so the position is protected
even if AWS stops. Moving the stop is a PATCH; exits cancel the stop and close the position.

## Sizing and stops
`qty = risk_per_trade / (stop distance + round-trip cost per share)`, capped by
`max_notional_per_trade`. Exits cap the risk and let winners run, with no profit target: at
+`breakeven_trigger_usd` the stop moves to breakeven plus costs and a buffer, from
+`trail_start_usd` it trails by `trail_method` (default: below the last few bars' swing low), and
past +`giveback_from_usd` it keeps at least `1 - max_giveback_pct` of the best profit. A strategy
can end a trade early with `setup_valid()`. Full detail: `knowledge-base/trade-management/exits.md`.

## Guardrails
`RiskGuard` checks before every entry that worst-case loss of open trades plus the new one can't
breach the 1% daily limit, flattens and stops for the day when it is breached, and halts
everything at a 10% drawdown from the equity high until a person runs `reset-halt`.

## Parameters
`config/params.json` holds the version, global risk settings and each strategy's settings. Every
tunable setting has a range in a `ParamSpec`. `params.with_change` refuses anything outside the
range or the allowed list. On AWS the file is read and written through the GitHub contents API
with a token limited to this repository.

## Review
`review/loop.py` builds the packet, gets one proposal from the reviewer (channel or API), runs
`experiment.py` on the last 40 trading days, and accepts only a change that wins on both halves
with no worse drawdown, with at least 20 baseline trades over 4 days. The API reviewer uses
`claude-opus-5-5` with structured output and the server-side model fallback, and treats a refusal
as "no change".
