# Install and run the trading agent from anywhere

This is the one page to keep open. It covers a fresh install, running the agent day to day from
any browser (a laptop, a borrowed PC or your phone), where the secrets live, and what to do when
something goes wrong. Every command is meant to be copied and pasted as is.

The agent trades **Alpaca paper only** (it refuses any other Alpaca address). Region is always
**us-east-2**.

## What runs where

| Piece | Where | What it does |
|---|---|---|
| Stack `trading-agent` | AWS us-east-2 (SAM) | Six Lambdas: Premarket (04:00, 08:00, 09:15 ET morning market bias; never trades), Tick (every minute in market hours), EndOfDay (16:10 ET), Review (16:30 ET), Validate (20:00 ET fallback), TradingView webhook |
| State bucket `trading-agent-<account>-state` | S3 | Everything the Lambdas read and write, under `repo/`; trading state in `state/runner.pkl` |
| Schedules | EventBridge **Scheduler** | Starts the five timed Lambdas (they do not show under EventBridge "Rules") |
| GitHub repo `nilubhatt/trading-agent` (private) | GitHub | The code and the knowledge base. A GitHub Action copies files between the repo and the bucket; no GitHub token is stored anywhere |
| Evening report | Email via Amazon SES | Sent to the address given as `ReportTo` at deploy |

For the current account the bucket is `trading-agent-489642051562-state`.

## Where the secrets live (names only)

All are **SSM Parameter Store, SecureString, us-east-2**. Nobody ever pastes a key into a chat,
an email, the repo or a commit. You add them yourself, in your own terminal or CloudShell.

| Parameter | What it holds |
|---|---|
| `/trading-app/apeca-key` | Alpaca paper API key id |
| `/trading-app/apeca-secret` | Alpaca paper API secret |
| `/family-calendar/anthropic-api-key` | Claude API key (nightly review on AWS) |
| `/trading-app/params-signing-key` | random key that signs approved settings |
| `/trading-app/tv-webhook-secret` | TradingView passphrase (only once you turn alerts on) |
| `/trading-app/eia-api-key` | Optional free EIA API key for natural gas storage numbers; skipped if absent |

The only GitHub setting is one repo **variable** (not a secret): `AWS_SYNC_ROLE_ARN`.

## The two tools you need, from any browser

1. **AWS CloudShell**: sign in at https://console.aws.amazon.com, switch the region (top right)
   to **US East (Ohio) us-east-2**, then click the `>_` icon in the top bar. It is a free Linux
   terminal that already has the AWS CLI, Python, git and SAM. Your files in its home folder
   are kept between visits (they are removed after 120 days without use).
2. **GitHub web**: https://github.com/nilubhatt/trading-agent. Actions, reports, the journal
   and the knowledge base can all be read and run from here, including the GitHub phone app.

On a phone, CloudShell works in the browser but is cramped; use "Desktop site" in the browser
menu. Everything under "Check how it's doing" can be read from GitHub alone.

## Get the code into CloudShell (once per CloudShell)

The commands below expect the code in `~/ta`. If `ls ~/ta` shows the files, skip this.

1. On GitHub, open the repo, click **Code** > **Download ZIP**.
2. In CloudShell, click **Actions** > **Upload file** and pick the ZIP.
3. Run:

   ```
   cd ~ && rm -rf ta trading-agent-main && unzip -q trading-agent-main.zip && mv trading-agent-main ta && rm trading-agent-main.zip && ls ta
   ```

Do this again whenever the code on GitHub has changed and you want to redeploy it.

Every `trading_agent` command below starts with `cd ~/ta && PYTHONPATH=src python3 -m trading_agent`.
It finds the bucket by itself from your AWS sign-in. To save typing, run this once per session:

```
alias ta='cd ~/ta && PYTHONPATH=src python3 -m trading_agent'
```

Then `ta pause ...` works in place of the long form. The commands below use the long form.

## Fresh install (new AWS account or from scratch)

