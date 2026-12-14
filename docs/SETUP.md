# Setup: keys, accounts and deploying to AWS

For the short, copy-paste version (fresh install, daily controls from any browser,
troubleshooting), see [INSTALL.md](../INSTALL.md). This page has the longer background.

You add every key yourself. Never paste a key into a chat, an email, a file in this repo or a
commit. On AWS, keys live only in **SSM Parameter Store as SecureString** (free; no Secrets
Manager). For local runs, in your own shell.

Region: **us-east-2**, same as the family calendar app. The template, the Lambdas and the
`sign-params` command all assume us-east-2. Do AWS console steps signed in in your **Windows**
Chrome.

## 1. The SSM parameters (all SecureString, us-east-2)

| Parameter name | What it holds | Who reads it |
|---|---|---|
| `/trading-app/apeca-key` | Alpaca **paper** API key id | Tick and EndOfDay Lambdas |
| `/trading-app/apeca-secret` | Alpaca **paper** API secret | Tick and EndOfDay Lambdas |
| `/trading-app/params-signing-key` | random key that signs approved settings | Tick, EndOfDay, Validate Lambdas, and you (`sign-params`) |
| `/trading-app/anthropic-key` | Claude API key (**API version only**) | Review Lambda only |
| `/trading-app/tv-webhook-secret` | passphrase your TradingView alerts carry (optional) | TradingView webhook Lambda only |

The two Alpaca ones already exist (you created them on Dec 13). The names are the template's
defaults, so you don't type them at deploy. If any of yours has a different name, give it at
deploy time (`AlpacaKeyIdParam`, `AlpacaSecretKeyParam`, `SigningKeyParam`, `AnthropicKeyParam`).

Create the signing key once (any long random string; you never need to see it again):

```
aws ssm put-parameter --region us-east-2 --type SecureString \
  --name /trading-app/params-signing-key --value "$(openssl rand -hex 32)"
```

For the API version, the Claude API key must be a SecureString in us-east-2. If it is already
stored under another name, pass that name as `AnthropicKeyParam` at deploy. If it is in Secrets
Manager or another region, add it as a parameter:

```
aws ssm put-parameter --region us-east-2 --type SecureString --name /trading-app/anthropic-key --value '<paste in your own terminal>'
```

Each Lambda can read only the parameters in its row above (IAM policy per function), so the
review agents never hold Alpaca keys and the trading functions never hold the Claude key.

The code only ever talks to `paper-api.alpaca.markets` and refuses anything else.

Market data comes from Alpaca's **SIP** feed (all US exchanges), which needs the Algo Trader Plus
data plan. On the free plan, deploy with `--parameter-overrides DataFeed=iex` to use the IEX-only
feed. The feed is a deploy setting, not part of the signed settings, so changing it needs no re-sign.

## 2. GitHub: no token needed

AWS never pulls from or pushes to GitHub, and no GitHub token is stored anywhere.

- `sam deploy` packages the code on your computer and uploads it to AWS.
- The Lambdas read and write their files under `repo/` in the private S3 bucket.
- A GitHub Actions workflow (`.github/workflows/sync.yml`) copies files between that folder and
  this repo. GitHub hands it a short-lived OIDC token, and AWS lets **only the `main` branch of
  `nilubhatt/trading-agent`** use the `SyncRole` that the template creates. That role can read
  and write `repo/` in the bucket and nothing else (no delete, no trading state, no keys).

After the first deploy, add **one repo variable** (not a secret): GitHub > the repo > Settings >
Secrets and variables > Actions > **Variables** > New variable:

- Name: `AWS_SYNC_ROLE_ARN`
- Value: the `SyncRoleArn` output that `sam deploy` prints
  (looks like `arn:aws:iam::<account>:role/trading-agent-SyncRole-...`)

When the sync runs (UTC times; they cover both EST and EDT):

| When | What |
|---|---|
| After the close, 20:30 and 21:30 UTC weekdays | brings the day's data, journal and review packet into the repo |
| Overnight, 03:15 UTC Tue–Sat | brings the validator's results, the report and any newly signed settings |
| Before the open, 12:30 UTC weekdays | sends your knowledge-base edits to AWS for the day |
| On demand | the channel review routine runs it before and after the review |

If your account already has a GitHub OIDC provider (`token.actions.githubusercontent.com`), for
example from another project, pass its ARN as `ExistingGitHubOidcProviderArn` at deploy. An
account can hold only one.

## 3. Only for the API version: email

In Amazon SES (us-east-2), verify the address the report should go to, and give it as `ReportTo`
at deploy. In the channel version the report is emailed from the Duet channel instead.

## 4. Deploy

From a checkout of this repo, with the AWS CLI and SAM CLI installed and signed in:

```
sam build -t infra/template.yaml
sam deploy --guided --stack-name trading-agent --region us-east-2
```

Answer `ReviewMode` with `channel` (review in Duet) or `api` (review on AWS). Switch later by
re-running `sam deploy` with the other value; nothing else changes.

## 5. First run, once

1. Add the `AWS_SYNC_ROLE_ARN` variable (section 2).
2. GitHub > Actions > **sync with AWS** > Run workflow, with **seed** ticked. This copies the
   knowledge base, changelog and lessons into the bucket.
