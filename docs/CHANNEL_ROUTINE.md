# In-channel review (subscription version)

The trading itself always runs on AWS. In this version the nightly review runs in Nil's
Duet channel as a scheduled routine, so no Claude API key is needed.

Suggested schedule: weekdays 16:45 ET (15:45 Chicago), after the AWS end-of-day job.

Routine instructions (to paste when the routine is created):

> Nightly review for the trading agent. Work in the private GitHub repo
> nilubhatt/trading-agent.
> 1. Pull the latest main. If `data/trades/<today>.json` does not exist (holiday or no
>    session), stop and say so.
> 2. Run `python -m trading_agent review prepare --day <today>` and read
>    `review/inbox/<today>/packet.md` in full.
> 3. Write `review/inbox/<today>/proposal.json` following the schema and rules in the
>    packet: at most one parameter change, inside its range, or no change. Do not edit any
>    other file by hand: no code, no `config/params.json`, no guardrails.
> 4. Run `python -m trading_agent review run --reviewer channel --day <today>`. It
>    backtests the change and applies it only if it wins on both halves of the window.
> 5. Run `python -m trading_agent report --day <today>`, commit and push everything.
> 6. Email Nil the report text from `reports/<today>.md` to his Gmail, subject as in the
>    file. This goes only to him.