Do these in order. Steps marked *you* need your own sign-in or click.

1. *You*: in Alpaca, open the **paper** account and create API keys. Add them in CloudShell
   (paste the values in your own CloudShell, never anywhere else):

   ```
   aws ssm put-parameter --region us-east-2 --type SecureString --name /trading-app/apeca-key --value 'PASTE-KEY-ID'
   aws ssm put-parameter --region us-east-2 --type SecureString --name /trading-app/apeca-secret --value 'PASTE-SECRET'
   ```

2. Create the signing key (you never need to see it):

   ```
   aws ssm put-parameter --region us-east-2 --type SecureString --name /trading-app/params-signing-key --value "$(openssl rand -hex 32)"
   ```

3. *You*: make sure the Claude API key is in SSM. If it isn't already at
   `/family-calendar/anthropic-api-key`, add it under any name and use that name in step 5.

4. *You*: verify the report email in SES:

   ```
   aws ses verify-email-identity --region us-east-2 --email-address nilquest@gmail.com
   ```

   Then click the link AWS emails you. Check it with
   `aws ses get-identity-verification-attributes --region us-east-2 --identities nilquest@gmail.com`
   (it should say `Success`).

5. Get the code into CloudShell (section above), then deploy:

   ```
   cd ~/ta && sam build -t infra/template.yaml && sam deploy --stack-name trading-agent --region us-east-2 --resolve-s3 --capabilities CAPABILITY_IAM CAPABILITY_NAMED_IAM --no-confirm-changeset --no-fail-on-empty-changeset --parameter-overrides ReviewMode=api ReportTo=nilquest@gmail.com AnthropicKeyParam=/family-calendar/anthropic-api-key DataFeed=sip
   ```

   - `DataFeed=sip` needs Alpaca's Algo Trader Plus data plan. On the free plan use `DataFeed=iex`.
   - If the account already has a GitHub OIDC provider from another project, add
     `ExistingGitHubOidcProviderArn=arn:aws:iam::<account>:oidc-provider/token.actions.githubusercontent.com`.
   - The deploy prints the outputs at the end. Keep `SyncRoleArn` and `TradingViewWebhookUrl`.

6. *You*: on GitHub, repo **Settings** > **Secrets and variables** > **Actions** > **Variables**
   tab > **New repository variable**. Name `AWS_SYNC_ROLE_ARN`, value the `SyncRoleArn` output.

7. *You*: on GitHub, **Actions** > **sync with AWS** > **Run workflow**, tick **seed**, run it.
   It copies the knowledge base into the bucket. If it fails with "Not authorized to perform
   sts:AssumeRoleWithWebIdentity", see Troubleshooting.

8. *You*: sign the starting settings. Only a person may do this; the agent never does:

   ```
   cd ~/ta && PYTHONPATH=src python3 -m trading_agent sign-params --s3 --who nil --params config/params.json
   ```

   **Signing later, from CloudShell, with no GitHub access (Dec 16):** the evening sync copies the
   code to the bucket, so CloudShell can fetch it. Don't pass `--params`, so it starts from the
   settings that are signed now:

   ```
   rm -rf ~/ta/src && aws s3 sync s3://trading-agent-489642051562-state/repo/src ~/ta/src --exclude "*__pycache__*"
   python3 -c "import boto3" 2>/dev/null || pip3 install --user boto3
   cd ~/ta && PYTHONPATH=src python3 -m trading_agent sign-params --s3 --bucket trading-agent-489642051562-state --who nil --enable <path> --disable <path>
   ```

9. Check it is armed (section "Is it armed?" below).

## Check how it's doing

**From GitHub only (works on a phone).** After each evening sync (about 20:30 and 21:30 UTC):

- `reports/<day>.md`: the evening report (the same one that is emailed).
- `knowledge-base/journal/<day>.md`: every trade of the day with reasons.
- `data/trades/<day>.json`: the raw trades.
- `review/inbox/<day>/`: what the nightly review looked at and proposed.
- `knowledge-base/changelog.md` and `knowledge-base/lessons.md`: what changed and why.

