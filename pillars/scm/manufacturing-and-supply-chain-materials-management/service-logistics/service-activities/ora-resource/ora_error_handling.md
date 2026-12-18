# Service Activities Error Handling

This graph returns task-rule evidence to its invoking workflow. It does not
submit a load or assert a saved record. The task manifest still selects FSM
through Data Loader. Login and schema retrieval do not approve a mutation.

## Sources

| Source | Location | Use |
|---|---|---|
| TABLE-26D | https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/oedsc/rclsrvactivitybillingtypes-33004.html | Documented association relationship; reviewed 2026-11-01. A database table definition does not establish a registered Data Loader child contract. |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing input or native mapping evidence | Stop with input validation findings; require normal Data Loader source/schema/mapping checks before Task Hook. Do not infer CSV headers from REST attributes. |
| Registered billing component incomplete | Classify as catalog mismatch and stop before loading the parent alone. Have the Business Object administrator register billingTypeMappings attributes and parent linkage and regenerate the upload template with its child section. Re-run Data Loader schema validation after repair. The table relationship in ora_reference_lookups.md is mapping evidence, not a replacement template or permission to write the database/direct REST. |
| Missing or ambiguous target/choice | Stop at the owning resolver; disclose its match count and exact missing fact without exposing protected runtime material. |
| Metadata no longer matches | Stop and refresh the owning describe contract; do not invent a replacement field, finder, method or child link. |
| Environment/profile mismatch | Stop before token retrieval or a call; use the workflow's explicitly selected trusted profile. Do not rewrite common configuration or borrow another profile's token. |
| OAuth trust or runtime dependency missing | Use the existing core authentication enrollment/runtime workflow. Do not derive trust from caller-selectable properties or weaken Windows private storage. |
| Frozen source needs a correction/default | Return the proposed change, cancel the session and validate corrected inputs; Task Hook cannot edit retained records. |
| Prior load outcome uncertain | Preserve accepted external identifiers and partial results; never automatically replay an upload/initiation or another write. |
| UI entry requested | This task route does not navigate Redwood. A separately selected UI workflow must establish the story's screen-profile prerequisite; do not invent a profile API or make that UI-only prerequisite an FSM data-validity check. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Missing input, invalid shape or unproven native mapping | Correct input through normal source validation. |
| catalog mismatch | Task identity, flags or selected route disagree | Resolve exact effective-catalog identity; do not change import mode silently. |
| auth/authz | Trust, identity, scope or privilege failure | Use the selected core authentication workflow. |
| transport/environment | Origin mismatch or unavailable service | Correct target/transport without substitution. |
| Fusion API | Declared GET rejected, unsupported query or response mismatch | Preserve sanitized diagnostics and stop; do not invent a fallback. |
| process timeout | Executor wait bound expires | Report elapsed wait, last status and external IDs when provided; identify the next-check path. |
| process failed | Executor reports failure or partial success | Preserve partial results and process diagnostics; no automatic mutation retry. |
| artifact persistence | Required caller evidence cannot be saved | Stop and report destination/recovery action. |
| approval blocker | No approval bound to the current Data Loader preview | Follow that session's approval workflow. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Authoring readiness | Registry/plan validation result and any actual contract blockers; readiness of task rules is not readiness or completion of a particular data load. |
| Task-rule handoff | Exact task code/name, completed path/outcomes, validated facts, missing runtime inputs, verified side effects and safe next action. |
| Data Loader approval | Use the session's prescribed preview and later contextual affirmative; this graph grants no approval. |
| Evidence | Sanitized references only; no credentials, tokens, authorization codes, private keys, opaque runtime URLs or retained customer payloads. |

## Verified Contract Status

| Contract | Evidence and Result |
|---|---|
| Login and environment | User-supplied SILVER_UNLOCKED origin/client enrolled through core authentication; standard PKCE login completed and token cached outside the repository. Common properties were not changed. |
| Parent schema | HTTP 200 describe supplied 27 attributes, generated parent key, boolean types/defaults, queryable fields, GET/POST/PATCH capabilities and billingTypeMappings child. |
| Lookup schemas | HTTP 200 for the standardLookupsLOV describe resource; finder and field bindings are recorded in the lookup owner. No live billing selector is declared; new associations require independently verified billing-choice evidence. |
| Query/response shape | Exact-code probe and category/usage finder reads returned HTTP 200. Collection shape items/count/hasMore/limit/offset verified. limit=0 returned HTTP 400 and is explicitly excluded. |
| Native FSM import contract | Owned by normal Data Loader validation of the actual native source, schema and mapping before Task Hook. No static FSM-header equivalence or new registered REST Business Object is asserted by these resources. |
| UI screen profile | Outside the manifest-selected FSM path. No UI navigation occurred and no undocumented profile identifier is invented. |
| Writes | None. No data load, setup mutation or delete was submitted. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing input, mapping or live evidence | No guessed field, alias, identity, code, default or native operation semantics. |
| Missing/unsupported action | No browser shortcut, direct REST mutation or substitute operation. |
| Source changes after preview | No reuse of stale approval; validate a new session. |
| Rules or GETs completed | No claim that an import was submitted, completed or verified. |
| Legacy saved approvals or lost session | No replay into a new process. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SA.HANDOFF | step | 130 | execution_gate | success->SA.DONE;failure->SA.ERROR | SA.DESIGN | stop | Require complete applicable task-rule evidence and preserve the selected Data Loader route, source validation and approval gates. |
| SA.DONE | terminal | 180 | terminal | none | SA.HANDOFF | stop | Return task-rule results only; a successful validation terminal does not assert a saved record. |
| SA.ERROR | step | 190 | error_handler | handled->RETURN_ISSUES | none | stop | Classify the failure and disclose one safe next action. |
| RETURN_ISSUES | terminal | 200 | terminal | none | none | stop | Return issues to the caller without side effects. |
