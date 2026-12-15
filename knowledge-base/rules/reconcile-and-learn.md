# Nightly review: reconcile first, then learn (Nil, Dec 15 2026)

Nil's words: "It should review all actions and reconcile.. then another Expert agent should read
the report create the learning loop.. separate responsibilities to avoid cross pollination or
hallucinations".

## Who does what
1. **Reconciler** (plain code, no AI), at the end of the day. Checks every order the system sent,
   changed, cancelled or closed (the action ledger, data/actions/<day>.json) and every recorded
   trade against Alpaca's own orders, fills, positions and equity. Writes facts only, numbered
   R1, R2, ...: review/reconcile/<day>.json and knowledge-base/reconciliation/<day>.md.
   Status is "clean" or "mismatch".
2. **Learning expert** (AI role "learner"). Reads ONLY the reconciliation report, past
   incidents and the lessons so far. Writes execution lessons and code fixes needed, each citing
   report ids. The validator drops anything citing an id that isn't in the report. It never
   proposes strategy changes.
3. **Strategy review** (analyst, strategist, critic, then the plain-code validator), as before.
   It sees only a one-line reconciliation status, never the details. If the records don't match
   Alpaca's, every strategy change is held that night.

Neither side writes the other's files. The discipline agent and the risk gate are unchanged.

## Rules
- Positions left open from an earlier session are unmanaged trades: reported by the reconciler,
  never counted as strategy results.
- An execution failure is never evidence for or against a strategy.
- Every outside action records its result, success or error.
