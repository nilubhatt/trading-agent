# Design proposal: a deterministic, fast decision model and feedback loop

Written Dec 14 2026 for Nil, from his asks on Dec 13 (11:19-11:23 PM CT):

> "Make sure the report is detailed as to what data points drove what decisions"
> "And what was the outcome of the review for both positive and negative trades"
> "we need to look at paid if required but a good solution to build this decision model so that it
> is deterministic for agents over time and fast to lookup in a fast moving market"
> "let's design a system... To continually make this feedback loop easy fast and deterministic for
> agents to refer to"

**Status: proposal only.** Nothing here is built, bought or deployed. Code and deploys belong to the
build thread; Nil decides what gets built. Evidence behind each choice is in
`2026-12-14-systematic-trading-landscape.md`.

It builds on what the build thread already has or proposed (Dec 14): live decisions are plain code
with no LLM in the live path; a decision log and replay check are being built for the detailed
report; versioned, signed rules tables that the nightly review edits one line at a time; and,
later, an always-on runner.

---

## 1. Recommendation in one paragraph

Keep "AI proposes, code decides", and make the *decide* half table-driven and replayable. Live
trading reads one signed, content-hashed **rulebook** (decision tables per group, built from the
knowledge base) and one **feature snapshot** per ETF per bar, and writes a **decision record** for
every bar that says which rule rows fired on which numbers. Overnight, plain code labels every trade
and every skipped signal, the AI proposes **one rule-row change** per group, and a **validation
ladder** (ten years of our own SIP data, walk-forward, a random-entry benchmark, deflated Sharpe,
overfitting probability) decides. New rows run in **shadow** before they place paper orders; rows
whose live results drift below their tested expectation are **demoted automatically**. No new paid
data or servers are needed to start.

---

## 2. The live path: deterministic and fast

```
 pre-open (04:00-09:15 ET)            each completed 5-min bar                 broker
 ┌───────────────────────┐   ┌─────────────────────────────────────────┐   ┌──────────┐
 │ daily features (code) │──▶│ feature snapshot ─▶ rulebook lookup ─▶   │──▶│ risk gate│──▶ order
 │ ATR, prior range, NR7,│   │ (in memory)          strategy signal ─▶  │   │ (frozen) │
 │ trend, bias, events,  │   │                      decision record ──▶ │   └──────────┘
 │ gamma regime          │   └─────────────────────────────────────────┘
 └───────────────────────┘
```

### 2.1 Feature snapshot
- A fixed, named list of features per ETF, computed by versioned code (`feature_set_version`).
  Daily ones are computed before the open and saved once (`features/<day>/premarket.json`);
  intraday ones (range so far, pace vs normal, VWAP distance, minutes since open, day's return so
  far, opening-range high/low) update in memory on each bar.
- Every snapshot is hashed. The same bars always give the same snapshot.
- Lookup cost is a dictionary read: microseconds. No database in the live path.

### 2.2 Rulebook (decision tables)
A rulebook is a small JSON table per group, in the style of the OMG "Decision Model and Notation"
standard with a **first-match** policy: rows are checked top to bottom, the first row whose
conditions all hold decides.

| id | when (all must hold) | then | status | source | evidence |
|---|---|---|---|---|---|
| EQ-001 | `pace < 0.75` | sit out | paper | rules/sit-out-quiet-markets.md | Nil's rule |
| EQ-002 | `event_day == "FOMC" and minutes_to_event < 30` | no new entries | paper | calendar | Nil's rule |
| EQ-010 | `regime == "trend" and gamma == "negative"` | allow `noise_area_momentum`, size x1.0 | shadow | research/2026-12-14-... | exp-0007 |
| EQ-011 | `regime == "range"` | allow `vwap_reversion`, size x0.5 | shadow | ... | exp-0009 |
| EQ-099 | otherwise | allow `orb_placeholder` | paper | strategies/orb_placeholder | human:setup |

Rules about the rulebook, enforced in code:
- A row can only **select** strategies, **block** entries or **scale size down** (multiplier ≤ 1).
  It can never loosen the risk gate, the 1% daily stop, the 10% drawdown halt or the hard caps;
  those stay constants in `guardrails.py` and `risk_gate.py`.
- Conditions use only features from the snapshot, compared with numbers. No free text, no AI output.
- The rulebook is compiled into one bundle, hashed, and signed with the same HMAC key as
  `params.json`. An unsigned or mismatched bundle is ignored exactly as unsigned settings are now.
- Every row carries its knowledge-base page and its evidence record. A compile step fails if a row
  has no page, or a page lists a rule id the rulebook lacks, so the prose and the table can't drift.
- Rows marked `shadow` are evaluated and logged but never place orders.

This is the build thread's "signed rules tables, edited one line at a time", with three additions:
first-match semantics, a status per row (shadow/paper/retired), and the compile check against the
knowledge base.

