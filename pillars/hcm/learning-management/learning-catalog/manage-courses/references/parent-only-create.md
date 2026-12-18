# Parent-only Course creation and generated identity

Use the [Course live-session workflow](session-workflow.md); historical acceptance does not certify this migrated route.


Status: implemented; parent-only live acceptance passed on 2026-10-09 in the
recorded test environment (CRS-LV1-01, Course OLC487140). Scope: one new numberless
Draft/Public Course without activities, using the existing Data Loader route.
This dated scenario does not certify other targets or broader required behavior.

## Functional contract and provenance

On 2026-10-09 the functional owner confirmed that Fusion rejects duplicate Course
titles. This invariant enables the bounded recovery route. It replaces the earlier
requirement for a successful loader row containing a generated key; it does not
assert that the loader now returns that key. Requirements v10 described a likely duplicate
title as a warning. Preserve that historical source and record this clarification
separately. If target behavior contradicts uniqueness, reopen CRS-PREP-01.

The exact Course owner query was supplied on 2026-10-07 for the existing
[Learning Path activity resolver](../../manage-learning-paths/ora-resource/ora_reference_lookups.md).
Use GET /hcmRestApi/resources/11.13.18.05/learningCourses with query parameter
q=learningItemTitle='Exact Course Title', encoded by the core client. This route
does not use the Learning Path selector or a status filter. Current Describe must
advertise collection GET and queryable learningItemTitle. Request learningItemId,
learningItemNumber, learningItemTitle and learningItemType, limit 100, advancing
offset by count until hasMore=false. Require consistent offset/count/limit/hasMore,
distinct positive IDs and nonblank numbers. Bounds are 20 pages and 30 seconds;
the unchanged shared transport also has a per-request deadline. Incomplete pages,
non-exact titles or wrong types remain unresolved. Zero accessible matches do not
prove global visibility; Fusion enforces uniqueness when the create is processed.

Preserve case, punctuation and Unicode. Apostrophes, backslashes and control
characters currently block this route until their escaping contract is qualified.

On 2026-10-09 the functional owner also confirmed that an Active default CAP
is usable for this Draft Course create without completed CAP processing. Retain
its observed processing status separately. This is a usability rule for this
create, not evidence of processing completion or a change to the CAP workflow.

## Preparation and approval

1. Retain task=manage-courses, operation=create, row_id, environment, host,
   principal, runbook_ref, cap_number and inputs. Inputs contain learningItemTitle,
   learningItemType=ORA_COURSE, learningItemStatus=ORA_DRAFT,
   learningItemVisibility=PUBLIC or PRIVATE and learningItemCatalogProfileNumber. Optional
   short/long descriptions retain exact text. Expanded fields follow
   [field validation](field-update.md). Omit learningItemNumber for generated
   numbering or supply one exact custom number; require current finder/LOCAL
   mapping and zero exact-number matches. No loader controls or activities belong
   to this single-Course request; the batch wrapper combines creates into one preview, approval and load while
   retaining independent item validation and results.
2. At CRS.CHECK_DEPENDENCIES use resolve_course_parent_identity_recovery through
   catalog_foundations.collect. course_parent_create.applies derives applicability
   from intent, regardless of omitted/false scope flags. Verify independent Course
   read access, current create mapping and a complete zero-match title baseline.
   An existing title blocks; never create anyway, rename or update automatically.
3. Complete current business evidence and all-section registration, then start
   `course_session_runner` with the selected source and exact task context.
   The final gate compares Core's captured rows to independent Course intent.
4. Display Core's unchanged preview and obtain its one exact approval. Keep the
   retained process alive. Core serializes only after approval. The generated-number
   source omits learningItemNumber and learningItemId; a supplied custom number
   must match independent readback. Accepted submission is followed by automatic
   monitoring, independent readback and search verification unless submit-only
   or stop was requested.

## Result evaluation

After creation verification, continue through [search verification and conditional
indexing](search-and-indexing.md). Include the conditional job in the original
approval preview. Draft and Private status remain unchanged; administrator search
does not establish learner publication or audience access.

