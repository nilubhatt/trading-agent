"""Self-improving intraday ETF paper-trading agent.

Package layout
--------------
models          Plain data types shared by every component (bars, orders, trades).
guardrails      Hard-coded risk limits. Never changed by the AI review.
universe        The ETF list and per-symbol trading costs (spread, fees).
params          Tunable parameters, their allowed ranges, and validation.
sizing          Turns a stop distance into a share quantity worth ~$100 of risk.
trade_manager   Per-trade stop logic: initial stop, lock-in, trailing.
engine          The decision core. Same code for backtest and live.
strategies      Pluggable signal generators (the placeholder ORB lives here).
backtest        Simulated broker, historical replay, metrics.
live            Alpaca *paper* broker adapter and the per-minute runner.
review          The nightly self-improvement loop (pluggable reviewer).
knowledge       Writes the knowledge base: journal, change log, results.
report          The daily email report.
"""

__version__ = "0.1.0"
