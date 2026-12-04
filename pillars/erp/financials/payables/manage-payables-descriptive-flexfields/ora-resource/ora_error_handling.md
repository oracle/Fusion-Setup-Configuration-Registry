# Payables DFF Error Handling and Handoff

Sources: enclosing task SKILL.md; core DFF SKILL.md and its
references/descriptive-flexfields.md and references/validations.md.
This graph validates task rules and gates handoff. Its success terminal means
the candidate is eligible for the declared core workflow; it does not report
an import, deployment or transaction-value change as completed.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing or conflicting input, metadata, baseline or column capacity | Stop before package preparation; identify exact field/scope and evidence gap; show pending design decision and safe next action |
| Selected DFF absent from export | Do not report unsupported or unconfigurable based on omission alone; evaluate the alternative setup-page evidence path owned by ora_reference_lookups.md. If evidence is incomplete or conflicting, disclose that exact gap rather than demanding a nonempty export row |
| Lookup unavailable or access denied | Block candidate and return safe authentication/transport diagnostic; do not substitute guessed or stale results |
| Core import pending, failed or uncertain | Inspect data-set errors and FSM ProcessLog; skipped target rows or missing-parent warnings are not successful target import, even with a Succeeded badge. Require exact target read-back before deployment. Report import separately; do not deploy or automatically replay import; reconcile through owning workflow |
| Deployment pending, failed or uncertain | Capture safe job/status and diagnostic references; status route uses same resolved identifiers; polling only when asked at 10-second intervals for at most 300 seconds; stop at terminal response or timeout; no automatic POST retry |
| Required core capability unavailable | Report exact workflow gap and stop; no direct REST, browser or alternative importer shortcut |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing/conflicting identities, malformed sequence or force value, unresolved required design | Request exact correction; rerun applicable validations |
| catalog_or_metadata_mismatch | Unsupported task flags, format, registered columns or value-set mismatch | Resolve authoritative task/metadata evidence; revalidate candidate |
| auth/authz | Value-set lookup denied or inaccessible | Follow owning client authentication/privilege workflow; retain blocker |
| transport/environment | Lookup transport or environment unavailable | Correct environment/connectivity through owning workflow; no guessed results |
| authorization_or_privilege | Deployment 401/403 after REST client's one refresh attempt | Stop and report missing authorization |
| fusion_api_error | Deployment HTTP failure | Return safe response diagnostics; require explicit approval for another POST |
| process_timeout | Nonterminal deployment at polling limit | Return last status and job ID; offer declared status-check route |
| approval_blocker | Immutable ZIP lacks required Data Loader approval or deployment lacks separate exact-operation approval | Stop at owning workflow's approval gate |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation failure | Task identity, application/DFF and scope; failed check, member/row/field or setup-page observation evidence, missing decision, safe next action; redact sensitive values |
| Core workflow handoff | Reviewed blueprint and provenance; validated immutable ZIP; confirmed environment; exact task name/code and positive sequence; requested_operation FSM CSV Import |
| Data Loader import | Delegate source validation, Task Hook, preview and approval to core.data-loader; no separate duplicate import approval in this graph |
| Deployment after verified import | Core DFF workflow presents exact environment, endpoint and immutable payload for separate approval immediately before POST; forceDeployment accepts string true or false; default false |
| Completion | Report validation, import, deployment and verification independently; retain safe diagnostics/job references in active project workflow; exports stay under project exports |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unapproved or invalid candidate | No upload, import or deployment; displaying blueprint is not approval |
| Import transport | Do not call setupTaskCSVImports directly or substitute shared.setup-import.task-level-import; use core.data-loader FSM route |
| Uncertain mutation | Do not replay automatically; reconcile via owning workflow before proposing retry |
| Sensitive runtime data | Do not put credentials, tokens or sensitive setup rows into repository resources or diagnostics |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PDFF.HANDOFF | step | 80 | execution_gate | eligible->PDFF.READY;blocked->PDFF.ERROR | PDFF.CANDIDATE | stop | Confirm exact validated candidate and core handoff context;return to core DFF workflow for Data Loader preview/approval/import and separately approved deployment;this node performs no mutation |
| PDFF.READY | terminal | 90 | terminal | none | PDFF.HANDOFF | stop | Return ALL_GOOD for task-rule validation and handoff eligibility only; verified side effects remain none for this graph |
| PDFF.ERROR | step | 100 | error_handler | reported->RETURN_ISSUES | none | stop | Classify blocked outcome, disclose sanitized evidence and one safe next action; do not retry or mutate |
| RETURN_ISSUES | terminal | 110 | terminal | none | none | stop | Return MISSING, UNSUPPORTED or FAILED with exact blocker, completed path and safe resume context |
