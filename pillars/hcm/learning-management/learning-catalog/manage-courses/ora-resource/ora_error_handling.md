# Courses Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| New-child eligibility or exclusivity is unavailable | Use the existing SPL/Event selector where applicable; block affected additions and preserve every candidate finding |
| Selector returns no exact SPL/Event match | Block with selection eligibility not established; do not infer whether Course, Path, enrollments or access caused exclusion |
| Selector identity, status, pagination, target or freshness is unresolved | Return unverified with sanitized diagnostics; do not treat incomplete reads as zero matches |
| Selector succeeds but association is requested | Require current Course LOCAL/PARENT key roles, verified Draft/Active membership and applicable impact and exact captured child-input validation; unresolved or unsupported association remains LC-ASSOCIATION |
| Person, instructor, facilitator, lifecycle, assignment, lookup, or approval evidence is unresolved | Stop the affected row before mutation and identify the exact gate |
| Instructor serialization is not authoritative | Stop that default-instructor mutation; do not derive it from read-only details |
| A row or current-state fingerprint changes after preview | Invalidate approval and rebuild the affected preview |
| A write outcome is uncertain | Do not retry; reconcile through the confirmed read route first |
| A documented change request times out | Return the operation, sanitized process identity, last status, elapsed time, and next-check guidance |
| Readback differs from the approved preview | Report partial or failed verification without claiming success |
| Applicable profile evidence is missing, wrong-scope or stale | Block the dependent operation; report the exact code, trigger, scope and missing evidence; do not invent values or prompt for already-satisfied options |
| CAP is readable but contributor authorization or learner audience is unverified | Retain the unresolved access gate; CAP identity validation does not establish contributor privileges or private learner access |
| An exact loader artifact was already approved through core.data-loader | Consume the loader approval for that unchanged artifact once; do not ask for a duplicate parent or task approval |
| An operation has only offline acceptance evidence | Report the recorded capability classification and remaining target checks; do not claim live certification |
| Learner-assignment reconciliation is required but unsupported or unapproved | Stop the dependent mutation with LC-RECONCILE; preserve current assignments and history. Readback and polling do not satisfy reconciliation |
| Private audience or another requested reference lacks a contract | Return the missing audience-only or reference prerequisite; preserve receipts and existing members; removal/replacement and uncertain-write replay remain blocked |
| Only a title is supplied and the task title-search contract is unverified | Return BLOCKED_CONTRACT with backlog LC-TITLE and request a number or ID; accept the business intent without inventing a query |
| A documented title search returns multiple candidates | Request explicit selection, resolve its technical identity, and rebuild the preview; never take the first match |
| Course-local checker returns BLOCKED | Stop before approval/upload; report row-specific input or mapping issues, preserve independent valid rows, rebuild and validate the final selection after corrections |
| Effective-Of is rejected during processing | Report date-effective contract failure and verified side effects; do not retry, silently change dates or fall back to REST; correction needs a revised artifact and approval |
| Loader initiation is accepted | Report accepted submission and automatically start 30-second status checks for up to 30 minutes, with the announced stop option and same-receipt resume; explicit submit-only skips the loop |
| Status matches but effective-date boundaries are hidden | Report verified status separately from submitted date policy; stored date boundaries remain unverified |
| Copy status is Draft but assignment absence is unverified | Do not report copy fully verified; request supported assignment evidence and preserve the new identity for follow-up without replaying copy |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Required input, approval, person, resource, live value, assignment impact, or documented lookup is unavailable | Supply or resolve the named blocker |
| UNSUPPORTED | Parent/activity delete, user-facing upsert, or child mutation without eligibility evidence is requested | Select a supported operation or defer the affected row |
| FAILED | Validation, execution, polling, or verification fails | Review sanitized diagnostics before another attempt |
| ALL_GOOD | Approved Course rows and their readback are verified | Return row-specific results and the completed run record |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before mutation | Exact environment, course identity or create key, operation, selected rows, defaults and relationship effects, preview fingerprint, and approval status |
| On failure | Failure class, affected row, current rule, sanitized evidence, verified side effects, and one safe next action |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Approval is absent or stale | Do not call business-object POST, PATCH, copy, lifecycle, activity, or Data Loader write routes; the declared fixed selector POST is read-only |
| A new child lacks eligibility or exclusivity evidence | Do not treat current activities or a submitted label as proof |
| Instructor serialization is absent | Do not manufacture courseDefaultInstructors from readback details |
| Parent delete, activity delete, or user-facing upsert is requested | Do not expose or invoke it |
| A live value or target DFF segment is absent | Do not infer it |
| A fingerprint exists | Do not describe it as ETag, If-Match, or atomic concurrency protection |
| Loader preview is unchanged but time has passed | Do not silently freeze current-date intent to the old preview date or add a second date approval; the disclosed policy is Fusion's date when processed |
| A write result is uncertain | Do not automatically replay the write |