**Live, from CloudShell.**

Is anything happening right now (Tick logs, last hour):

```
aws logs tail /aws/lambda/$(aws lambda list-functions --region us-east-2 --query "Functions[?contains(FunctionName,'TickFunction')].FunctionName" --output text) --region us-east-2 --since 1h
```

Replace `TickFunction` with `EndOfDayFunction`, `ReviewFunction`, `ValidateFunction` or
`TradingViewWebhookFunction` to read the others.

Today's files in the bucket:

```
B=trading-agent-489642051562-state; D=$(TZ=America/New_York date +%F); aws s3 ls s3://$B/repo/ --recursive | grep $D
```

Read today's report or journal once they exist:

```
aws s3 cp s3://$B/repo/reports/$D.md - ; aws s3 cp s3://$B/repo/knowledge-base/journal/$D.md -
```

Today's discipline check (overrides, revenge sizing, overtrading and the rest):

```
cd ~/ta && PYTHONPATH=src python3 -m trading_agent discipline --s3 --day $(TZ=America/New_York date +%F)
```

Positions and orders are also visible on the Alpaca paper dashboard at https://app.alpaca.markets
(switch to the Paper account).

## Is it armed?

```
aws scheduler list-schedules --region us-east-2 --query "Schedules[?contains(Target.Arn,'trading-agent')].[Name,State]" --output table
B=trading-agent-489642051562-state; aws s3 cp s3://$B/repo/config/params.sig - ; echo
aws lambda get-function-configuration --region us-east-2 --function-name $(aws lambda list-functions --region us-east-2 --query "Functions[?contains(FunctionName,'TickFunction')].FunctionName" --output text) --query Environment.Variables.ALPACA_DATA_FEED
```

You want four schedules `ENABLED`, a signature with `"signed_by": "human:nil"` (or a later one
signed by the review), and `"sip"`.

## Morning market bias

Read today's note:

```
aws s3 cp s3://trading-agent-489642051562-state/repo/knowledge-base/premarket/$(TZ=America/New_York date +%F).md -
```

Run it by hand (for example after a redeploy): `aws lambda invoke --region us-east-2 --function-name $(aws cloudformation describe-stack-resource --region us-east-2 --stack-name trading-agent --logical-resource-id PremarketFunction --query StackResourceDetail.PhysicalResourceId --output text) /dev/stdout`

Optional gas storage numbers: register for a free key at the EIA open-data site, then store it
yourself: `aws ssm put-parameter --region us-east-2 --name /trading-app/eia-api-key --type SecureString --value '<your key>'`.

## Rule table, decision log and past-data test

- **Rule table:** `config/rulebook.json` (+ `.sig`). Missing means "trade as the settings allow",
  which is how it starts. To change it you sign it, like the settings:
  ```
  cd ~/ta && PYTHONPATH=src python3 -m trading_agent sign-rulebook --s3 --who nil --rulebook config/rulebook.json
  ```
  A new row should start with `"status": "shadow"`. Never sign a row live that hasn't passed its shadow run.
- **Decision log:** `decisions/<day>.jsonl` in the bucket (every bar, every ETF), summary in
  `data/decision-log/<day>.json` (synced to GitHub). The evening report shows the replay check.
- **Past-data test:** the HistoryFunction runs every 20 minutes from midnight to 6:40 AM ET. It loads
  Alpaca history since 2016 into `history/5min/` in the bucket (resumes where it stopped), then
  writes `knowledge-base/test-results/latest.md` once per day. The next sync copies it to GitHub.
  Run it now from CloudShell:
  ```
  aws lambda invoke --function-name $(aws lambda list-functions --query "Functions[?contains(FunctionName,'HistoryFunction')].FunctionName" --output text) --cli-read-timeout 900 /tmp/out.json && cat /tmp/out.json
  ```

