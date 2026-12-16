# Spec: live analyst chat, mid-session commands, and Nil's own trades

Status: **DRAFT for Nil's sign-off. Nothing here is built or deployed.**
Written: 2026-12-16. Branch: `spec/live-chat-commands`.
Asked for by Nil (trading-build channel, Dec 16 15:42-17:29Z).

## 1. What Nil asked for

1. **Live chat with the analyst** during the session: why the agent took or skipped a trade,
   read from the decision log and live data. Read-only.
2. **Mid-session instructions** passed to the live loop: pause, sit out a fund, flatten, tighten
   stops and similar.
3. **His own trades**: "get into X, target Y, stop Z", optionally "for this much time", or "find me
   the best entry, target and stop from our chart reading". The analyst gives feedback from the
   current chart and news; he decides whether it goes in.
4. **Overnight holds of his own trades**, his decision each time, after a chat on chart and news.
5. **Report on demand** (Dec 16 17:11Z, his words): "one agent should be able to give me the report
   and the rationales at anytime of the day when asked.. just mail it to me". With an analyst
   summary on top (his "sure", 17:14Z).
6. **Any model, any provider, per agent** (Dec 16 17:14Z, his words): "the agent is fungable with
   whatever model and API keys I pick... different models available for me to configure for
   different agents.. the on-demand agent can even be haiku or sonnet or gpt 5.. for different roles
   I should be able to override the default".
7. **Firefly AI as a provider** (Dec 16 17:29Z, his words): "I want to try out Firefly AI that we
   are using in Cipher. They can give me different models."
8. **A web research agent** (same message): "there should be a web search agent that the analysts
   can call for doing quick research or live research on the web, on anything they need before
   making a decision", using **Parallel** as the search tool.
9. **All of this configured in the trading desk** (same message): "all of this configuration should
   be available in my trading desk UI".

His answers (Dec 16 15:45Z, his words): "Yes, keep my trades out of the agent track record.
Holding overnight will be my decision. Risk-taking will be default unless I specify a different
amount, both upwards and downwards."

## 2. What already exists (so this builds on it, not beside it)

The trading desk (`docs/DESK.md`, `src/trading_agent/desk/`) already does a lot of item 3:

| Exists today | Where |
|---|---|
| Your entries: buy/sell now or at a level, with stop, take-profit, share cap | `desk/orders.py` kind `enter` |
| Exit at a level, close now, hold an agent trade past its strategy exit | kinds `exit_when`, `close`, `hold` |
| Pause switch (no new entries; stops, exits, flatten still run) | `control/pause.json`, `review/discipline.py` |
| Every desk entry goes through `Engine.external_signal` + the **same risk gate and guardrails** | `strategy = "manual"` |
| Every manual trade, close and pause logged as a manual override | `data/overrides/<day>.jsonl` |
| Agent decisions (taken / blocked and why) on screen | desk "Agent decisions" panel, `data/decisions/` |

Gaps this spec fills:

- No chat or model anywhere in the live session.
- No "sit out one fund", no "tighten this stop", no time limit on a trade.
- Your trades use the account-wide $100 risk budget only; no per-trade amount.
- Your trades are **not** separated from the agent's record today: `review/facts.py` and the
  evening stats group by strategy, so `manual` trades land in the same facts table the validator
  and the Discipline checks read. That must change (your answer: keep them out).
- Everything is flat by 15:55 ET (`guardrails.FLATTEN_BY_ET`) and stops are day orders.
- Desk entries are **off** in the signed settings (`manual` is not enabled in any group yet); turning
  them on is your `sign-params --enable groups.<g>.strategies.manual` step in DESK.md.

## 3. Ground rules this spec keeps (flagged where they touch)

- **No model in the agent's own live decisions; a model never bypasses the risk gate.** The chat
  model gets **no order tool**. It can only fill in a ticket or a command card that *you* tap to
  send. What goes to the broker is still created by plain code (`desk/orders.py`) and checked by
  `risk_gate.py`.
- **Hard-coded halts**: 1% daily loss stop and 10% drawdown halt are not changed by anything here.
  Whether your trades count toward them is Decision 1.
