# trading-agent

A self-improving intraday ETF trading agent for an **Alpaca paper account** ($100k).
Private repo. Paper trading only: the code refuses any Alpaca address except the paper one.

## Status (December 2026)

- **Built:** engine, guardrails, risk sizing, stop management, backtester with spread and
  fees, Alpaca paper broker, minute-by-minute live runner, nightly self-review loop (both
  versions), daily report, knowledge base, AWS template, 18 passing tests.
- **Strategy:** only a **placeholder** (`orb_placeholder`, an opening-range breakout) that
  exists to prove the pipeline end to end. The real strategies will come from the ArcisFX
  Swing Trading Blueprint course, the Brooks Trading Course and the books, once they are read
  and written up in `knowledge-base/`. See [docs/ADDING_A_STRATEGY.md](docs/ADDING_A_STRATEGY.md).
- **Not yet run on real market data.** The AWS end-of-day job saves Alpaca minute bars to
  `data/bars/1min/` every day, and the backtester and review use them from then on.
- **Not deployed yet.** See [docs/SETUP.md](docs/SETUP.md).

## The rules it trades by

| Rule | Value | Who can change it |
|---|---|---|
| Universe | SPY, QQQ, IWM, XLK, XLF, XLE, UNG, GLD | Nil |
| Style | Intraday, long or short, flat by 15:55 ET | Nil |
| Risk per trade | ~$100 (size = risk / (stop distance + costs)), so UNG gets fewer dollars | review, within $50–150 |
| Winners | no profit cap: once up $100 the stop moves to breakeven plus $10, then trails below recent swing lows so a trade stays in while the move holds; big winners keep at least half their best profit ([details](knowledge-base/trade-management/exits.md)) | review, within ranges |
| Daily loss stop | stop trading for the day after −1% of the account | **nobody (hard-coded)** |
| Drawdown stop | stop entirely after −10% from the high; only a person can restart | **nobody (hard-coded)** |
| Benchmark | beat SPY buy-and-hold; stretch goal $10–15k a month | Nil |

Every result counts the bid-ask spread, stop slippage and SEC/FINRA sell fees.

## Two versions, one codebase

| | Trading | Nightly review | Report |
|---|---|---|---|
| **Channel version** | AWS, every minute | Claude in the Duet channel, as a routine (subscription) | emailed from the channel |
| **AWS version** | AWS, every minute | AWS Lambda calling the Claude API (Claude API key) | emailed with Amazon SES |

Switch by redeploying with `ReviewMode=channel` or `ReviewMode=api`. The review step is a
plug-in (`src/trading_agent/review/reviewers/`).

## How the self-improvement loop works

1. After the close, the day's trades go to `data/trades/` and a journal entry to
   `knowledge-base/journal/`.
2. The reviewer reads a packet: the day, recent results, the parameters it may change and
   their ranges, the knowledge base (strategies, lessons, courses, research).
3. It proposes **one** change (or none) with a hypothesis.
4. The code backtests baseline against candidate on the recent window. The change is kept
   only if it makes more net money on **both** halves of the window without a worse drawdown.
5. Accepted changes go live the next morning. Everything is written to
   `knowledge-base/changelog.md`, `knowledge-base/experiments/` and `lessons.md`.

The reviewer can only touch the parameters listed by `trading-agent params paths`. It
cannot edit code or the guardrails.

## Quick start (local)

```
python3 -m venv .venv && . .venv/bin/activate
pip install -e '.[dev]'
pytest -q
trading-agent backtest --synthetic --days 60     # pipeline check on fake data
trading-agent params paths                       # what the review may change
```

## Layout

```
src/trading_agent/   engine, guardrails, strategies, backtest, live, review, report
config/params.json   the live settings (the only file the review writes to)
knowledge-base/      strategies, courses, books, research, lessons, changelog, journal
data/                minute bars and trades, written by the end-of-day job
infra/template.yaml  AWS SAM template (us-east-2)
docs/                setup, design, adding strategies, the channel routine
```

## Safety

- Paper only. No keys in this repo, ever: they live in AWS Secrets Manager.
- Guardrails are constants in `guardrails.py`, pinned by tests.
- One minute-tick at a time (reserved concurrency 1); state in a private, versioned S3 bucket.