## Day-to-day controls

**Pause new trades** (open trades keep their stops and still close by the end of the day):

```
cd ~/ta && PYTHONPATH=src python3 -m trading_agent pause --s3 --who nil --reason "travelling"
```

**Resume:**

```
cd ~/ta && PYTHONPATH=src python3 -m trading_agent resume --s3 --who nil
```

**Clear the 10% drawdown halt** (a person only; give today's account equity from Alpaca):

```
cd ~/ta && PYTHONPATH=src python3 -m trading_agent reset-halt --s3 --who nil --equity 100000 --confirm I-UNDERSTAND
```

The 1% daily stop clears by itself the next trading day.

**Log something you did by hand in Alpaca** (so the review knows):

```
cd ~/ta && PYTHONPATH=src python3 -m trading_agent override manual-close --s3 --who nil --symbol XLE --note "closed early before CPI"
```

Use `manual-trade` for a trade you placed, or `note` for anything else.

**Re-sign the settings** (after you change `config/params.json`, or to restore a signature):

```
cd ~/ta && PYTHONPATH=src python3 -m trading_agent sign-params --s3 --who nil --params config/params.json
```

**Turn a strategy on or off** for a group (`equity_index`, `sectors` or `commodities`):

```
cd ~/ta && PYTHONPATH=src python3 -m trading_agent sign-params --s3 --who nil --enable groups.equity_index.strategies.<name>
cd ~/ta && PYTHONPATH=src python3 -m trading_agent sign-params --s3 --who nil --disable groups.equity_index.strategies.<name>
```

**Stop everything** (all four schedules off):

```
for s in $(aws scheduler list-schedules --region us-east-2 --query "Schedules[?contains(Target.Arn,'trading-agent')].Name" --output text); do aws scheduler get-schedule --region us-east-2 --name $s > /tmp/s.json; aws scheduler update-schedule --region us-east-2 --name $s --state DISABLED --schedule-expression "$(jq -r .ScheduleExpression /tmp/s.json)" --schedule-expression-timezone "$(jq -r .ScheduleExpressionTimezone /tmp/s.json)" --flexible-time-window "$(jq -c .FlexibleTimeWindow /tmp/s.json)" --target "$(jq -c .Target /tmp/s.json)"; done
```

Redeploying (below) turns them all back on. You can also switch them off one by one in the
console: EventBridge > Scheduler > Schedules.

## Deploy from your phone (GitHub Actions)

Once the one-time setup below is done, a redeploy is a tap in the GitHub app and needs no laptop,
no AWS sign-in and no CloudShell. It deploys whatever is on `main`, runs the tests first (no
deploy if any fail), keeps the stack's settings, always uses the full SIP data feed, and checks
the result. Nothing deploys on its own when code is pushed; only your tap starts it.

### Each deploy (about 5 to 10 minutes, all on GitHub)

1. GitHub app > **trading-agent** > **Actions** > **deploy to AWS** > **Run workflow** > **Run**.
2. Wait for the green tick. The run's summary says which commit went live; the last step lists
   each function and its data feed and the stack's schedules.
3. No re-sign. Settings only need signing again when `config/params.json` itself changes.

A red cross means nothing changed in AWS, or CloudFormation rolled back to the last good
version. Open the failed step to see why.

### One-time setup (about 2 minutes, works from a phone)

This makes two narrow AWS roles from `infra/deploy-access.yaml`, in a small stack of their own
called `trading-agent-deploy-access`:

- `trading-agent-deploy-github`: only this repo's `main` branch can use it, and only to run
  CloudFormation on the `trading-agent` stack and upload code to `deploy-artifacts/` in the
  state bucket.
- `trading-agent-deploy-cfn`: used only by CloudFormation, and only for that stack's own
  functions, schedules, roles and bucket settings.

Neither can read Parameter Store (the signing key, the Alpaca and Claude keys) or write the
signed settings, so signing stays yours alone.

1. GitHub app > **Actions** > **sync with AWS** > **Run workflow** > **Run**, and wait for the
   green tick. This puts `infra/deploy-access.yaml` in the state bucket where AWS can read it.
2. On your phone, sign in to the AWS console in the browser, then open this link (it is for your
   account, 489642051562, in us-east-2):

   https://us-east-2.console.aws.amazon.com/cloudformation/home?region=us-east-2#/stacks/quickcreate?templateURL=https%3A%2F%2Ftrading-agent-489642051562-state.s3.us-east-2.amazonaws.com%2Frepo%2Finfra%2Fdeploy-access.yaml&stackName=trading-agent-deploy-access

3. Scroll to the bottom, tick **I acknowledge that AWS CloudFormation might create IAM resources
   with custom names**, and tap **Create stack**. Wait for `CREATE_COMPLETE` (under a minute).
4. Run **deploy to AWS** as above. Nothing else to set: the workflow works out the role from the
   `AWS_SYNC_ROLE_ARN` variable you already have.

If the link says it can't read the template, use CloudShell instead (one command, copy it from
this page):