## Task Nodes

Apply the [Run Book handoff contract](../../references/runbook-handoff.md)
when evaluating this resource. For Data Loader, refresh dependencies and
current-state evidence before live-session approval, not on later submission.
Missing execution evidence is a task blocker, not a prohibition on planning
the Run Book. Accepted loads enter automatic status monitoring every 30 seconds
for at most 30 minutes and then perform declared readback, unless submit-only
was requested. Honor stop requests; resume the same receipt without resubmission.
Existing separately declared Direct REST exceptions retain their own gates;
these Course extensions add no Direct REST fallback.

CRS-AT-08 remains a loader compliance gap: preapproval snapshots do not detect
unobserved postapproval changes. Known changes invalidate the affected approval,
but do not claim a fresh execution-time check or bypass the shared handoff.
See the course-local task behavior contract coverage reference for the shared-owner follow-up.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRS.EXECUTION_GATE | decision | 6 | execution_gate | evidence_available->CRS.EVALUATE_RESULT;blocked->CRS.HANDLE_ERROR | CRS.ENFORCE_DESIGN | stop | A validation-only result or exact approved row set is ready for evaluation |
| CRS.HANDLE_ERROR | step | 8 | error_handler | disclosed->CRS.RETURN_ISSUES | none | stop | A Course row is blocked by validation, dependency, lookup, design, approval, execution, timeout, or verification |
| CRS.RETURN_SUCCESS | terminal | 9 | terminal | none | CRS.EVALUATE_RESULT | stop | Every selected valid row is verified and row-specific results are available |
| CRS.RETURN_ISSUES | terminal | 10 | terminal | none | CRS.HANDLE_ERROR | stop | One or more Course rows cannot safely complete |
| CRS.RETURN_ACCEPTED | terminal | 11 | terminal | none | CRS.EVALUATE_RESULT | stop | Core accepted this receipt; submit-only, stop or an unresolved continuation defers remaining processing and verification without replay |

## Search and index follow-up outcomes

After creation, apply [search verification and conditional indexing](../references/search-and-indexing.md).
Keep Course creation verification, ESS processing and specialist search separate.
Already-searchable Courses skip ingestion. Missing, denied or incomplete search,
unknown job/privilege findings, ambiguous active jobs and stale/mismatched consent
block the index follow-up without replaying Course creation. A qualified pending
search may consume the exact conditional ESS approval disclosed before the load.
Poll through Core every 30 seconds for at most 30 minutes with interruption;
timeout/stop retains the same job ID and last status for explicit resume. Search
still pending after ESS success requires further reads, not automatic reingestion.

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

Description mapping, metadata or final-byte failures block approval. Retain the exact
short/long intent and original failed archive; a corrected artifact requires fresh
validation and exact approval. Do not retry a failed load automatically or treat
a Describe writable flag as overriding a known runtime rejection.

## Loader mapping diagnostics