### 2.3 Decision record (one per ETF per bar)
Append-only JSON lines, `decisions/<day>/<symbol>.jsonl`:

```json
{"ts":"2026-12-14T15:05:00Z","symbol":"SPY","bar_hash":"…","features":{"pace":0.82,"regime":"trend","gamma":"negative","ret_so_far":0.0041,"or_high":604.12},
 "feature_set":"fs-3","rulebook":"rb-sha256:…","params_version":7,"code":"fb47936",
 "rows_checked":["EQ-001","EQ-002","EQ-010","EQ-099"],"row_fired":"EQ-099","shadow_rows_fired":["EQ-010"],
 "signal":{"strategy":"orb_placeholder","side":"long","stop":602.90},
 "gate":{"ok":true},"order_id":"…"}
```

This is what the evening report reads to say, in plain words, "Bought SPY at 10:05 because rule
EQ-099 allowed the opening-range strategy; price closed 0.1 ATR above the 15-minute high, above
VWAP; market pace 82% of normal". That answers Nil's "what data points drove what decisions".

### 2.4 Replay check (nightly)
Re-run the engine on the stored bars with the logged rulebook, settings and code version. Every
decision must match exactly. A mismatch raises an alert and blocks that night's rule changes,
because it means live behaviour is not what the tests test.

### 2.5 Speed
- The decision itself is microseconds. The delay today is the schedule: a Lambda each minute on
  5-minute bars, so an order can follow a bar close by up to a minute.
- First **measure** it: log bar close time, order time and fill price vs the bar close in the
  decision record. If the lag costs more than about 0.05 R per trade over 20+ trades, move the
  runner to an always-on server on Alpaca's streaming bars (react within about a second).
- Cheapest verified option: **Amazon Lightsail, $7/month** (2 vCPU burst, 1 GB, public IPv4
  included; AWS pricing page, Dec 14). The build thread's ~$9/month EC2 estimate is similar; its
  price was not checked here. A cache server (ElastiCache) is not needed with one runner: features
  live in the runner's memory.

---

## 3. The feedback loop: from each day's wins and losses to validated rule changes

```
16:10  label (code) ──▶ 16:30 propose (AI) ──▶ validate (code ladder) ──▶ shadow ──▶ paper ──▶ monitor (code)
                                                        │                                         │
                                                        └──────── trial register ◀────────────────┘
```

### 3.1 Label every trade and every skipped signal (code, deterministic)
For each trade: R-multiple net of costs, best and worst point during the trade in R (MFE/MAE), how
much of the best point the exit kept, time in trade, the rule row that allowed it, the regime and
the feature values at entry. For each **signal not taken** (sit-out, blocked row, shadow row): what
it would have made with the same exits. Filters are rules too, and they get judged.

### 3.2 Judge process and outcome separately
Each trade lands in one cell. "Process" means: the trade matched its rule exactly, the data was
clean, and execution was normal (fill within the expected slippage).

| | Made money | Lost money |
|---|---|---|
| **Good process** | Keep. Counts toward the rule's evidence | **Normal loss. No change.** Counts toward the rule's evidence |
| **Bad process** | **Luck.** Flag the cause (bad fill, data gap, rule bug); do not credit the rule | Fix the cause first; the rule itself is not blamed |

Then per rule row: running count, average R, hit rate, and whether it is inside the band its
backtest predicted. The evening report gets a section "Review outcome: winning trades / losing
trades" built from this grid, which answers Nil's "what was the outcome of the review for both
positive and negative trades". A good-process loss is never, by itself, a reason to change a rule.

### 3.3 Propose (AI, offline)
The analyst / strategist / critic flow stays. The strategist's output becomes a structured
**rule-row diff**: add, change or retire one row in one group, with the numbers it cites from the
facts table. It is filed as a hypothesis with an id. The AI never sees live prices during the day
and never writes the rulebook.

### 3.4 Validate (code, in this order; any failure stops)
1. **Schema and limits.** Row uses known features; action can only select/block/scale down; one
   change per group (as now).
2. **Long-history walk-forward.** Test the candidate rulebook against the current one on Alpaca SIP
   1-minute bars since 2016 (already paid for, via Algo Trader Plus), in yearly folds, with the real
   spread plus a slippage allowance. Must win in at least 70% of folds and in the most recent fold.
   The current 60-day test stays as a quick recent-market sanity check.
3. **Random-entry benchmark.** Same exits, same sizing, random entry times and directions,
   200+ runs. The candidate must beat at least 95% of them. This is the test that separates a real
   entry signal from good exits plus luck.
4. **Buy-and-hold benchmark** of each ETF, as now.
5. **Deflated Sharpe ratio** ≥ 0.95, using the number of variants ever tried from the trial register.
6. **Probability of backtest overfitting** < 0.2 across the candidates tried for that group (CSCV
   on 16 time blocks).