At CRS.EVALUATE_RESULT invoke read_course_parent_creation using Catalog-level
scripts/course_parent_readback.py:

- The live runner's `course_submission` version 1 binds the original validation
  time, baseline fingerprint, business intent and accepted Core receipt. Historical
  `bind_submission` remains available only to investigate legacy archive evidence.
- `course_load_result` requires the same receipt, complete Core diagnostic evidence,
  successful processing stages and the exact expected object/line counts (one
  parent for a single create; aggregate counts for a validated creation batch).
  Counts never identify a generated Course. Missing or malformed counts remain unresolved.
- collect(request, baseline, submission, load, evidence, reads) uses fresh
  request-bound identity and independent Course read access through FoundationReads.
  Keep the pre-create baseline historical; never renew its timestamp. Only a matching
  Succeeded load with total=1, loaded=1, failed=0 and successful provider exit permits
  completion reads. Repeat the complete title query and require one result, resolve
  its generated number through findByLearningItemNumber, follow its returned self
  link and compare both IDs/numbers. Follow the returned activities link and read
  all pages to establish empty membership.
- assess(request, baseline, submission, load, observed) separately reports
  load_outcome, identity_resolution, field_verification, activity_verification and
  errors. Identity source is fusion_enforced_unique_course_title_20261009. Compare
  every approved field, independently including short and long descriptions.
  Derived learningItemDescription is reported separately with no invented expected
  value; it never substitutes for either approved description.

Accepted/In Progress stays IN_PROGRESS. Failed, partial, unknown, wrong-load or
wrong-binding outcomes cannot become VERIFIED from matching fields. Missing,
multiple, inaccessible or conflicting identities stay unresolved. Missing/changed
fields and nonempty/unknown membership prevent completion. Preserve observations
and resume reads for the existing submission without automatic recreation.
Existing combined SPL/Event recovery remains unchanged.

## Private visibility

Use [Course catalog visibility](catalog-visibility.md) for Open/Private business
Scope intake and the independent Specialization/Community override choices.
Preserve the two parent flags through capture and verify every supplied value,
including explicit `N`, after processing. Combined existing-item creation accepts
the same optional override flags with its existing activity gates.

Private creation uses the same parent POST, generated/custom-number guards,
current target mapping, CAP owner reads, independent permissions, DFF checks,
Core capture and single approval as Public creation. The combined existing-item
route also accepts Private visibility and retains every SPL/Event eligibility
and parent-link check. Never create Public first as a substitute for a Private
request.

Setting `learningItemVisibility=PRIVATE` does not request audience creation,
association, or learner access verification. The inferred `private_audience`
scope flag alone must not block this parent field. Explicit audience inputs
require the separate [audience-only workflow](private-audiences.md) after parent
creation and verification, regardless of false or omitted scope flags; a CAP administration relationship is not learner
membership. Tell the user that no learner audience is configured by this load.

The Active system-default CAP usability rule applies to a Draft create with
either visibility. Retain the observed CAP processing status and all existing
scope/access gates. Custom Everyone and Contributors only CAPs use the exact
Active, successfully processed owner response and independent access checks in
[CAP integration](cap-integration.md); the default processing exception does not
apply to them. Explicit negative findings remain blocking. Readback must compare
the exact approved CAP and visibility. A Public
result for an approved Private create is a mismatch, even after a successful load.

Reviewed 2026-10-22: Oracle's current
[catalog creation guidance](https://docs.oracle.com/en/cloud/saas/talent-management/falct/create-learning-for-your-oracle-learning-catalog.html)
describes catalog visibility and access-group rules separately. Target-scoped
Course metadata and the existing visibility maintenance contract supply the wire
field/value contract; public documentation does not certify this loader or target.
Fresh live acceptance is still required before claiming a target
result; historical Draft/Public acceptance above remains scoped to Public.

## Acceptance

CRS-LV1-01 closes only after fresh prerequisites,
exact approval, one successful load and independent identity, description and
empty-membership readback. Verify the query/response contract on the target before
that load. No shared-core, backend, profile, permission or public API changes.
