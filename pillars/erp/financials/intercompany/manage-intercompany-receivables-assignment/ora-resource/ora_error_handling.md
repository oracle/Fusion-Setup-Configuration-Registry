# Receivables Assignment Disclosure and Recovery

Task rules validate and return findings; they do not execute a Fusion write.
Follow the existing project and Core contracts for identity, privileges,
redaction, persistence and approval. No task-local service or uploader is added.

## Pending Native Validation and Task Disclosure

Developer decision on 2026-11-17 delegates remaining native eligibility to
Data Loader/Fusion import, following the Organizations disclosure pattern.
This does not waive retained input/package/identity checks or unsupported clears.

For each applicable notice below, include an issue on this resource's ordered
ruleResults item with code=validation_deferred_to_import, severity=warning and
message equal to the business notice. Use status=passed for completed preflight
and disclosure only; warnings record checks still pending in native import.

Display each applicable notice once in the task response before Core's unchanged
preview. Identify Manage Intercompany Receivables Assignment, distinguish passed
preflight from pending native validation, and request only Core's normal approval.
Do not append these notices to, rewrite or replace Core's preview. Any change to
source, target, scope or applicable notices requires fresh affected validation,
disclosure, Core preview and approval; warnings are not execution approval.

| Applies When | Business Notice |
|---|---|
| Every proposed import | Preflight checks passed. Fusion import must still validate native assignment create/update eligibility, concurrency and final reference applicability; import success has not been established. |
| Invoice, memo-line or negative-type reference supplied | Reference identities were checked to the stated coverage. Fusion import must still validate effective dates, AR creation-sign restrictions and any remaining BU/reference-set eligibility. |
| Nonblank assignment DFF supplied | Supplied flexfield columns were checked against known shape limits. Fusion import must still validate deployed contexts, segments, values and requiredness. |

Missing a preflight adapter for a delegated native-only predicate is not itself
a blocker. A failed selected lookup, ambiguous identity, known contradictory
scope, missing baseline or unsupported source change remains blocking.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Authoring contract missing | Report the affected validation and setup-owner next action; preserve blocked readiness. Do not present a missing technical contract as missing customer business input |
| Ambiguous or failed reference lookup | Stop the affected definition; incomplete retrieval is not proof of absence |
| Task plan incomplete | Stop before preview; do not repair the registry or imply runtime success |
| Data changes after capture | Cancel and restart validation with corrected source; previous approval is invalid |
| Upload or initiation uncertain | Report confirmed outcomes; no automatic retry or alternate transport |
| Native import rejects a reference, flag, operation or DFF | Preserve actual native status and ProcessLog/errors through Core; do not describe the pending check as passed or silently resubmit |
| Process failed or timed out | On an explicitly requested status check use Core's supported errors/ProcessLog route; retain partial results and safe identifiers |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Missing or malformed source | Correct supported source and revalidate |
| Catalog mismatch | Wrong task, unsupported source contract or unresolved mapping | Resolve authoritative task/package contract |
| Auth/authz | Login or privilege failure | Follow Core auth recovery without mode substitution |
| Transport/environment | Host or connection failure | Verify selected target; no replacement endpoint |
| Fusion API / process failed | Rejected operation or failed job | Use Core diagnostics; reconcile partial results |
| Process timeout | Bounded polling expired | Report operation, task, environment, last status, elapsed time and next check |
| Artifact persistence / approval blocker | Unsafe destination or missing contextual approval | Stop dependent action; use owning workflow |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Blocked readiness | Business validation affected, source gap, responsible owner and next action; no approval question |
| Complete preflight | Completed checks distinguished from any applicable native checks; no import-success claim |
| Core preview | Exact unchanged Core Markdown and its approval question after all blockers clear; no second approval |
| Initiation | Return accepted-initiation result immediately; no automatic polling |
| Read or identical skip | State verified coverage and limitations; no load submitted |
| Contract gap handoff | Report exact task, blocked node, affected business check, evidence owner and next action; do not solicit import approval while blocked |
| Durable runtime diagnostic | Under the selected project retain status, stage, failure class, environment, safe external IDs, artifact refs and errors array; never persist sensitive rows in diagnostics or fabricate Core approval objects; retain actual Core outputs only under its project evidence policy |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Incomplete contract | No guessed API, CSV member, identifier, local authority or native eligibility claim |
| Missing or unsupported route | No browser, direct REST/SOAP, loader or native XML fallback |
| Sensitive evidence | No credentials, private cache contents, customer rows or approval payload snapshots in reusable guidance |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICRA_HANDOFF | decision | 60 | execution_gate | import_ready->ICRA_READY;identical->ICRA_UNCHANGED;failure->ICRA_ISSUES | ICRA_DESIGN | stop | Require retained preflight, applicable validation_deferred_to_import warnings and task-owned disclosure before unchanged Core preview; identical outcome requires complete comparison |
| ICRA_READY | terminal | 70 | terminal | none | ICRA_HANDOFF | stop | Preflight complete; Core approval and native execution remain separate |
| ICRA_UNCHANGED | terminal | 71 | terminal | none | ICRA_HANDOFF | stop | Proven equivalent definition; return no-op without submission |
| ICRA_ISSUES | terminal | 80 | terminal | none | none | stop | Stop with actionable blockers; do not represent incomplete task as ready |
