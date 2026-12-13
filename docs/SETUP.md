# Setup: keys, accounts and deploying to AWS

You add every key yourself. Never paste a key into a chat, an email, a file in this repo or
a commit. Keys live only in AWS Secrets Manager (for AWS) or your own shell (for local runs).

Region: `us-east-2`, same as the family calendar app. Do all AWS steps signed in to the AWS
console in your **Windows** Chrome.

## 1. Alpaca paper account and keys

1. Sign up or sign in at alpaca.markets and switch to the **Paper** account (top-left
   account switcher). Set the paper balance to $100,000 if it is different.
2. On the paper dashboard, generate API keys. You will see a Key ID and a Secret Key once.
3. In AWS Secrets Manager (us-east-2), choose *Store a new secret* > *Other type of secret*,
   add two key/value rows:
   - `ALPACA_KEY_ID` = your paper Key ID
   - `ALPACA_SECRET_KEY` = your paper Secret Key

   Name the secret exactly `trading-agent/alpaca`.

The code only ever talks to `paper-api.alpaca.markets` and refuses anything else.

## 2. GitHub token (lets AWS write the journal and read the params)

1. GitHub > Settings > Developer settings > Fine-grained tokens > Generate new token.
2. Repository access: *Only select repositories* > `trading-agent`.
3. Permissions: *Contents: Read and write*. Nothing else.
4. Store it in Secrets Manager as secret `trading-agent/github` with one row:
   `GITHUB_TOKEN` = the token.

## 3. Only for the AWS-review version: Claude API key

1. Create a key in the Claude Console (console.anthropic.com > API keys).
2. Store it as secret `trading-agent/anthropic` with one row: `ANTHROPIC_API_KEY` = the key.
3. In Amazon SES (us-east-2) verify the email address the report should go to.

Skip this step for the in-channel version; the review then runs in the Duet channel on your
subscription.

## 4. Deploy

From a checkout of this repo, with the AWS CLI and SAM CLI installed and signed in:

```
sam build -t infra/template.yaml
sam deploy --guided --stack-name trading-agent --region us-east-2
```

Answer `ReviewMode` with `channel` (review in Duet) or `api` (review on AWS). For `api`, set
`ReportTo` to the verified address. Switch later by re-running `sam deploy` with the other
value; nothing else changes.

## 5. Check it is alive

- CloudWatch Logs for `TickFunction` shows a line every minute during market hours.
- After 16:10 ET, the repo gets `knowledge-base/journal/<day>.md` and `data/bars/1min/<day>.csv`.

## Stopping it

- Pause: in the EventBridge Scheduler console, disable the schedules (or `sam delete`).
- The 10% drawdown halt can only be cleared by a person: `trading-agent reset-halt --s3 --who <name> --equity <value> --confirm I-UNDERSTAND`.
