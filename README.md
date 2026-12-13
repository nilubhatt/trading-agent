# trading-agent

A self-improving intraday ETF trading agent for an **Alpaca paper account** ($100k).
Private repo. Paper trading only: the code refuses any Alpaca address except the paper one.

**To install it, or to run it day to day from any browser or phone, start with [INSTALL.md](INSTALL.md).**

## Status (December 2026)

- **Built:** engine, guardrails and a deterministic risk gate, per-instrument groups with their
  own benchmarks, exits that let winners run, backtester with spread and fees, Alpaca paper
  broker, minute-by-minute live runner, multi-agent nightly review with a plain-code validator
  and signed settings (both versions), audit trail, daily report, knowledge base, AWS template
  with a token-free GitHub sync, a secured TradingView webhook, a discipline auditor, the sit-out rule, a morning market bias, an overnight-hold shadow test, 83 passing tests.
- **Deployed:** on AWS us-east-2 since Dec 13 2026, armed for paper trading from Mon Dec 14.
- **Strategy:** only a **placeholder** (`orb_placeholder`, an opening-range breakout) that
  exists to prove the pipeline end to end. The real strategies will come from the ArcisFX
  Swing Trading Blueprint course, the Brooks Trading Course and the books, once they are read
  and written up in `knowledge-base/`. See [docs/ADDING_A_STRATEGY.md](docs/ADDING_A_STRATEGY.md).
- **Not yet run on real market data.** The AWS end-of-day job saves Alpaca minute bars to
  `data/bars/1min/` every day, and the backtester and review use them from then on.
- **Deployed to AWS** (us-east-2) on December 13, 2026. Setup: [docs/SETUP.md](docs/SETUP.md).

## The rules it trades by

| Rule | Value | Who can change it |
|---|---|---|
| Universe | equity index: SPY, QQQ, IWM; sectors: XLK, XLF, XLE; commodities: UNG, GLD | Nil |
| Style | Intraday, long or short, flat by 15:55 ET | Nil |
| Risk per trade | ~$100 (size = risk / (stop distance + costs)); UNG at half; never above $150 | review, within ranges |
| Winners | no profit cap: once up $100 the stop moves to breakeven plus $10, then trails below recent swing lows so a trade stays in while the move holds; big winners keep at least half their best profit ([details](knowledge-base/trade-management/exits.md)) | review, within ranges |
| Daily loss stop | stop trading for the day after −1% of the account | **nobody (hard-coded)** |
| Drawdown stop | stop entirely after −10% from the high; only a person can restart | **nobody (hard-coded)** |
| Benchmark | each ETF vs its own buy-and-hold; the portfolio vs SPY buy-and-hold; stretch goal $10–15k a month | Nil |
| Strategies per group | each group (and ETF) has its own strategies and settings, evolved on its own data | review proposes, code validates |

Every result counts the bid-ask spread, stop slippage and SEC/FINRA sell fees.

## TradingView alerts

Alerts from Nil's TradingView can send trades in through a webhook (AWS version of the trading,
so either review version). They get no shortcut: only our ETFs, off until Nil turns them on for a
group, sized by the engine, checked by the risk gate and guardrails, managed by the same trailing
stop, and recorded whether accepted or not. Setup and the exact alert message:
[docs/SETUP.md](docs/SETUP.md#tradingview-alerts-optional).

## Discipline auditor

Plain-code checks for the habits that hurt traders: sizing up after losses, overtrading after a
strong morning, entries on spike candles, cutting winners early, changing rules after one bad
day, rules drifting one way, and manual overrides. It reports in the journal and the evening
email, and it can hold back a proposed settings change. It can never loosen the risk gate.
Manual `pause` and `resume` commands are logged as overrides. Details:
[knowledge-base/discipline/README.md](knowledge-base/discipline/README.md).

## Two versions, one codebase

| | Trading | Review agents | Validator | Report |
|---|---|---|---|---|
| **Channel version** | AWS, every minute | 3 subagents in the Duet channel (subscription) | AWS, plain code | emailed from the channel |
| **AWS version** | AWS, every minute | 3 Claude API calls on AWS (API key) | AWS, plain code | emailed with Amazon SES |

Switch by redeploying with `ReviewMode=channel` or `ReviewMode=api`.

## How the self-improvement loop works

AI proposes, plain code decides ([docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)).

1. After the close, the day's trades go to `data/trades/`, a journal entry to
   `knowledge-base/journal/`, and the code writes a facts table and a review packet.
2. An **analyst** reads the packet. A **strategist** proposes at most one change per group and
   one account-wide, each citing numbers from the facts table. A **critic**, who doesn't see the
   analyst's notes, approves or vetoes each. They are separate AI calls and can only write files.
3. The **validator** (plain code) rejects anything off-limits, out of range or citing numbers
   that aren't in the facts, honours vetoes, lets the **discipline auditor** hold back changes
   with too little live evidence or that keep pushing one setting the same way, and backtests each change on that group's ETFs. A
   change is kept only if it wins on held-back recent days and on both earlier halves without a
   worse drawdown.
4. Accepted changes are signed and go live the next morning. The live runner ignores unsigned
   settings. Everything goes to `knowledge-base/changelog.md`, `experiments/`, `lessons.md` and
   the audit trail in `audit/<day>/`.

The review can only touch the settings listed by `trading-agent params paths`. It cannot edit
code, the guardrails or the risk gate.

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
config/params.json   the live settings, signed by config/params.sig
audit/               who did what at each review step
knowledge-base/      strategies, courses, books, research, lessons, changelog, journal
data/                minute bars and trades, written by the end-of-day job
infra/template.yaml  AWS SAM template (us-east-2)
docs/                setup, architecture, design, adding strategies, the channel routine
```

## Safety

- Paper only. No keys in this repo, ever: they are SSM SecureStrings in AWS, and each Lambda can
  read only the ones it needs. No GitHub token is stored anywhere.
- Guardrails and hard caps are constants in `guardrails.py`, enforced on every order by
  `risk_gate.py` and pinned by tests.
- Settings take effect only with a valid signature; strategies trade only once approved.
- One minute-tick at a time (reserved concurrency 1); state in a private, versioned S3 bucket.