7. **Discipline auditor** holds (thin live evidence, too soon after the last change, drift), as now.

### 3.5 Shadow, then paper
- A **new row or new strategy** passes the ladder, then runs in **shadow** (logged, no orders) for
  at least 20 trades and 10 sessions. It is promoted to paper orders only if its shadow results sit
  inside the band its backtest predicted. This is Kevin Davey's "incubation" and matches Nil's rule
  that anything new is paper-tested until it is right.
- A **parameter tweak** to an existing row (within its allowed range) that passes the ladder can go
  live the next day, as now (Nil's "Option one").

### 3.6 Monitor and retire (code)
- For each live row, a CUSUM alarm on its trade-by-trade R against the expectation from its test.
  When it trips, the row is moved to `shadow` automatically and Nil is told. Demotion only ever
  reduces trading, so it can be automatic; promotion never is.
- A row with zero trades for 60 sessions is listed for review (it may be dead weight).

### 3.7 Trial register
Append-only `knowledge-base/experiments/trials.jsonl`: every candidate ever tested, pass or fail,
with its hash, group, dates and results. The deflated Sharpe and overfitting tests use it. Without
it, every new test looks better than it is.

---

## 4. Making the knowledge base fast for agents to use

- **One index file**, `knowledge-base/index.json`, generated nightly: every rule id → its page,
  status, evidence record, live stats (trades, average R, last change). Agents read this first; prose
  pages only when they need the reasoning.
- **Strategy pages get a fixed "Rules" table** using the same row ids as the rulebook, so the human
  text and the machine table describe the same thing and the compile check can compare them.
- **Lessons get ids** and link to the rule rows they affected (`L-0012 → EQ-010`).
- **Queries over logs** use DuckDB on the JSON/Parquet files in S3: free, runs inside the existing
  Lambdas, no database server. History bars are cached once as Parquet per ETF per year (about
  8 ETFs × 10 years of 1-minute bars, a few hundred MB).

---

## 5. Paid data and infrastructure: options and prices

Nothing needs buying to build this. Prices checked Dec 14 2026 on the providers' pages unless noted.

| Option | Price | What it adds | Advice |
|---|---|---|---|
| **Alpaca Algo Trader Plus** (already paid) | $99/month | All-exchange real-time stock data, unrestricted history since 2016, OPRA options feed, 10,000 history calls/min | Use it fully: 10-year walk-forward and a first gamma-regime proxy from options data, at no extra cost |
| Amazon Lightsail always-on runner | $7/month (1 GB, IPv4 included) | Streaming bars, react within ~1 s instead of up to 60 s | Only if the logged lag proves costly |
| SpotGamma | Essential $99/mo, Alpha $299/mo | Dealer gamma levels on a website | Their page documents no data API, so it can't feed the code. Don't buy; build our own proxy first |
| Databento US equities, Standard | $199/month | Tick and order-book data | Not needed at 5-minute bars |
| Massive (formerly Polygon) Stocks Advanced | $199/month (third-party price page, Sept 2026) | Another real-time feed | Duplicates Alpaca. Skip |
| FirstRate Data US ETF history | Price not shown on page; perpetual licence | 1-minute ETF bars back to 2000 | Only if we want to test through 2008. Optional, later |
| Analyst consensus for EIA gas storage | No cheap source found | "Surprise" vs expectation for UNG | Skip for now (already noted) |

---

## 6. What changes in the current system, and in what order

| Phase | Work | Who | Depends on |
|---|---|---|---|
| 0 | Decision log + replay check (in progress) | build thread | — |
| 1 | Feature snapshot with version; rulebook tables (first-match, status per row) signed like settings; KB compile check; trial register; 10-year SIP Parquet cache | build thread | Nil's go-ahead |
| 2 | Validation ladder steps 2, 3, 5, 6; shadow lane; CUSUM demotion; report sections "what drove each decision" and "review outcome for wins and losses" | build thread | Phase 1 |
| 3 | First real candidate strategies (from the research page, section 7), each through the ladder and shadow | build thread + review | Phase 2 |
| 4 | Optional always-on Lightsail runner | build thread, Nil deploys | Measured lag |

For the report work now under way in the build thread: the decision record schema in 2.3 and the
process/outcome grid in 3.2 are the two pieces Nil's report asks need. Logging rule row ids and
feature values per decision from day one makes both possible later without re-running anything.

## 7. Decisions for Nil
1. Approve this design as the direction for the build thread (phases 1-2).
2. New rows and strategies go through a shadow period (20 trades / 10 sessions, no orders) before
   paper orders, while parameter tweaks keep going live the next day. This slows new ideas by a
   couple of weeks in exchange for not trading untested rules.
3. No paid data or servers now; revisit the $7/month always-on runner once lag is measured.