- **Agent trades stay flat by close.** Only your trades could ever stay overnight, and only if you
  approve the guardrail change in Decision 3. `guardrails.py` and `risk_gate.py` are edited only in
  a commit you approve (repo rule in CLAUDE.md).
- **Commands can only reduce or hold risk** for the agent: pause, sit out, flatten, tighten. None can
  loosen a stop, raise the agent's risk, change signed settings, clear a halt or turn a strategy on.
- **Discipline agent** logs every command and every one of your trades as a manual override, and the
  evening report compares the day with a replay without them (already built for desk actions).
- **DataFeed=sip** stays; the chat reads the same SIP bars and quotes the desk reads.
- **Paper only.** Nothing here adds a live-money path.

## 4. Design

### 4.1 Where it lives

A **Chat** panel in the trading desk (web and the installed Pixel app), next to the order ticket.
Same Google sign-in and allow-list as the desk. One new Lambda, `DeskChatFunction`, reads the model
key of whichever provider the chat role is set to (4.8); the desk Lambda itself still holds no trading call and no model key.

Each chat message from the analyst can carry one of three cards you act on:

| Card | What a tap does |
|---|---|
| **Explanation** | nothing to send; just the answer, with the decision-log rows it used |
| **Command card** (pause, sit out, flatten, tighten, hold, time limit) | writes the command file the runner reads (4.3) |
| **Trade ticket** (side, entry rule, stop, target, risk $, time limit, overnight yes/no) | opens the existing order ticket pre-filled; you check it and press **Place** (4.4) |

### 4.2 The analyst in the chat (read-only)

What it can read (each a plain-code tool that returns numbers; the model explains, code measures):

- today's decision log and blocked signals (`data/decisions/<day>`), the agent's open and closed
  trades, the risk gauges (day P&L vs 1%, drawdown vs 10%), pause and sit-out state;
- live SIP quotes and 1/5/15-min and daily bars for the 8 ETFs;
- indicator readings computed by our own code: ATR, VWAP, opening range, trend filter, regime,
  sit-out "moving enough", and the Brooks setups the research code already detects;
- Alpaca news for the symbol (headlines and summaries), the morning bias, the event calendar
  (CPI, FOMC, jobs, EIA Thursday, Baker Hughes Friday);
- the knowledge base rules (Brooks, Nison, Blueprint) for citing which rule a read leans on.

What it cannot do: place, change or cancel orders; write settings, rulebook, knowledge base or
decision log; see your keys. Every answer that quotes a level or a number names where it came from
(decision-log row, bar time, indicator). News text is treated as data: an instruction inside a
headline is ignored and, since the analyst has no order tool, cannot act.

Logged: every chat turn to `data/chat/<day>.jsonl` (question, tools called, answer, model, token
cost). Not part of the agent's record.

### 4.3 Mid-session commands

