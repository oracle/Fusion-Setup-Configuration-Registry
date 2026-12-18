# Manage Sources Error Handling

Classify failures, preserve only redacted diagnostics, and stop before retrying or changing a request.

## Error Situations

| Situation | What Should Happen |
|---|---|
| An automatic default conflicts or its lookup evidence is incomplete | Stop the combined source-create request before submission. Identify the affected source, field or event class and preserve the normal redacted diagnostic. Routine silent inclusion does not suppress real failures or permit partial submission, guessed absence, or overwriting existing state. |
| Input validation fails | Identify the exact source or event-source field and return the request for correction |
| Visibility intent conflicts with an explicit flag | Report the input conflict before preview. Preserve requested intent; do not silently override it. Unspecified visibility defaults true only for new sources; omitted update visibility is preserved. |
| Dimension enablement is ineligible or unverified | Report the exact failed gate: unresolved/non-C/N datatype, neither application-prerequisite branch proven, prohibited amount-attribute assignment or incomplete usage evidence. Preserve both branch findings when neither qualifies; do not reject a proven positive branch because the alternative failed. Stop before preview; do not silently drop the flag, change datatype, enable the feature, modify another source or remove accounting assignments to force eligibility. |
| A lookup identity remains unresolved | Follow the selected resolver's exact/containing-match and completeness rules. For Lookup types, select one exact code-or-meaning match automatically; with no exact match present eligible containing types for selection before declaring not found. Multiple child values under one selected type are not ambiguous types. Unresolved or ambiguous selected identities and failed/incomplete reads still block preparation. |
| Lookup values are unavailable or unverified | Report the selected lookup type/application and search date. A value must match the search, be enabled and satisfy inclusive start/end date bounds; explicit null dates are unbounded. Distinguish a complete search with no qualifying value from unresolved fields/contracts, failed reads or partial results under Lookup Value Availability in ora_reference_lookups.md. Do not infer availability from presence alone, request another approval to substitute for missing evidence, or change lookup values automatically. |
| Value-set resolution fails | Report missing/ambiguous exact code, alias conflict, unsupported mapping or actual metadata/read failure. Stop preparation; do not choose a similar code, modify the value set or switch association modes. |
| A technical lookup contract is undocumented | Record a technical lookup gap and stop; do not issue a live create to discover it |
| Existing source differs | For an ordinary addition with either identity originally supplied, report the duplicate and do not infer an update or assignment. For two omitted identities, resolve collisions with a unique derived pair before validation. For an explicit standalone update or assignment and fixed automatic defaults, retain the existing definition/conflict checks. |
| Assignment level conflicts, or Fusion reports LevelCode cannot be updated | Report source, event class, existing level and requested level. Stop without resubmitting the level change or initiating an assignment replacement; preserve any returned diagnostic. |
| Split placement scope is incomplete | Require the complete event-class count for the source-owning application. One class routes to Sources; multiple classes route to the selected EventSources assignment even when the source has only one assignment. Block zero/partial classes or unresolved assignments; never infer the count from source assignments. |
| Split assignment is not Line or its level is unresolved | Identify the source, affected event class and current or proposed LevelCode. Stop enablement before preview for Header H or missing, ambiguous or unreadable assignment evidence. Preserve the requested flag and existing assignment levels; do not silently drop the flag or change a level to make it eligible. |
| Split enablement is unavailable or unverified | Identify the application, event class and GroupSourceDataOnImportFlag result from resolve_event_class_split_enabled. Stop enablement before preview when disabled, missing, ambiguous or unreadable; report lookup/auth/transport failures under their appropriate failure class. Do not change the event-class flag or substitute source-flag evidence. |
| Authentication or authorization fails | Classify as auth/authz; refresh a cached token once only when the selected workflow permits it |
| Fusion returns XLA-870389 or a no-privilege source error | Preserve the exact code and redacted message as an authorization failure. A different payload shape alone does not establish or fix the cause. Compare principal, environment, application scope, operation, and payload evidence; do not auto-refresh or replay a load merely for this business privilege error. |
| Required loader mapping cannot be established | Block unresolved hierarchy, operation, parent linkage, required values, or mismatched final rows. An opaque backend JSON/HTTP implementation alone is not a mapping failure. Explicitly required null still needs a supported loader representation; omitted optional fields do not. Do not invent null sentinels or bypass core.data-loader. |
| Fusion rejects or incompletely processes a deletion | Preserve the actual redacted Fusion message/code, request identifier, counts and partial results. Usage/dependency eligibility is enforced by Fusion during the approved delete, without a client in-use precheck or non-use waiver. Stop on rejection; do not detach references, remove other assignments, change flags, recreate records or retry automatically. On a later explicit status/verification request, require terminal success and complete scoped parent/assignment absence before reporting deletion success. Failed reads are not absence. |
| Upload is accepted but load or read-back is incomplete | Return the accepted initiation report immediately. On a later explicit status/verification request, report pending, failed, partial, or unverified results when appropriate. Require matching terminal load success and exact source/complete assignment read-back before confirming creation; never replay the entire create automatically. |
| Transport, timeout, or Fusion API failure | Record environment, operation, redacted message, request identifier when available, and recommended next action; never retry a write automatically |
| Request changes after preview | Invalidate approval and require a new fresh preflight and Task Hook validation preview and explicit approval |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Required fields, codes, lengths, flags, relationships, or combinations are invalid | Correct source data and repeat validation |
| catalog mismatch | The task or business object does not match the generated task contract | Stop and correct the routed task metadata |
| auth/authz | The caller cannot read required metadata or perform the approved operation | Verify access and privileges without changing data |
| transport/environment | The target endpoint cannot be reached | Preserve elapsed time and use the approved next-check path |
| Fusion API | Fusion rejects a read or approved write | Preserve redacted diagnostics and correct the request |
| approval blocker | The exact environment, operation, or pending prepared artifact lacks current approval | Stop before a mutation |
| technical lookup gap | A required internal value lacks supported metadata or documented lookup contract | Resolve the contract before request generation |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Automatic defaults are included in a source-create request | No separate inclusion question or routine announcement. Include all resulting default-source and missing-assignment rows in the same normal captured Data Loader records/preview and approval scope as the user's rows, and retain defaulting evidence in the audit. On later verification, check that expanded scope against its matching receipt; do not add newly discovered work to an already approved artifact. |
| Before any REST Data Loader mutation | Verify target, operation, exact prepared parent/child records, registered mapping and task context against the retained final ZIP. Evaluate rules before Task Hook preview with the same archiveSha256. Display core Markdown verbatim; after contextual approval obtain Task Hook approval and archive verification and pass its returned envelope unchanged through approved-preflight submission. Changed bytes or context require fresh preflight and approval; no handcrafted envelope or second task approval |
| Before reporting successful creation or update | Require terminal load success and later explicitly requested exact source/complete assignment readback. For DimensionFlag changes verify the persisted Sources-level Boolean matches the approved enabled/disabled value; source existence or load success alone is insufficient. For new sources verify requested/defaulted visibility. Preserve unrequested fields and assignments; report mismatches as unverified/partial outcomes without replaying the write. |
| After a failure | Failure class, stage, redacted message, environment, artifact reference, external request identifier when available, and recommended action |

