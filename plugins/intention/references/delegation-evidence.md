# Delegation evidence

The dispatcher owns the check. Put the proof in the existing acceptance
surface before dispatch. Foreign workers receive the criteria in their packet.
Respect write boundaries and the single focused verification run. These
checks do not confer an independent architecture review verdict.

## Critical regression tests

For each critical invariant (such as privacy, authorization, durable state
or retry safety), require a negative control. In the same focused check,
exercise correct behavior and inject one plausible defect using a test double,
synthetic fixture or isolated disposable copy. Never mutate live data or a
shared checkout. Record the case, defect, expected failure and observed
assertion, plus the clean pass. An expected rejection can be asserted inside
a green suite. A compile error, unrelated failure or check of a value the test
itself assigned proves nothing. For example, actually replay the saved job
and observe outbound calls. Label simulated evidence. Send back weak proof.
If safe execution is unavailable, mark verification blocked.

## Architectural inventories

Require path and symbol or line citations for each material claim. Trace
writers through persistence to primary and secondary readers, including
background jobs and exports where relevant. State exact matching, fallback
and overwrite rules, search scope and unresolved edges. Independently open
the cited implementations and search from the stored field or interface
back to consumers. Reconcile omissions and conflicting semantics before
accepting a completeness claim. Mark inaccessible source as unverified.

## Local outcome report

The dispatcher appends one line per reviewed assignment to its bead.
Use a stable assignment id within that bead and the actual model and effort
(single tokens, use unknown for missing metadata). For example, after one
correction round use

```sh
bd update "$BEAD" --append-notes 'DELEGATION build-1 grok-example high accepted 1'
bd list --all --limit 0 --json | python3 "$INTENTION_PLUGIN/scripts/delegation_report.py"
```

Set `BEAD` to the issue id and `INTENTION_PLUGIN` to the plugin directory. Fields after effort
are final disposition (accepted, rejected or infra) and number of substantive
correction rounds after initial delivery, including dispatcher repairs.
An accepted result with zero corrections is a first-pass accept. Count a
send-back as rejected until repaired. Append updates with the same id,
model and effort and cumulative count. A changed model or effort starts a
new assignment. Count infrastructure-only failures separately as infra,
never as revisions. Omit prompts, payloads and personal data. If notes are
unavailable, return the line at handoff. This local report never updates
health or routing priority.
