# Architecture and control model

Nil asked for a multi-agent system with checks between the parts, so that no single model's
mistake or appetite for risk can reach the account. The rule that holds everything together:

> **AI may analyse and propose. Only plain code decides, signs settings and places orders.**

## The parts

| Part | What it is | What it can do | What it cannot do |
|---|---|---|---|
| **Execution** (`live/runner.py`, Tick Lambda, every minute) | plain code | trade the strategies that are enabled **and approved**, with signed settings, through the risk gate | read anything an AI wrote except signed settings; change settings |
| **Risk gate** (`risk_gate.py`) | plain code | check every order and stop move at the broker boundary; refuse and log | be changed by settings or by any AI |
| **Guardrails** (`guardrails.py`) | plain code, constants | 1% daily loss stop, 10% drawdown halt, hard caps | be changed by anything but a code change Nil deploys |
| **TradingView webhook** (`tradingview.py`, its own Lambda with a public HTTPS address) | plain code | check the sender's address and passphrase, check the alert's shape and ETF, record it, queue it | trade, size, or skip the gate: the runner turns queued alerts into orders through the engine and the risk gate, only where a person has turned TradingView alerts on |
| **Prepare** (EndOfDay Lambda) | plain code | write the day's facts table and the review packet | — |
| **Analyst** | AI | read the packet; write notes (`analysis.json`) | propose, trade, sign, edit files |
| **Strategist** | AI | read packet + analysis; propose at most one change per group and one account-wide, each citing numbers from the facts table (`proposals.json`) | trade, sign, test its own idea, change code or guardrails |
| **Critic** | AI | read packet + proposals (**not** the analysis); approve or veto each (`critiques.json`) | propose, trade, sign |
| **Discipline auditor** (`review/discipline.py`) | plain code | report revenge sizing, overtrading after a strong morning, spike entries, cut winners and manual overrides; hold back a proposed change for thin evidence, no cooldown, or rule drift | accept a change, edit settings, touch the risk gate or guardrails |
| **Validator** (Validate Lambda) | plain code | check rules, check every cited number against the facts table, honour any veto, backtest on held-back days, sign accepted settings, write the record | run any AI; place orders |
| **Orchestrator / audit** (`review/orchestrator.py`, `review/audit.py`) | plain code | fix the order of steps; record each step's input hash, output and author under `audit/<day>/` | — |

In the API version the three AI roles are three separate Claude API calls (Review Lambda). In the
channel version they are three separate subagents in the Duet routine. Either way they write the
same three files and the same validator judges them.

## The nightly loop

```
16:10 ET  EndOfDay   bars, trades, journal, discipline audit -> facts + packet (code)
16:30 ET  Agents     analyst -> strategist -> critic, each a separate AI call (AI, propose only)
          Validator  starts when critiques.json lands in S3 (fallback 20:00)  (code)
            1. schema and rules: path is tunable, value in range, scope matches, one per scope
            2. evidence: every cited metric and trade exists in facts.json, numbers match
            3. critic: a veto, or a missing critique, rejects the proposal
            3b. discipline: hold if under 20 live trades in scope, under 5 sessions since
                the last change in scope, today-only evidence, or a 3rd same-way change
            4. test: baseline vs candidate on the group's own ETFs over the last 60 days.
               Must win on the held-back last 30% of days AND on both earlier halves, with
               drawdown no worse than 1.1x, and at least 20 trades in the earlier days
            5. accepted changes are combined, version-bumped, signed and written
          Report     daily report (P&L, each ETF vs its own buy-and-hold, review results)
next day  Execution  verifies the signature; trades the new settings
```

Group changes are tested independently on their own ETFs. An account-wide change is tested last,
on all ETFs, on top of the accepted group changes.

## Why each check exists

- **Separate roles, separate inputs.** The critic never sees the analyst's reasoning, so it judges
  the proposal on the facts rather than being talked into it.
- **Cited evidence, checked by code.** A proposal that quotes a number not in the facts table is
  rejected before it is tested. This is the main guard against hallucinated results.
- **Held-back days.** The strategist sees all recent data, so a change can fit noise. The test
  must also win on days it was not tuned on.
- **Signed settings.** `config/params.json` is accompanied by `config/params.sig`, an HMAC made
  with a key in SSM. Only the validator (after a passing test) and Nil (`sign-params`) can sign.
  If anyone, AI included, edits the settings file directly, the signature fails and the runner
  ignores the file: it uses the last good settings (or the built-in defaults) and writes an ALERT
  into the journal and the report.
- **Strategy approval.** A strategy trades only if it is enabled and its approval is
  `validation:<record>` or `human:<name>`. A proposal that turns a strategy on leaves it pending
  until the validator's test passes.
- **Deterministic risk gate.** Every entry is checked for: ETF in the universe; strategy approved
  for that ETF; quantity above zero; before the no-new-entries time and the 15:55 flatten; a stop
  on the right side; risk within the ETF's limit (UNG is half) and never above the $150 hard cap;
  notional within limits and never above $100k; at most 6 open positions and 30 trades a day;
  daily-loss and drawdown guards not hit even if every open stop fills. A stop move may tighten
  but never loosen. Exits are always allowed. Refusals are logged with the reason.
- **Least privilege per function.** Each Lambda reads only the SSM parameters it needs: trading
  functions get Alpaca and the signing key; the review agents get only the Claude key; the
  validator gets only the signing key. The GitHub sync role can touch `repo/` in the bucket and
  nothing else.
- **Outside signals get no shortcut.** A TradingView alert is a strategy slot like any other: off
  until a named person turns it on for a group or ETF (the review cannot), sized by the engine,
  checked by the gate, managed by the same exits. The webhook Lambda holds only its passphrase
  and can write only to `signals/tradingview/` in the bucket.
- **Discipline auditor.** Holds a change made on too little live evidence, too soon after the
  last change, or as one more small step the same way, so the review can't chase one bad day or
  drift. It only holds; it never accepts or loosens anything. Manual overrides are logged and
  compared with a replay of the day without them.
- **Code changes need Nil.** No part of the running system can change code. A new strategy or a
  guardrail change takes effect only when Nil deploys it with `sam deploy`.

## Where things live

| Thing | Where |
|---|---|
| Live state (open trades, guard) | `s3://trading-agent-<account>-state/state/runner.pkl` |
| Files (settings, data, knowledge base, review, audit, reports) | `s3://.../repo/`, synced with this repo |
| Secrets | SSM Parameter Store SecureString, us-east-2 (see SETUP.md) |
| Audit trail | `audit/<day>/<step>.json` |
| Every test result | `knowledge-base/experiments/` and `review/outcomes/<day>.json` |
| Discipline audits | `review/discipline/<day>.json`, plus a "Discipline" section in each journal |
| Manual actions (overrides) | `data/overrides/<day>.jsonl` |
| Manual pause switch | `control/pause.json` (read by the runner every minute) |
