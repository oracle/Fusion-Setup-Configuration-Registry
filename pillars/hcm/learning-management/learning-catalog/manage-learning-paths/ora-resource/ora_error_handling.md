# Learning Paths Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| An existing Learning Path has the proposed exact title | Classify as input validation; show matched numbers/statuses and stop the affected creation until a different title or explicit create-another decision is retained in final approval; never auto-update the match |
| Duplicate-title lookup is denied, fails, times out, returns malformed/partial pages, or is stale | Classify the actual auth/authz, Fusion API, transport/environment or process timeout failure; retain sanitized diagnostics and block approval. Do not infer zero matches, export the tenant or retry a write |
| Title literal escaping is unverified | Classify as catalog mismatch; block this title before submission until its query contract is verified; do not manufacture escaping or identity |
| New-activity eligibility is unavailable | Block only rows that add or replace activities; preserve unaffected valid rows |
| Graph, lifecycle, usage, lookup, or approval evidence is unresolved | Stop the affected grouped path before mutation and identify the exact field or gate |
| A row changes after preview | Invalidate approval for the affected execution set and rebuild the preview |
| A write outcome is uncertain | Do not retry; reconcile through the confirmed read route first |
| Import rejects an unknown METADATA attribute despite its presence in the generated template | Classify as catalog mismatch. Retrieve failed-line diagnostics to identify the exact attribute and import version; refresh metadata and compare every emitted header. For unused optional columns, rebuild the spreadsheet under the minimal-loader-columns contract. Preserve or block requested values and intentional clears. Reconcile the failed load, start a new validation session, and obtain fresh exact-load approval before retry; do not edit DAT or change registration automatically |
| A documented change request times out | Return the operation, sanitized process identity, last status, elapsed time, and safe next-check guidance |
| Readback differs from the approved grouped manifest | Report each discrepancy without claiming full field verification. Optional description mismatches are warnings and do not block a dependent stage with verified prerequisite identities, structure, rules and safety checks; follow the field-readback contract. Missing children or incorrect dependency/completion rules remain blockers |
| Applicable profile evidence is missing, wrong-scope or stale | Block the dependent operation; report the exact code, trigger, scope and missing evidence; do not invent values or prompt for already-satisfied options |
| CAP is readable but contributor authorization or learner audience is unverified | Retain the unresolved access gate; CAP identity validation does not establish contributor privileges or private learner access |
| An exact loader artifact was already approved through core.data-loader | Consume the loader approval for that unchanged artifact once; do not ask for a duplicate parent or task approval |
| An operation has only offline acceptance evidence | Report the recorded capability classification and remaining target checks; do not claim live certification |
| Learner-assignment reconciliation is required but unsupported or unapproved | Stop the dependent mutation with LC-RECONCILE; preserve current assignments and history. Readback and polling do not satisfy reconciliation |
| Private audience or another requested reference lacks a contract | For Person and User Group selections use the declared audience contract and report its exact failed identity, metadata, privilege or readback check; do not infer unsupported capability from an older checkout. Preserve unrelated valid rows |
| Only an existing parent Learning Path title is supplied for update | Run resolve_learning_path_identity under Title Search Policy. Zero matches requests a corrected title or number; multiple matches require explicit number/ID selection. Incomplete reads, unsupported escaping or changed identity/title stop before preparation; never select the first match or use title as the write key |
| New path, section or activity numbers are omitted | Accept server-generated numbering; do not report missing input or invent numbers. An unresolved loader parent-key contract is a separate catalog/mapping failure, not a request for caller-generated numbers |
| An activity access label has no confirmed code/meaning response | First execute resolve_learning_path_activity_access_values through its declared core REST read step without a separate user query request. If response validation succeeds, map the selected code and resume preparation. Only a failed or invalid read leaves activityCompletionAccessRequirement unresolved; report the actual diagnostic and required recovery. Never invent codes or silently default to Anytime |
| An After selection is stale, ambiguous or outside the selected section | Return row-specific graph/input validation; resolve the intended activity association in the selected section and rebuild final order/preview |
| A specific/prior-activity access prerequisite has unconfirmed serialization, scope or generated number resolution | Return a catalog/mapping blocker for that rule; preserve the separate display predecessor and resolve the target contract before preparing the affected activity row |
| A documented title search returns multiple candidates | Request explicit selection, resolve its technical identity, and rebuild the preview; never take the first match |
| Activity-title selection has no confirmed response contract or complete paging evidence | Return unverified for that row; request the missing response contract or use a separately supported exact-ID/number route; do not report not found or unique from partial results |
| Selector-title intake returns no exact candidate in complete results | Report not found among available filtered candidates and request a corrected title or exact ID/number; do not claim catalog-wide absence or create a missing item |
| The Course owner title query returns no exact match in complete filtered results | Report no accessible Course with that exact title in the selected target; do not infer absence of Self-Paced items or other learning-item types |
| A Course exists but the activity selector omits its exact identity | Report selector availability as missing only with complete results, otherwise unverified; preserve the established Course existence and do not infer the exclusion reason |
| Structured DAT requires an unknown generated section ID | Inspect fresh generated PathImportKey/PathSectionImportKey parent-key metadata before reporting a catalog/mapping blocker. Unpublished registration keys alone do not prove runtime correlation. Capture exact missing keys or row errors; do not invent IDs or retry an uncertain create. Investigate child PostUrl only from evidence; propose an approved staged workflow if same-submission correlation is unsupported |
| Browser source values have no confirmed writable DAT mapping or null serialization | Preserve requested values and report the exact field/component mapping gap before artifact preparation; do not drop fields, borrow aliases or turn null values into sample defaults |
| Activity-title collection reaches its read budget with more pages available | Disclose incomplete collection; a positive observed match proves candidate existence only, while zero observed matches proves no absence. Request an exact ID/number or a separately documented efficient search; never claim unique title resolution |

