# Setup: keys, accounts and deploying to AWS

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

## Signing settings by hand

The review signs changes it has validated. A person signs anything else, for example turning on
a new strategy:

```
trading-agent sign-params --s3 --who nil --approve groups.equity_index.strategies.<name>
```

## Stopping it

- Pause: in the EventBridge Scheduler console, disable the schedules (or `sam delete`; the bucket
  is kept).
- The 10% drawdown halt can only be cleared by a person:
  `trading-agent reset-halt --s3 --who <name> --equity <value> --confirm I-UNDERSTAND`.