An unresolved `effectiveOf` column is a pre-submission loader-mapping failure.
It is not a REST PATCH rejection. Preserve the unsupported-mapping gate and
route the registration/template correction to the FSCR registration and Fusion
Data Loader metadata owners. See [the transport boundary](../../references/date-effective-loader-boundary.md).
Do not silently omit the instruction, add an unconditional field exception,
or substitute direct REST. A corrected artifact needs fresh validation and approval.

## Association and activation failures

Parent-only creation uses read_course_parent_creation and
[its unique-title recovery contract](../references/parent-only-create.md).
Missing query support or incomplete baseline blocks preparation. After loading,
keep load outcome, identity resolution and field verification separate. Missing,
multiple or conflicting identities never trigger recreation. A failed or uncertain
load cannot become verified from a title match. Keep short/long description
differences separate from derived plain text and preserve the existing receipt.


A passing selector does not authorize association. Apply the [bounded contract](../references/association-and-activation.md)
and preserve candidate findings and the immutable failed archive. Missing or wrong
parent/local key roles, an unexpected row, or combined work outside the bounded create_with_activities mode blocks preparation. Generated Course identity must come from exact selected SPL/Event owner parent fields and exact Course resolution. If unresolved, reconcile without replay. Preserve successful components; repair missing associations only through separately approved child-only bytes.
Activation requires its own permission evidence; update access alone is insufficient.
Unknown assignment counts and owner content readiness block; required reconciliation
retains LC-RECONCILE. No child is activated implicitly. Failed or uncertain processing
never schedules a replay; reconcile membership and status through their declared reads.

## Bounded field updates

At CRS.EVALUATE_RESULT, bounded field updates use `course_field_readback.bind_submission`, `collect` and `assess`. Load, identity, changed fields and omitted fields have independent outcomes. Resume reads against the same submission on uncertainty; never replay PATCH.
See [the field update contract](../references/field-update.md).

Current Course extension behavior and remaining blockers are defined in the
[capability matrix](../references/capability-matrix.md) and
[field maintenance contract](../references/field-update.md). Apply these conditions
under this file's existing task nodes; no additional transport or approval owner is introduced.

## Course CAP replacement

CAP selector, processing, mapping or authority failures block the affected update before approval. Retain the current and requested CAP in the approved business record, not raw transport diagnostics. Readback access loss or a CAP mismatch never authorizes replay; use the existing receipt and [CAP replacement recovery](../references/cap-replacement.md).

## Private CAP-only preservation

CRS-PRIVATE-CAP-ONLY is input validation; CRS-PRIVATE-CAP-QUALIFICATION is a capability/catalog blocker owned by maintainers. Readback failure or lost access never authorizes replay. See [Private CAP replacement](../references/private-cap-replacement.md).


For multiple new Courses, follow [creation batches](../references/batch-and-monitoring.md):
complete all requested items before one combined preview, one Core approval and
one Data Loader submission. Keep independent validation, parent/activity links and
verification for each item. Unresolved members block the complete preview until
corrected or explicitly removed from scope; partial success never authorizes replay.

## Course Copy execution

For Copy, use the [source-qualified Copy workflow](../references/copy-course.md)
and its separate live approval session. Its copy snapshot owns exact action
parameters, source/destination scope, title baseline, current route qualification
and fixed copy effects; parent PATCH and Data Loader capture checks do not apply.
No source activities or learner assignments are copied. Preserve uncertain
attempts because the server can commit the Course before profile copying fails.

## Additive Course audience load

For Person, User Group or mixed additions, use `course_audience_load.py` and the
[Private Course audience contract](../references/private-audiences.md). This supersedes backlog-only guidance for additions.
Resolve the exact Private Course, Course update permission and current CAN_EDIT
hint separately from CAP scope. Use an exact audience-create allow audit or the
source-backed role mapping when available; otherwise disclose unverified write
privileges through the Course-only Fusion-enforcement assessment. Invalid audits,
explicit denials, failed reads and unresolved identities still block. Validate only the missing standalone audience rows through Core,
obtain its one live approval, retain the receipt and verify all preexisting and
selected memberships. Unsupported removals/replacements remain blocked.