## Error Classifications

Specialization activity post-create builder exceptions are logged without being
rethrown in the reviewed source. This is a review finding, not a reproduced live
defect. Parent success alone does not prove child persistence. In the later
results workflow, compare every child with the approved manifest, report
missing/mismatched children as incomplete, and never retry automatically. See
[source review](../references/source-review.md).

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Required input, approval, usage, live value, or documented lookup is unavailable | Supply or resolve the named blocker |
| UNSUPPORTED | Copy, user-facing upsert, or an activity mutation without authoritative eligibility is requested | Select a supported operation or defer the affected row |
| FAILED | Validation, graph checking, execution, polling, or verification fails | Review sanitized diagnostics before another attempt |
| ALL_GOOD | Approved rows, path, graph, validity, renewal, and lifecycle results are verified | Return row-specific results and the completed run record |

## Disclosure Rules

An explicitly supplied invalid Publisher is a nonblocking warning under
[Publisher policy](../references/publisher.md). State the invalid selection and
the `ORA_LEARNING_DEPT` fallback, then continue creation through normal validation
and approval. Omission is not wrong input. Unavailable lookup services, incomplete
metadata or an unusable default remain technical readiness errors.

| Gate | What Must Be Shown |
|---|---|
| Before mutation | Exact environment, grouped path identity or create key, operation, selected rows, graph effects, preview fingerprint, and approval status |
| On failure | Failure class, affected row or group, current rule, sanitized evidence, verified side effects, and one safe next action |
| After verified creation or update | For a single-path operation, show the verified title with Admin details and Self-enrollment, validating each independently. For bulk creation (more than one submitted path, regardless of partial success), show one Learning Catalog items-page link and omit per-path details/enrollment links. Enrollment URLs are not required for bulk completion. Apply Verified item navigation; retain per-path verified/incomplete/failed outcomes. Accepted initiation alone is not success |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Approval is absent or stale | Do not call mutation POST, PATCH, DELETE, lifecycle, section, nested-activity, or Data Loader write routes. The fixed read-only activity-title search remains a lookup with its declared input, target and access checks; it never authorizes a mutation |
| A live lookup value or target-specific DFF segment is absent | Do not infer it |
| Copy or user-facing upsert is requested | Do not invoke or synthesize that operation |
| A new activity lacks eligibility evidence | Do not use current membership or a submitted label as eligibility proof |
| A fingerprint exists | Do not describe it as ETag, If-Match, or atomic conditional-write protection |
| A write result is uncertain | Do not automatically replay the write |

## Task Nodes

Apply the [Run Book handoff contract](../../references/runbook-handoff.md)
when evaluating this resource. For Data Loader, refresh dependencies and
current-state evidence before artifact approval, not on later submission.
Missing execution evidence is a task blocker, not a prohibition on planning
the Run Book. Accepted initiation is in progress; verification continues through
automatic Data Loader status monitoring under the Learning contract. Direct REST exceptions retain
their own immediate pre-write checks and approval.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LPT.EXECUTION_GATE | decision | 6 | execution_gate | evidence_available->LPT.EVALUATE_RESULT;blocked->LPT.HANDLE_ERROR | LPT.ENFORCE_DESIGN | stop | A validation-only result or exact approved row set is ready for evaluation |
| LPT.HANDLE_ERROR | step | 8 | error_handler | disclosed->LPT.RETURN_ISSUES | none | stop | A row or grouped path is blocked by validation, dependency, lookup, design, approval, execution, timeout, or verification |
| LPT.RETURN_SUCCESS | terminal | 9 | terminal | none | LPT.EVALUATE_RESULT | stop | Every selected valid row is verified and row-specific results are available |
| LPT.RETURN_ISSUES | terminal | 10 | terminal | none | LPT.HANDLE_ERROR | stop | One or more rows or grouped paths cannot safely complete |

## Readiness evidence failures

A failed or incomplete role read, unknown custom-role inheritance, wrong principal,
wrong target or stale evidence is unverified, not proof of a missing grant. Report
missing only for an explicit denial or confirmed absent prerequisite. A successful
GET is read evidence only. Keep the exact affected scope and provider next action;
never grant security, change profiles, widen learner visibility or omit fields to
clear a blocker. See ../../references/preflight-contract.md.

Loader-access-only `assessed` is a disclosed compatibility outcome, not an error
or verified permission. It never overrides another blocker, an explicit denial,
or invalid supplied audit evidence; retain all exact-load approval gates.