3. Sign the starting settings, so the runner trades them (it refuses unsigned settings and
   falls back to the built-in defaults with an alert):

   If the run fails with "Not authorized to perform sts:AssumeRoleWithWebIdentity", GitHub is
   naming the repo in a form the role doesn't list. AWS CloudTrail (event AssumeRoleWithWebIdentity)
   shows the name it sent; set the stack parameter `GitHubRepoWithIds` to the part between
   `repo:` and `:ref:` and redeploy. For this repo it is `nilubhatt@5972273/trading-agent@1494581691`.

   ```
   pip install -e '.[aws]'
   trading-agent sign-params --s3 --who nil --params config/params.json
   ```

   This uses your own AWS sign-in to read the signing key and writes the signed settings to the
   bucket. Nothing is stored on your computer.

## 6. Check it is alive

- CloudWatch Logs for `TickFunction` shows a line every minute during market hours.
- After the evening sync, the repo has `knowledge-base/journal/<day>.md`, `data/trades/<day>.json`
  and `review/inbox/<day>/packet.md`, and later `reports/<day>.md`.

## SEC contact for the research downloads (optional)

SEC asks every script to name a contact email in its requests, and refuses insider-filing downloads
without one. In GitHub open the repository, then Settings > Secrets and variables > Actions >
New repository secret. Name: `SEC_USER_AGENT`. Value: `trading-agent research` followed by a space
and your email. GitHub hides secrets in run logs; the research job sends it only to sec.gov.

## Trading desk (web app)

The live dashboard and order ticket. Setup (a free Google sign-in client, two SSM parameters, and
turning desk entries on) is in [DESK.md](DESK.md).

## TradingView alerts (optional)

TradingView alerts can send trades in through a webhook. They follow the same rules as the coded
strategies: only our 8 ETFs, sized by the engine for each ETF's risk budget (any quantity in the
alert is ignored), checked by the risk gate and the guardrails, managed with the same breakeven
and trailing stop, and flat by the close. Every alert is recorded, accepted or not, in
`signals/tradingview/<day>/` and in the day's journal and report.

1. Create the passphrase (a long random string; you will paste it into each alert):

   ```
   aws ssm put-parameter --region us-east-2 --type SecureString \
     --name /trading-app/tv-webhook-secret --value "$(openssl rand -hex 24)"
   aws ssm get-parameter --region us-east-2 --with-decryption \
     --name /trading-app/tv-webhook-secret --query Parameter.Value --output text
   ```

   The second command shows it in your own terminal so you can copy it into TradingView.

2. After deploy, `sam deploy` prints **TradingViewWebhookUrl** (it ends in `/tradingview`).
   The address exists only once the stack is deployed.

3. Turn alerts on for the groups you want (off everywhere by default, and only a person can turn
   them on; the nightly review cannot):

   ```
   trading-agent sign-params --s3 --who nil --enable groups.equity_index.strategies.tradingview
   ```

   Use `sectors` or `commodities` for the other groups, or `symbols.SPY.strategies.tradingview`
   for a single ETF. `--disable` turns it off again.

4. In TradingView, create the alert. On the **Notifications** tab tick **Webhook URL** and paste
   the TradingViewWebhookUrl. In **Message**, paste exactly (your passphrase in place of the
   placeholder):

   ```json
   {"passphrase": "PASTE-YOUR-PASSPHRASE", "symbol": "{{ticker}}", "action": "buy", "id": "{{timenow}}", "note": "my setup name"}
   ```

   - `action`: `buy` opens a long, `sell` opens a short, `exit` closes the position that
     TradingView alerts opened (it never closes a coded strategy's trade).
   - For a strategy alert you can use `"action": "{{strategy.order.action}}"`, but `sell` then
     means "open a short". Use a separate alert with `exit` to close.
   - `stop` (optional): an initial stop price, for example `"stop": {{plot_0}}` or a number.
     Without it the stop is 1.5 ATR from the price (the review may tune this).
   - `id` stops repeats; `note` (up to 200 characters) shows in the journal.

What happens to an alert: the webhook checks it comes from TradingView's sending addresses and
carries the passphrase, then queues it. Within a minute the runner hands it to the engine and
the risk gate. It is dropped if it is more than 3 minutes old by then, if it arrives outside
09:30–16:00 ET, if alerts are not turned on for that ETF, if a position is already open on that
ETF, or if any limit would be broken. TradingView needs a paid plan for webhooks and two-factor
sign-in on your TradingView account.

## Signing settings by hand

The review signs changes it has validated. A person signs anything else, for example turning on
a new strategy:

```
trading-agent sign-params --s3 --who nil --approve groups.equity_index.strategies.<name>
```

## Stopping it

- Pause new trades for a while (logged as an override and shown in the evening email):
  `trading-agent pause --s3 --who nil --reason "..."`, then `trading-agent resume --s3 --who nil`.
  Open trades keep their stops and still close by the end of the day.
- Something done by hand in Alpaca: log it with
  `trading-agent override manual-close --s3 --who nil --symbol XLE --note "..."`.
- Stop everything: in the EventBridge Scheduler console, disable the schedules (or `sam delete`;
  the bucket is kept).
- The 10% drawdown halt can only be cleared by a person:
  `trading-agent reset-halt --s3 --who <name> --equity <value> --confirm I-UNDERSTAND`.
