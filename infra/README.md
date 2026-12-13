# AWS infrastructure

`template.yaml` is an AWS SAM template for us-east-2. It creates:

- a private, versioned, encrypted S3 bucket for the runner's state
- `TickFunction`: every minute 09:00–15:59 ET on weekdays, one at a time
- `EndOfDayFunction`: 16:10 ET, writes bars, trades and the journal to the GitHub repo
- `ReviewFunction` (only with `ReviewMode=api`): 16:30 ET, review plus emailed report

Secrets it expects (you create them; see `docs/SETUP.md`): `trading-agent/alpaca`,
`trading-agent/github`, and for the API version `trading-agent/anthropic`.

Cost: a few dollars a month for Lambda, S3 and Scheduler; the Claude API is billed separately
in the API version. Market holidays are skipped by the code (it asks Alpaca's clock).