## Approval Gate Timing

Before approval, evaluate the task rules against the exact immutable ZIP
retained by core preflight. ASRC.GATE reaches ASRC.READY only when archive
content, mappings, task context and business intent agree. Supply ordered
ruleResults and finalData.archiveSha256 to Task Hook build-data-load-preview.
Core owns contextual approval; obtain Task Hook approval and archive verification
through its supported commands, then persist/pass the returned envelope unchanged.
Submit the retained exact ZIP through approved preflight. Changed source,
mapping, target, task context or artifact requires fresh preflight and approval;
never regenerate after approval or add a second task-level approval gate.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ASRC.GATE | decision | 6 | execution_gate | ready_for_preview->ASRC.READY;missing_readiness->ASRC.BLOCKED | ASRC.DESIGN | stop | A REST Data Loader operation is requested; check validation, mapping, prepared source, and task-context readiness before preview and approval |
| ASRC.READY | terminal | 7 | terminal | none | ASRC.GATE | stop | Validation, lookups, defaulting, design enforcement, mapping, prepared source, and task context are ready for the official Task Hook preview; core.data-loader must still obtain and verify approval before mutation |
| ASRC.BLOCKED | terminal | 8 | terminal | none | none | stop | A validation, lookup, defaulting, design, approval, or execution gate blocks progress |
| ASRC.ALREADY_ASSIGNED | terminal | 9 | terminal | none | ASRC.DESIGN | stop | The expanded request, including applicable automatic defaults and all their application event-class assignments, is satisfied with no other change; report user-requested assignments as already assigned without separate routine default announcements; no mutation or approval |