```bash
aws s3 cp s3://trading-agent-489642051562-state/repo/infra/deploy-access.yaml /tmp/da.yaml && aws cloudformation deploy --template-file /tmp/da.yaml --stack-name trading-agent-deploy-access --capabilities CAPABILITY_NAMED_IAM --region us-east-2
```

For a different AWS account, swap `489642051562` for that account's number in both.

### Updating the one-time setup (only when `infra/deploy-access.yaml` changes)

The create link works once; after that, update the stack you already have. From a phone:

1. GitHub app > **Actions** > **sync with AWS** > **Run workflow** > **Run**, and wait for the
   green tick (this puts the new `infra/deploy-access.yaml` in the state bucket).
2. AWS console > **CloudFormation** > **Stacks** > **trading-agent-deploy-access** > **Update**
   (choose **Make a direct update** if asked).
3. Pick **Replace existing template** > **Amazon S3 URL**, and paste:

   ```
   https://trading-agent-489642051562-state.s3.us-east-2.amazonaws.com/repo/infra/deploy-access.yaml
   ```

4. Tap **Next** through the pages, tick **I acknowledge that AWS CloudFormation might create IAM
   resources with custom names**, then **Submit**. Wait for `UPDATE_COMPLETE` (under a minute).
5. Run **deploy to AWS** again.

The CloudShell command above does the same thing in one line, for a stack that already exists too.

Worth knowing:

- After the first phone deploy, the `trading-agent` stack remembers to use
  `trading-agent-deploy-cfn`, including for CloudShell deploys. If you later add a new kind of
  AWS resource to `infra/template.yaml`, add its permissions to `infra/deploy-access.yaml` and
  update that stack first (the CloudShell command above does it).
- The roles stop anything outside the stack, but whoever can change `main` decides what the
  stack does. Keep the repo private and `main` yours.
- To turn phone deploys off: CloudFormation > `trading-agent-deploy-access` > **Delete**.

## Redeploy from CloudShell (after a code change)

1. Get the new code into CloudShell (Download ZIP, upload, unzip, as above).
2. Run the same deploy command as in the fresh install, step 5. Keep `DataFeed=sip`; leaving it
   out also gives `sip`, since that is the default.
3. A redeploy needs no re-sign. Settings only need signing again when `config/params.json`
   itself changes.

## Sync between GitHub and AWS

It runs on its own (UTC, weekdays): 20:30 and 21:30 after the close, 03:15 overnight
(Tue to Sat), and 12:30 before the open. To run it now: GitHub > **Actions** > **sync with AWS**
> **Run workflow**. Tick **seed** only for a fresh bucket; it re-copies the starting knowledge
base.

## TradingView alerts (off until you turn them on)

The webhook already exists: the `TradingViewWebhookUrl` output, ending in `/tradingview`. For the
current stack it is
`https://ggfttjcjp2b2vintefxfatetsy0btavs.lambda-url.us-east-2.on.aws/tradingview`.

