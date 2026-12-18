# Configure Legislations for Human Resources: Errors and Execution Gates

These rules own disclosure and stop conditions. They return validated task-rule
results to the invoking workflow. They do not construct artifacts, submit loads,
poll jobs, or authorize a direct custom-action write.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing operation, intended source, target or requested installed section | Ask the specific missing question. A legislation name is accepted; do not require a code simply because a name was supplied. Preserve other proposals. |
| Successful complete lookup returns zero results | Report the empty result for its exact source and filters. Only the defined successful-empty available lookup permits Create's installed fallback. |
| Request failed, is inaccessible, timed out or only partially paged | Preserve the read failure and stage. Do not infer invalidity, absence, availability, an empty child or successful deletion. Preserve previous validated state. |
| Ambiguous, non-identical or conflicting candidate | Apply the owning resolver's exact-match and confirmation rules. Never choose an arbitrary candidate or silently replace the user's proposal. |
| Unknown ResultKeyN mapping, wrong canonical identifier or source contract mismatch | Stop the affected resolver/output check as catalog mismatch; report the expected attribute and safe correction. Do not substitute top-level Code, a Base ID or another source. |
| Invalid proposed scalar or collection change | Reject the proposal while retaining the previous valid scalar, target, selections and unrelated accepted changes. |
| Incomplete mapping row or baseline | Preserve the proposal and report the missing canonical value or incomplete installed evidence. A changed Edit mapping cannot pass without its complete final replacement. Intentionally empty mappings follow the operation-specific validation contract. |
| Protected, unresolved or invalid Edit removal | Report the affected section and row and the exact design/lookup/validation failure. Preserve previous valid state and independent changes; apply the design rule before submitting any reduced scope. Valid explicit removals use the Edit collection contract. |
| No effective supported Edit changes | Return the unchanged/no-op outcome. Do not request construction or submission of an empty artifact. |
| Protected or unverifiable Delete target | Explain the affected target and protection/eligibility result. Do not silently emit a reduced target set; apply the design confirmation rule. |
| No eligible Delete targets | Return no eligible targets and no deletion artifact. |
| Invalid runbook-provided artifact | Report exact filename/component/attribute/order/value/JSON or root-layout check that failed. Do not mark the artifact ready for downstream processing. Artifact generation belongs to the runbook. |
| Target release is missing, invalid, failed or below minimum | Use find_target_environment_release and the numeric eligibility policy in their owning files. Stop at CLHR.RELEASE_BLOCKED before any task-specific operation; disclose an unavailable task for a known lower version and a blocked lookup for missing/invalid/failed evidence. No readiness override waives eligibility. |
| Existing task metadata and operation-specific route disagree | REST import mode means the REST BO Data Loader route. The operation-specific BO is ConfigureLegislationsUpsert for Create/Edit and DeleteInstalledLegislation for Delete. If the selected enclosing workflow or task metadata fixes a different BO for the requested operation, report the conflict and stop the affected downstream handoff. These resources cannot amend the enclosing manifest or substitute a direct REST write. |
| Missing exact environment or live approval | Return the missing gate. Show the final target, supported operation/scope and immutable artifact before asking for the governing Data Loader approval. Do not treat choice selection or plan approval as mutation approval. |
| Data Loader submission accepted for Create/Edit | Return the actual accepted status and tracking identifiers, then end the default interaction. This task-specific asynchronous boundary governs the handoff: it completes submission, not the backend mutation or its verification. No automatic final-status polling or Read-Only verification is part of this request. Only an explicit follow-up status/output request invokes the supported Data Loader diagnostics route; later verification evidence is required before claiming completed mutation success. |
| Loader/import or custom action fails or outcome is uncertain | Keep the owning Data Loader failure and diagnostics. Never fall back to direct action REST or replay a write because the first outcome is uncertain. Any retry belongs to the declared governing workflow and its approval/idempotency rules. |
| Follow-up process status fails, times out or reports partial results | The declared Data Loader diagnostics workflow owns the check. Preserve environment, operation/BO, external identifiers, last status, elapsed wait and safe next-check action; preserve partial successes with an errors array. |
| Authentication or authorization failure | Classify separately from empty results. Only the selected authentication/client workflow may perform its permitted cached-token recovery; these resources do not introduce login or token-refresh operations. |
| Sensitive response or trace data | Disclose only the relevant business fields and sanitized operation evidence. Never print or persist credentials, access tokens, cookies, private keys or unrelated internal metadata. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Required fact, valid date, field/JSON shape, complete canonical identifier or nonempty eligible output is missing/invalid | Ask for the exact correction; keep accepted values |
| catalog mismatch | Finder mappings, task metadata, registered BO or operation contract disagree | Resolve the documented contract before retrying or passing readiness |
| auth/authz | Declared read or downstream operation returns authentication/privilege failure | Use only the active workflow's authentication/privilege handling |
| transport/environment | Connection, environment identity, pagination completeness or read transport fails | Report the affected request/stage and obtain a complete successful result through the declared route |
| Fusion API | Fusion rejects an otherwise dispatched operation | Preserve sanitized status/error details and the owning workflow's next action |
| process timeout | Explicitly requested governed job/status check exceeds its window | Report last status, identifiers and elapsed wait; stop before a new check/retry |
| process failed | Downstream load/job reports failure or partial success | Retrieve available ProcessLog/status through its declared diagnostics route and preserve partial outcomes |
| artifact persistence | Required durable output cannot be written or registered safely | Stop before submission; resolve destination/overwrite/path issue through the artifact owner |
| approval blocker | Exact supported target/scope/immutable artifact lacks the governing approval, or revised Delete/Edit scope is unconfirmed | Present the concrete missing decision and wait; do not treat elapsed time as approval |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Task-rule result | Exact task code PAY_CONFIGURE_LEGISLATIONS_FOR_HUMAN_RESOURCES and name Configure Legislations for Human Resources, status, current/terminal node, validated facts, missing/blocking facts, verified side effects and safe resume action |
| Search/read result | The requested source, applicable filters/sections, returned business fields, whether pagination completed, and whether the result is empty, ambiguous, partial or failed |
| Before live Data Loader handoff | Exact environment, selected legislation name/code or confirmed Delete target set, operation, supported final changes, rejected/unsupported requests and the final immutable import artifact |
| Reduced scope | Every originally requested item that cannot be included, why, the exact remaining supported set and its explicit confirmation |
| No-op | That no effective supported Edit changes or no eligible Delete targets remain, and no artifact/load is needed |
| Asynchronous submission | Actual accepted/failed/uncertain submission status and returned tracking identifiers; make no claim of final completion without later evidence |
| Failure | Stage, failure class, redacted message, relevant artifact references, environment, available external identifiers and one safe next action |
| Evidence limits | These rules define collection deltas and mapping replacement; the owning Data Loader must establish attribute availability from the current target metadata/template. Metadata presence proves declared shape, not a completed deletion or mapping replacement. Report a backend result only with corresponding Load/status evidence; do not generalize a successful scalar Edit to collection combinations. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Read-only operation or option selection | No Fusion mutation, hidden setup creation or loader submission |
| Incomplete source, missing workflow step or conflicting operation route | No invented endpoint, payload, browser route, direct REST fallback, loader substitution or fabricated successful result |
| No current exact approval | No live write; Data Loader's own approval workflow remains authoritative and must not be duplicated |
| Unknown, protected, ambiguous or unconfirmed Delete target | No artifact row for that target and no silent scope reduction |
| Invalid Edit removal encoding | No omission/null/empty-name or fabricated row presented as collection deletion; no partial mapping delta presented as the final replacement. Apply the output contract in ora_input_validation.md. |
| Create/Edit load accepted | No automatic polling to final Success, automatic Read-Only verification or assertion that the backend update has completed |
| Uncertain write or failed load | No automatic replay of POST/PATCH/DELETE, import, loader or ESS without the governing approval/idempotency path |
| Internal compatibility requirement | No request that the user manually identify their release as a normal Delete input; no invented check or waiver of the resource-owned release requirement |
| Reusable skill resources | No credentials, tenant data or dependency on external authoring evidence; runtime decisions use these packaged rules and the declared live sources |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CLHR.GATE | decision | 350 | execution_gate | passed->CLHR.DONE;failed->CLHR.ISSUES | CLHR.OUTPUT | stop | Return completed reads or validated proposals to the invoking workflow. For mutation preparation require consistent operation-specific registered BO, final supported scope and safe immutable artifact/approval handoff. This graph performs no write; the declared runbook/Data Loader owns artifact construction, approval and submission. |
| CLHR.DONE | terminal | 360 | terminal | none | CLHR.GATE | stop | Return validated task-rule results, completed read facts or no-op as appropriate. Preparation readiness is not backend mutation success; a future loader acceptance is not completed success. |
| CLHR.ISSUES | step | 390 | error_handler | reported->CLHR.RETURN_ISSUES | none | stop | Classify and disclose the reached missing, unsupported, failed or approval-blocked condition; preserve accepted state, partial evidence and a safe resume action. |
| CLHR.RETURN_ISSUES | terminal | 400 | terminal | none | none | stop | Return MISSING, UNSUPPORTED or FAILED as supported by the recorded issue; do not perform a fallback or imply completion. |
| CLHR.RELEASE_BLOCKED | terminal | 410 | terminal | none | none | stop | Return task unavailable for a known earlier release or blocked for missing/invalid/failed release verification, with the exact safe failure class and next action. No task-specific operation, inferred lookup, waiver or readiness override bypasses the resource-owned task eligibility requirement. |
