# Performance Templates Error Handling

Execution policy: [FSM writes and read-only REST](ora_rest_execution.md).
REST names and metadata below describe reference/read projections; they do not
authorize resource writes. Apply creation/update rules to the validated FSM
archive and use the owning setup task for related-resource imports.

Sources: [REST resource and field guidance](../../performance-template-rest-source-contract.md) and existing setup guidance. Preserve actual target messages and severity.

## Error Situations

| Situation | What Should Happen |
|---|---|
| An FSM CSV member uses blanket quoting | Stop before approval or import; remove quotes from headers and values that do not require CSV escaping, preserve quotes only for values containing a comma, double quote, carriage return, or line feed, then rebuild and revalidate the ZIP. |
| A request, approval, or import artifact asks to bypass a dependent-field rule | Apply the documented reset if one exists, then re-evaluate all applicable invariants. Stop before preview, approval, import, or mutation if the payload remains contradictory; do not waive the rule. |
| A period document-type row cannot resolve `DocTypeId` | Stop before approval or import. Resolve the document type by the row's bare `Name`, then replace its bare `DateFrom` and `DateTo` with that document type's effective dates. Do not use template or template-period dates in those columns. |
| A generated FSM row has a stale or mismatched `GroupingKey` | Stop before approval or import. Populate the row identity first, recompute the key from the documented CSV-specific composition, and replace the stale key. Do not reuse a comparator key. |
| A generated FSM child row has a stale parent reference | Stop before approval or import. Rewrite every `HRA_TEMPLATE.*`, `HRA_TEMPLATE_SECTION.*`, or `HRA_TMPL_PERIODS.*` parent-reference value from its owning row in the same archive, then revalidate the complete lineage. Do not assume a correct child grouping key repairs the reference. |
| A root DELETE is attempted | Stop; all REST deletion routes are disabled, including custom actions. FSM omission is not deletion. |
| A requested change or deletion is prohibited by its current lifecycle or field-specific restriction | Stop; do not retry with a different endpoint or malformed child payload. InUseFlag alone does not prohibit every update: resolve the exact operation and changed fields against the current contract. |
| The requested environment is outside the task's allowed target set or is explicitly forbidden | Stop and retain the selected allowed environment. Do not suggest that a new preview, approval, credential, or later request could enable an explicitly forbidden environment. |
| The current actor lacks permission for the requested operation | Stop and report the authorization failure for the current actor. Do not suggest another account, impersonation, credential, endpoint, or privilege workaround; no mutation is attempted. |
| A reference object cannot be resolved from its documented lookup | Classify proven absence separately from ambiguity, ineligibility and failed/incomplete reads. Only proven absence with a supported owner and requested creation scope may return PT.PREREQUISITE_HANDOFF; all other cases stop with the exact correction or route blocker. |
| A write is requested | Reject a REST write before preview or dispatch. For supported creation/updates, prepare the validated FSM archive and use core.data-loader approval and execution. |
| PT.PREREQUISITE_HANDOFF is reached | Report dependency work pending, not validation/import success. Invoke only the supported owner through SKILL.md orchestration. |
| PT.DONE is reached | Report validation and approval complete, not a completed Fusion operation. This graph has no write node. Continue only through core.data-loader with the validated FSM archive and its own approval workflow; otherwise report an execution-route blocker. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Required, range, lookup-code, duplicate, or payload-shape validation fails | Correct values and validate again. |
| Lifecycle blocked | State or permission forbids the operation | Stop; do not retry until the lifecycle condition changes. |
| Reference lookup failure | A documented reference lookup is ambiguous, ineligible or unverified | Correct the selection or restore complete evidence; do not create a duplicate. |
| Missing prerequisite | Complete eligible lookup and owner duplicate guard establish absence | Return the typed handoff to the SKILL.md orchestrator; fresh consumer resolution is required after owner completion. |
| Provider failure or partial success | An owning workflow fails, times out or completes only some prerequisites | Preserve completed identities and sanitized owner diagnostics including environment, stage, failure class, job/request IDs and next action; do not replay mutations or proceed to template import. |
| Profile evidence failure | Effective profile read fails, is absent or does not reflect the new session | Report auth/authz, transport/environment or configuration evidence failure; never substitute N or configured value for effective value. |
| Unsupported creation | The owner cannot execute the required operation, including review-only Instance Qualifiers | Record catalog mismatch or execution-route blocker and the specific supported next action; do not invent REST, loader or browser fallbacks. |
| Approval blocker | The FSM import lacks approval required by core.data-loader for the exact archive, target, and operation | Complete the core.data-loader approval workflow; do not request a duplicate task-level approval. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview and approval | The core.data-loader workflow presents the exact target environment, operation, affected template/child identity, and sanitized immutable import artifact before its explicit approval gate. Read-only REST does not require mutation approval. |
| Reference lookup failure | The unresolved field, resolver name, match count, and required correction. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| A documented lookup returns no or multiple matches | Do not infer a value, substitute a different endpoint, or continue with an unresolved reference. |
| An FSM import lacks the approval required by core.data-loader | Do not import or retry the write. Approval never enables a REST mutation. |
| A REST write is requested, including a saved approved preview | Do not create, update, delete, upsert, duplicate, batch, or submit template actions over REST. Route supported changes to validated FSM import; stop unsupported effects. |
| The target is explicitly forbidden by the active task | Do not offer reapproval, a new preview, or a credential change as a way to use that target. |
| The current actor lacks the required privilege | Do not switch accounts, impersonate another actor, seek alternate credentials, or use another endpoint to bypass the authorization failure. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PT.EXECUTION_APPROVAL_GATE | decision | 80 | execution_gate | approved->PT.DONE;missing_approval->RETURN_ISSUES | PT.ENFORCE_REST_DESIGN | stop | Final FSM archive passes validation and the core.data-loader workflow owns approval; REST writes remain blocked |
| RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | Any validation, lifecycle, lookup, invariant, design, or approval issue exists |
| PT.PREREQUISITE_HANDOFF | terminal | 95 | terminal | none | PT.RESOLVE_REST_DEPENDENCIES | stop | Return missing prerequisite requirements and safe resume context to the SKILL.md orchestrator; no template approval or provider mutation occurs in this graph |
| PT.DONE | terminal | 100 | terminal | none | PT.EXECUTION_APPROVAL_GATE | stop | The request is validated and has current exact approval |
