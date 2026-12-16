# In-channel review (subscription version)

The trading always runs on AWS. In this version the three review agents run in Nil's Duet
channel as a scheduled routine, so no Claude API key is needed. The validator still runs on AWS
as plain code, and it starts by itself when the critic's file reaches the bucket.

The routine needs the GitHub repo connected and the `AWS_SYNC_ROLE_ARN` variable set (SETUP.md).

## Routine A: review agents, weekdays 16:35 ET (15:35 Chicago)

> Nightly review agents for the trading agent, in the private repo nilubhatt/trading-agent.
> 1. Start the sync and wait for it to finish:
>    `gh api -X POST repos/nilubhatt/trading-agent/actions/workflows/sync.yml/dispatches -f ref=main`,
>    then check `gh api repos/nilubhatt/trading-agent/actions/workflows/sync.yml/runs?per_page=1`
>    until the run's status is completed.
> 2. Pull main. If `review/inbox/<today>/packet.md` is missing (holiday, or the end-of-day job
>    did not run), stop and say so.
> 3. Run the four roles as **four separate subagents**, in order, each given only its own input:
>    - Learning expert: give it the output of `python -m trading_agent review prompt --role learner --day <today>`
>      (the reconciliation report only). Save its JSON answer as `review/inbox/<today>/learning.json`, then run
>      `python -m trading_agent review check --role learner --day <today> --who "channel learner"`.
>      If it fails, skip it and carry on; the strategy review doesn't depend on it.
>    - Analyst: give it the output of `python -m trading_agent review prompt --role analyst --day <today>`.
>      Save its JSON answer as `review/inbox/<today>/analysis.json`, then run
>      `python -m trading_agent review check --role analyst --day <today> --who "channel analyst"`.
>    - Strategist: same with `--role strategist` (the prompt now includes the analyst's notes),
>      saved as `proposals.json`.
>    - Critic: same with `--role critic` (the prompt includes the proposals and not the analyst's
>      notes), saved as `critiques.json`.
>    If a check fails, give that subagent the error once and ask again; if it fails again, save
>    `{"critiques": []}` for the critic (which rejects everything) and carry on.
> 4. Commit only the three files and the audit records the checks wrote, push, and start the sync
>    again (step 1). Do not edit any other file: no code, no settings, no guardrails, no strategy.
> 5. Reply with one line: how many proposals, and that the validator runs on AWS.

## Routine B: report, weekdays 17:30 ET (16:30 Chicago)

> Daily trading report. Start the sync and wait (as above), pull main. If
> `reports/<today>.md` exists, email its text to Nil's Gmail with the subject in its first line.
> If not, say the report isn't ready. Send it only to Nil.

The validator runs between the two routines; its fallback at 20:00 ET catches a day the critic's
file arrived late. If Routine B runs before the validator finishes, the overnight sync brings the
report and Routine B can be re-run.
