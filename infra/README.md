# AWS infrastructure

`template.yaml` is an AWS SAM template for us-east-2. It creates:

- a private, versioned, encrypted S3 bucket `trading-agent-<account>-state` (kept if the stack is
  deleted): `state/` holds the live runner's state, `repo/` holds the files synced with GitHub
- `TickFunction`: every minute 09:00–15:59 ET on weekdays, one at a time
- `EndOfDayFunction`: 16:10 ET, writes bars, trades, the journal, the facts table and the packet
- `ReviewFunction` (only with `ReviewMode=api`): 16:30 ET, the three review agents
- `ValidateFunction`: starts when `critiques.json` lands under `repo/review/inbox/` (fallback
  20:00 ET); validator, signing, daily report (and SES email in api mode)
- `TradingViewWebhookFunction`: a public HTTPS address (Lambda function URL, output
  `TradingViewWebhookUrl`) that checks TradingView alerts and queues them; it holds only its
  passphrase and can write only to `repo/signals/tradingview/`
- a GitHub OIDC provider (unless you pass an existing one) and `SyncRole`, which only the main
  branch of the repo can use, limited to `repo/` in the bucket

Secrets (SSM SecureString, see `docs/SETUP.md`): `/trading-app/apeca-key`,
`/trading-app/apeca-secret`, `/trading-app/params-signing-key`, for the API version
`/trading-app/anthropic-key`, and for TradingView alerts `/trading-app/tv-webhook-secret`. Each function's IAM policy names only the parameters it reads.

Cost: a few dollars a month for Lambda, S3 and Scheduler; Parameter Store standard parameters are
free; the Claude API is billed separately in the API version. Market holidays are skipped by the
code (it asks Alpaca's clock).