1. Create the passphrase, then show it in your own CloudShell to copy into TradingView:

   ```
   aws ssm put-parameter --region us-east-2 --type SecureString --name /trading-app/tv-webhook-secret --value "$(openssl rand -hex 24)"
   aws ssm get-parameter --region us-east-2 --with-decryption --name /trading-app/tv-webhook-secret --query Parameter.Value --output text
   ```

2. Turn alerts on for a group (a person only):

   ```
   cd ~/ta && PYTHONPATH=src python3 -m trading_agent sign-params --s3 --who nil --enable groups.equity_index.strategies.tradingview
   ```

3. In TradingView, create the alert, tick **Webhook URL** on the Notifications tab, paste the URL,
   and put this in **Message** (your passphrase in place of the placeholder):

   ```json
   {"passphrase": "PASTE-YOUR-PASSPHRASE", "symbol": "{{ticker}}", "action": "buy", "id": "{{timenow}}", "note": "my setup name"}
   ```

   `action` is `buy` (open long), `sell` (open short) or `exit` (close what TradingView opened).
   Alerts go through the same risk gate and limits as everything else. Full details are in
   docs/SETUP.md under "TradingView alerts".

## Troubleshooting

**Sync fails with "Could not assume role with OIDC: Not authorized to perform
sts:AssumeRoleWithWebIdentity".** GitHub is naming the repo in a form the AWS role doesn't list.
For this repo GitHub sends an id-based name:
`repo:nilubhatt@5972273/trading-agent@1494581691:ref:refs/heads/main`, and the template already
accepts it. For a new repo or account, find the name it sent:

```
aws cloudtrail lookup-events --region us-east-2 --max-results 5 --lookup-attributes AttributeKey=EventName,AttributeValue=AssumeRoleWithWebIdentity --query "Events[].CloudTrailEvent" --output text | grep -o '"sub":"[^"]*"\|repo:[^"]*' | head -3
```

Take the part between `repo:` and `:ref:` and redeploy with
`GitHubRepoWithIds=<that part>` added to `--parameter-overrides`. Then rerun the sync. Also check
that the `AWS_SYNC_ROLE_ARN` variable matches the `SyncRoleArn` output exactly.

**The report says the settings are unsigned, or it fell back to the built-in defaults.** Sign
them again (Day-to-day controls > Re-sign).

**No evening email.** Check SES shows the address as `Success` (fresh install, step 4). New SES
accounts can only send to verified addresses, which is fine for one recipient.

**Tick logs show a data-feed or subscription error.** The Alpaca account doesn't have the SIP
plan. Either renew Algo Trader Plus or redeploy with `DataFeed=iex`.

**`ls ~/ta` shows nothing, or "No module named trading_agent".** CloudShell was reset or you
are in another region's CloudShell (each region has its own). Switch to us-east-2 and get the
code in again.

**`sam` says the stack is in UPDATE_ROLLBACK_FAILED or similar.** Open CloudFormation in
us-east-2, read the stack's Events tab for the first red line, fix that, and redeploy.

**Trading stopped for the rest of the day.** The 1% daily loss stop fired; it clears on its own
next trading day. If it says the 10% drawdown halt fired, only a person can clear it
(reset-halt above), and it is worth reading the journal first.

**Something else.** The Lambda logs (Check how it's doing > Live) usually name the problem. The
design is in docs/ARCHITECTURE.md and the longer setup notes are in docs/SETUP.md.

## Sign settings from your phone: not set up (Dec 16)

Nil's GitHub plan has no "Required reviewers" for private repos, so a phone sign button would
run without his approval. It was removed on Dec 16 and he signs from his laptop with
`sign-params` as before. Do NOT create the `trading-agent-sign-access` stack from
infra/sign-access.yaml unless the repo moves to a plan with Required reviewers and the
workflow is rebuilt behind that approval.
