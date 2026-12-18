# Reconciliation rule-set errors

## Error Situations

| Situation | What Should Happen |
|---|---|
| Import processing error | Capture permitted MigratorStatus.processingError through the enclosing status/log workflow, retain the original request identity and stop. The reviewed import hook returns e.getLocalizedMessage; do not require or invent a fixed error code or message (SRC-RULESET-AMIMPL) |
| Missing or ambiguous identity/reference | Stop the affected operation and show the exact field and evidence gap; never select a different rule silently |
| Import accepted, failed, timed out or response lost | Use the active Run Book/Data Loader status workflow and original request identity. Do not automatically resubmit |
| Unrequested sibling, counter, value or row drift | Fail reconciliation and show the full difference. Do not claim success from import completion alone |

## Disclosure Rules

The import hook's exception-to-processingError handoff is source-established. Exact missing-reference wording and the helper's missing/ambiguous-reference behavior remain unqualified in the canonical reference-lookup rules. This error procedure neither qualifies those resolvers nor authorizes a retry, rollback or successful-import claim.

| Gate | What Must Be Shown |
|---|---|
| Validation | Affected entity/key/field, source-backed boundary and unresolved facts; no candidate submission |
| Execution handoff | Enclosing workflow owns environment checks, immutable preview and candidate-specific approval; this rule graph grants no write permission |
| Failure | Permitted process identity/status and diagnostic evidence, partial success and next action without automatic retry |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing contract or mutation approval | No direct REST write, SQL change, invented import mode or bypass of core.data-loader |
| No physical removal evidence | No claim that create is reversible, missing child rows delete records, or retained data is cleanup |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRS.RESULT | step | 60 | error_handler | success->CRS.DONE;failure->CRS.ISSUES | CRS.DESIGN | stop | Return task-rule validation results only; later approval/import is outside this graph |
| CRS.DONE | terminal | 65 | terminal | none | CRS.RESULT | continue | Applicable task-rule checks passed; no write authorization |
| CRS.ISSUES | terminal | 70 | terminal | none | none | stop | Any validation or readiness failure |