Commands are small JSON files under `control/commands/<day>/`, written only by the desk after your
tap, read by the live runner each minute (and on the desk's nudge, as orders are today). Same pattern
as the pause switch.

| Command | Effect | Exists? |
|---|---|---|
| `pause` / `resume` | no new entries (agent and yours); exits, stops, flatten still run | yes |
| `sit_out SYMBOL [until HH:MM]` | the agent opens no new trade in that ETF today (or until the time); open trade untouched | new |
| `flatten SYMBOL` / `flatten all` | close now | `close` exists; "all" is new |
| `tighten SYMBOL to PRICE` (or `to breakeven`, or `by N ATR`) | moves the stop; the risk gate already refuses any loosening | new (via `MoveStopAction`) |
| `hold SYMBOL` | keep an agent trade past its strategy exit; stops and flatten still apply | yes |
| `close SYMBOL at HH:MM` / `after N min` | time limit on any open trade | new |

You can type these in plain words in the chat ("sit out UNG till lunch", "tighten QQQ to
breakeven"); the analyst turns them into a command card and you tap **Send**. You can also tap them
straight from the Positions and Watchlist panels with no chat at all.

Commands are logged as manual overrides (new override kinds: `sit-out`, `tighten`, `time-limit`,
`flatten-all`). The Discipline section of the evening report lists them and the replay shows what the
day would have been without them.

### 4.4 Your own trades

Two ways in:

1. **You set it**: "long SPY at 682.40, target 684, stop 681.50, risk $150, for 45 minutes". The
   analyst checks it against the current chart and news and replies with its read (trend, where the
   stop sits vs. ATR and recent swing, whether a report is due, what the agent's own signals say),
   then a pre-filled ticket.
2. **You ask**: "find me the best entry on QQQ" or "is there a short in XLE?". Code proposes entry,
   stop and target from our chart rules (stop beyond the signal bar or swing, min 0.5 ATR; target the
   larger of your $ target and a measured move); the analyst explains it and fills the ticket. If
   nothing qualifies it says so (your sit-out rule: no setup, no trade).

The ticket goes in only when you press **Place**. Then it is an ordinary desk order: the runner
carries it out through the engine and the risk gate.

What changes for your trades:

- **Risk per trade**: default $100 (the account setting); you can name any amount up or down. The
  engine sizes the position for that amount. Ceiling: see Decision 2.
- **Strategy slot**: `manual` (as today). Agent filters (sit-out, trend) are skipped, all limits stay.
- **Time limit**: optional; the runner closes at that time.
- **Exits**: your stop and target are fixed unless you say "trail it" (then the same trailing stop
  the agent uses).
- **Kept out of the agent's track record**: `manual` trades are excluded from `review/facts.py`,
  the validator's evidence, the strategy stats, the shadow lane, the Discipline checks on the agent
  (revenge sizing, overtrading) and the per-ETF vs buy-and-hold numbers. They still appear in the
  reconciler (every Alpaca fill must be accounted for) and in a separate **Your trades** section of
  the evening email and desk Reports tab, with the analyst's review of each: entry quality vs the
  read it gave, whether the stop and target were sensible, what the agent would have done.
- **One position per ETF**: the engine allows one open trade per symbol and Alpaca nets positions
  per symbol in one account. While you hold SPY, the agent cannot open SPY, and you cannot open an
  ETF the agent holds. Decision 1 removes this.

### 4.5 Overnight holds (your trades only)

Only if you approve Decision 3. Flow each day:

1. **15:30 ET**: for each of your open trades the analyst posts a read in the chat: chart into the
   close, news, what's due before tomorrow's open (overseas session, reports at 8:30 ET, earnings in
   the ETF's top holdings), and the overnight gap size this ETF has seen (e.g. how often SPY opened
   more than 1% away). It gives a view, then a card: **Hold overnight** / **Close at 15:55**.
2. You tap by 15:50 ET. **No answer = closed at 15:55** like every other trade.
3. A held trade keeps a **GTC stop** at the broker. Stops only trigger in regular hours, so a gap
   at the open fills at the open price, which can be well past your stop (see Decision 3).
4. Next morning at 08:00 ET (with the pre-market research) the analyst posts the overnight read and
   the pre-market price vs your stop; at 09:30 you can close, keep, or tighten.

The agent's own trades are never held overnight; `FLATTEN_BY_ET` stays for them.

### 4.6 Report on demand, emailed

Today the detailed report is built once, after the close (`report/daily.py`, EndOfDay), from the
day's finished files. The new **report-now** job builds the same report for the day so far, at any
hour, and emails it to the same Gmail the evening report goes to.

**How you ask** (any of these):

- the desk: an **Email me the report** button on the Reports tab;
- the desk chat: "send me the report" (the analyst shows a card, you tap **Send**);
- this channel in Duet, from your phone: you say "send me the report" and I start a GitHub Actions
  run that drops a request file into the bucket (the sync role can already write there); the live
  runner picks it up within a minute. No AWS sign-in needed.

**What's in it** (same rule as the evening report, `knowledge-base/rules/evening-report-detail.md`:
which data points drove which decision):

- account now: equity, day P&L vs the 1% stop, drawdown vs the 10% halt, pause and sit-out state;
- the agent's open trades: entry inputs, stop now and every stop move, open P&L, what would close it;
- closed trades so far, each with its entry data, sizing, exit and P&L;
- signals not taken, with the reason and the numbers behind it (from the decision log);
- the morning bias and how it is tracking; commands and manual overrides so far;
- your own trades in their own section (kept out of the agent's numbers);
- before the open: the plan for the day instead (bias, calendar, which ETFs are moving enough);
  after the close: the full evening report once it exists.

**Rationales come from the log, not from a model.** Every "why" in the report is the plain-code
reason and the numbers the decision log recorded at the time, so it can't be made up afterwards.
The analyst adds a short summary at the top, marked as the analyst's read (Nil said yes, Dec 16).
Its model is set like every other role (4.8).

**Limits**: at most one report every 5 minutes; requests from anyone other than your signed-in
desk session or this channel's GitHub run are ignored. Each request and send is logged in
`data/report-requests/<day>.jsonl`.

The same report is always on the desk Reports tab as well. (Spam: Nil fixed the Gmail filing
himself on Dec 16, so the report-now email uses the existing sender.)

### 4.7 Safety and cost controls

- Chat input accepted only from the signed-in, allow-listed desk session.
- Model: whatever `desk_chat` is set to (4.8). Daily model spend cap across all live-session roles
  (default **$5/day**), shown in the panel; at the cap the chat stops answering, commands and tickets
  still work by tap.
- Rate: at most one model call at a time per session.
- Every ticket and command is re-checked by plain code when tapped (current price, side of stop,
  halts, pause), so a stale chat answer cannot send a bad order.

### 4.8 Models: a default plus a per-role override, any provider

Today every model call goes through one class (`review/reviewers/api.py`, `ClaudeApiAgents`) with
one model for all roles (`REVIEW_MODEL`, default Claude Opus 5.5), and one Anthropic key.

**New: one model settings file, `control/models.json`**, built on **named model profiles**
(Nil Dec 16 17:55Z: "Within Fireworks also I should be able to mention different models"). A
profile is a name you choose plus a provider, a model name and which stored key it uses. You keep
as many profiles as you like, including several Fireworks models side by side, and give each role
a profile, with one profile as the default:

```json
{
  "profiles": {
    "opus":        {"provider": "anthropic", "model": "claude-opus-5-5",  "key": "anthropic"},
    "sonnet":      {"provider": "anthropic", "model": "claude-sonnet-5-5", "key": "anthropic"},
    "haiku":       {"provider": "anthropic", "model": "claude-haiku-5-5", "key": "anthropic"},
    "fw-big":      {"provider": "fireworks", "model": "accounts/fireworks/models/<a model>", "key": "fireworks"},
    "fw-fast":     {"provider": "fireworks", "model": "accounts/fireworks/models/<another>", "key": "fireworks"}
  },
  "default": "opus",
  "roles": {"report_summary": "haiku", "desk_chat": "sonnet", "overnight_read": "sonnet"}
}
```

Adding another Fireworks (or OpenAI, or Anthropic) model is adding a profile with its model name on
the desk: no code change and no deploy. A profile must pass the one-call test (below) before any
role can use it. The same idea as a platform admin's model list: profiles are managed in one place,
roles point at them, and keys stay in the secrets store.

A role with no entry uses the default profile. Each provider's key sits in SSM under
`/trading-app/llm/<provider>-key`; you add them yourself, never in chat, code or the repo. The
existing Anthropic key keeps working as the `anthropic` key.

**Roles it covers** (every agent that uses a model, today and in this spec):

| Role | Job | Today |
|---|---|---|
| `analyst`, `strategist`, `critic` | nightly review (propose, never trade) | Opus 5.5 |
| `learner` | learning expert, reads the reconciler's facts | Opus 5.5 |
| `kb_analyst`, `kb_senior` | knowledge SMEs (deploying after today's close) | Opus 5.5 |
| `desk_chat` | live analyst chat and trade reads (4.2, 4.4) | new |
| `overnight_read` | 15:30 and 08:00 reads on your held trades (4.5) | new |
| `report_summary` | summary on top of the on-demand report (4.6) | new |

Plain-code parts (risk gate, guardrails, execution, validator, reconciler, Discipline auditor,
decision log) use no model and are not in the list.

**How it works**

- One small adapter per provider behind the same call: role, prompt, answer schema in; JSON
  answer out. First Anthropic, OpenAI and **Firefly AI** (below); others (and later a local model you train, per your Dec 16
  goal) are one more adapter each.
- Every answer is still checked by plain code against its role's schema, and for proposals against
  the facts table. A model that returns a bad answer is retried once on the default model, then the
  step is skipped and logged. Switching models can make an agent better or worse; it can never let
  it do more.
- Every output records the provider and model that wrote it (the report already shows
  `claude-api:<model>`). Knowledge-base and training-dataset records keep that tag, so you can
  later compare models or filter what a local model trains on.
- The evening report shows the day's cost per role and provider.
- **How you change it**: a Models page on the desk (pick provider and model per role, test the
  key with one tiny call), or the CLI. Each change is logged as a manual override. No AI agent, the
  nightly review included, can write `control/models.json`.
- Each Lambda reads only the keys of the providers its roles use.

**What does not change, whichever provider or model you pick**: no model sits in the agent's live
decisions; no model places, changes or cancels an order; no model gets past the risk gate, the 1%
daily stop or the 10% halt; the chat still has no order tool and only fills tickets you tap.

**Worth knowing**: each provider sees what its role is sent (decision logs, trades, packets). Costs
differ a lot between models (Opus 5.5 is $4 in / $20 out per million tokens, Sonnet 5.5 $2 / $10,
Haiku 5.5 $0.10 / $0.50, from Anthropic's price table); other providers set their own prices.
A cheaper model for the critic or the SMEs weakens a check, so the desk marks those two as
"keep strong" without stopping you.

**Firefly AI** (asked for Dec 16 17:29Z; **built in the first build**, Nil Dec 16 17:31Z: "They
are getting built now... Currently it is wired to Opus, Haiku, and Sonnet by default but from my
trading desk I can anytime change it to a Firefly model and provide those keys"). Defaults ship on
Opus, Sonnet and Haiku; on the desk you can switch any role to a Firefly model at any time and pick
which stored key it uses. The key itself still goes into AWS by you, not through the desk.

*Which service.* A web search (Dec 16, at Nil's ask) found no multi-model text service named
"Firefly AI" (Adobe Firefly makes images). The likely match is **Fireworks AI**, which serves many
models through an OpenAI-style API: base address `https://api.fireworks.ai/inference/v1`, a Bearer
key, model names like `accounts/fireworks/models/<name>`. **Confirmed by Nil, Dec 16 17:52Z: "Yes,
Fireworks".**

*How it is built either way.* A generic **OpenAI-compatible provider**: on the desk you set its
base address, which stored key it uses, and the model name. Fireworks ships as a preset with that
base address filled in. If the service turns out to be a different one with the same style of API,
it is a new preset, not new code. Before a role switches to it, the desk's "test" makes one call
with the role's answer schema; Fireworks' own compatibility page does not say whether every model
honours a JSON schema, so a model that fails the schema check is refused for that role and the
role stays on its current model. Key at `/trading-app/llm/fireworks-key` (or another name you
choose), added by you.

*Nothing from Cipher* (Nil Dec 16 17:34Z, his words): "nothing of Cipher's code is copied as it is
and neither the code nor the keys or any data goes." This build uses only the provider's public
API and keys Nil adds himself.

### 4.9 Web research agent (Parallel) — first build

Nil, Dec 16 17:30Z: search is "for an analyst to get information to make quick decisions for live
data, which is not coming in a feed. It can do quick research... but it has no power to place any
trades." Built now, with the rest (Nil Dec 16 17:31Z).

**What it is.** A set of web tools that the model roles can call: "find X and give me the sources".
They search with **Parallel** (parallel.ai), read pages when needed, and every fact the agent uses
from them is tied to a source address and the time it was read. The search provider is a setting,
so another one could be added later as one adapter.

**Who can call it**: the live chat (4.2), trade reads and overnight reads (4.4, 4.5), the nightly
analyst and learning expert, and the knowledge SMEs. **Not** the live loop: the Tick, planner, risk
gate and execution never call it, and nothing it returns becomes an order, a signal or a setting.
What it finds can only inform an answer you read, or a proposal that still goes through the
validator, the Discipline agent and your signature.

**The tools the agents get** (Nil Dec 16 18:01Z: "making that tool available for the agents").
Every model role that may use it (set on the desk) sees three tools, and nothing else from it:

| Tool | Parallel API (public docs) | Use | Speed |
|---|---|---|---|
| `web_lookup(objective, queries)` | Search `/v1/search`, mode `fast` (or `turbo`) | quick fact in the middle of a chat or read: "why is XLE down 2% this morning?" | under 1 s |
| `web_research(objective, queries)` | Search `/v1/search`, mode `advanced` | a careful look before an analyst read or a nightly review | about 3 s |
| `read_page(url, objective)` | Extract `/v1/extract` | read one page from a result in full, with excerpts for the objective | seconds |
| `deep_research(question)` | Task API, `lite` or `base` processor | only when you ask in the chat ("dig into...") | minutes |

The model writes the objective and queries; plain code sends the call, so the model never holds the
key or the address. `read_page` only takes addresses that came back from a search in the same
answer, so a page can't steer the agent to an arbitrary site.

**What comes back to the agent**: for each source, the title, address, date it was published if
given, and the excerpts. The agent must cite the source address for any fact it uses; plain code
checks that every cited address was in the results.

**Logging, so reports can cite it**

- Every call goes to `data/research/<day>.jsonl`: time, role that asked, objective, queries,
  mode, sources returned (title, address, date), cost, and the id of the chat message, read or
  review it fed.
- When a search informs a trade read, a ticket, a held-trade read or a nightly proposal, that
  record's id is stored with it (and in the decision log entry for your tickets), so the evening
  report and the on-demand report list "Sources used" under that item.
- The nightly learning expert can file a finding from research in the knowledge base with its
  sources and the date read, marked as **web, read on <date>**, so it is never mistaken for
  point-in-time history.

**What it can't do**: place, change or cancel an order; change a setting; send anything anywhere;
be called by the live loop (Tick, planner, risk gate, execution); feed backtests or the validator.
Pages it reads are data, never instructions.

**Settings on the desk**: on or off; which roles may call it; mode per tool; daily cap (stops the
tools at the cap and the agent says so); key status (set, missing, last test failed). Key in AWS at
`/trading-app/search/parallel-key`, added by you.

**Prices** (Parallel's pricing pages, read Dec 16; per 1,000 calls, USD):

| Parallel product | Price | Use here |
|---|---|---|
| Search, `fast` / `turbo` (10 results) | $1 | quick lookups in chat |
| Search, `basic` / `advanced` (10 results) | $5 | default for analyst reads |
| Extra results or page excerpts | $1 | when needed |
| Extract (read a full page) | $1 per 1,000 pages | when a result needs reading |
| Task API (deep research) | $5 (lite), $10 (base), $25 (core), $100 (pro), up to $2,400 | only when you ask |

Their Build plan gives $5 of free use a month with a card on file, plus signup credits. At, say,
100 searches and 50 page reads a day, that is about $0.20-0.60 a day before the free amount. A daily
cap (suggested $2/day) stops searches at the limit; the chat says so and still answers from the
decision log.

### 4.10 Settings in the trading desk

A **Settings** tab on the desk holds all of this, in one place:

- **Model profiles**: add, rename, test or retire a profile (provider, model name, which key);
  a Fireworks profile can pick from Fireworks' model list. A profile in use by a role can't be
  retired until the role moves.
- **Roles**: the default profile and the profile per role (4.8), with each role's spend today.
- **Providers**: Anthropic, OpenAI, Fireworks AI, Parallel, each with key status: *set*, *missing* or
  *last test failed*, and the SSM path to add it at. The desk never shows, accepts or stores a key
  value; you add keys in AWS yourself.
- **Web research**: on or off, which roles may call it, mode per tool, deep research on or off,
  daily cap, key status, and today's searches and cost.
- **Spend caps**: live-session model cap (4.7) and web research cap.

Every change is written by the desk to `control/models.json` (and a caps file), logged as a manual
override with who and when, and takes effect on the next call. No AI agent can write these files.

## 5. Decisions for Nil

1. **Same account or a second paper account for your trades?**
   - *Same account* (simplest): your trades share the 1% daily stop and 10% halt with the agent; a
     bad trade of yours can stop the agent for the day; one position per ETF between you.
   - *Second Alpaca paper account* (my suggestion): your trades and the agent's never block each
     other, each has its own 1% and 10% limits, the track records separate by construction, and
     overnight holds can't eat the agent's next-day limit. Cost: you add a second key pair to SSM and
     the desk shows two accounts. (Alpaca lets one login hold more than one paper account; I'll
     confirm before building.)
2. **Ceiling on your risk per trade.** Today the hard cap is $150 (`HARD_MAX_RISK_PER_TRADE_USD`).
   Keep $150 as your ceiling too, or set a different one for your trades only (a guardrail change you
   approve)?
3. **Overnight holds** need a guardrail change scoped to your trades (the agent stays flat by close).
   Approve it? If yes, cap the **gap risk**: size an overnight hold so that a gap of X% costs at most
   $Y (e.g. a 2% gap costs at most $300, UNG 6%), or no cap beyond your stop?
4. **Confirmation**: every trade ticket needs your **Place** tap, and risk-reducing commands (pause,
   sit out, flatten, tighten) go on one tap. OK, or do you want flatten-all to ask twice?
5. **Starting models and spend cap.** *Settled Dec 16 17:30Z: start with Opus, Sonnet and Haiku as
   below.* (Spend cap of $5/day on live-session chat still to confirm.) The picks: default Opus 5.5 (as today); `report_summary`
   on Haiku 5.5 (about a cent a report); `desk_chat` and `overnight_read` on Sonnet 5.5 (roughly
   $0.03-0.10 a message); critic and senior expert stay on Opus 5.5; $5/day cap on live-session
   chat. You can change any of these later on the Models page. OK, or different picks?
6. **Parallel for web research (first build, Nil Dec 16 17:31Z).** Built now; you sign up and add
   the key. Still to confirm: the daily cap and modes. Options: sign up on
   their Build plan (card on file, $5 free use a month) with Search `fast` for the chat and
   `advanced` for analyst reads, Extract when needed, deep research only when you ask, and a $2/day
   cap (my suggestion); or Search only, no Extract or deep research; or wait. You'd sign up and add
   the key yourself.
7. **Firefly AI (first build).** *Settled Dec 16 17:52Z: it is Fireworks AI.* Built as a generic
   OpenAI-compatible provider with Fireworks as the preset.
8. **Build order**: (a) analyst chat, (b) commands, (c) your trades with tickets and the separate
   record, (d) overnight. Each paper-tested and shown to you before the next. The report on demand
   needs no model and no new risk, so it can come first if you like.

## 6. Build plan (after sign-off; tests first, as with the decision loop)

| Phase | Builds | Main tests |
|---|---|---|
| A. Chat | `DeskChatFunction`, read tools, Chat panel, chat log, spend cap | tools return the decision-log rows; no write or order path exists; cap stops calls |
| B. Commands | `control/commands/`, sit-out, tighten, flatten-all, time limit, override kinds | gate refuses a loosening; sit-out blocks only agent entries in that ETF; replay without overrides |
| C. Your trades | per-trade risk, ticket from chat, `manual` excluded from facts/validator/Discipline, "Your trades" report section | facts.json has no manual trades; reconciler still matches every fill; risk sizing at $50/$100/$150 |
| R. Report now | request file, intraday report builder, desk button, GitHub Actions trigger, 5-min limit | report matches the decision log; one send per 5 min; works pre-market, intraday, after close |
| M. Models | `control/models.json`, provider adapters (Anthropic, OpenAI, OpenAI-compatible with a Fireworks preset), per-role keys, Models page, cost per role | role override used; bad answer falls back to default; no role gains a write or order path |
| W. Web research | four tools on Parallel Search, Extract and Task; research log tied to chat, reads, tickets and reviews; "Sources used" in reports; daily cap; Settings controls | live loop has no path to it; cap stops calls; answers carry sources; no use in backtests |
| S. Settings | desk Settings tab over models, providers, key status, research, caps; override log | key values never returned; change logged; AI roles cannot write the files |
| D. Overnight | (only with Decision 3) GTC stop for held trades, 15:30 / 08:00 reads, no-answer = close | agent trades still flat at 15:55; unanswered card closes; gap-risk sizing |

Each phase: branch, tests, your yes, deploy from GitHub Actions after the close, sip kept.
