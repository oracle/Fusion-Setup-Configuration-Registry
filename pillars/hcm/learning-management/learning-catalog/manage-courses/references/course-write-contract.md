# Courses write contract

Read for parent create/PATCH preparation, including activation and retirement.
This reference documents the course-local checker interface, not a new Fusion
API, loader format, or permission to execute. Other operations keep their existing
capability gates; copy is not encoded as POST by this checker.

## Evidence and limits

- Courses task behavior contract, packaged with this skill.
- Source reviewed read-only in ADE view gparuchu_bronze1 under
  fusionapps/hcm/components/hcmLearn. This is not proof of the deployed pod build.
- Under common/restModel/hcmLearnRestModel/adfmsrc/oracle/apps/hcm/learn/common/restModel/learner/applicationModule/rest/r13/,
  LearnerRestAM_LearnCourseLearningItemVOResources.xml:17 enables date-effective
  range validation for learningCourses (not learningCoursesV1).
- Under common/model/src/oracle/apps/hcm/learn/common/model/,
  items/courses/view/LearnCourseLearningItemVO.xml:199 declares date effectivity;
  lines 1687-1715 hide effective start/end dates from ordinary payloads.
  items/dateffective/LearnDateEffectiveHandler.java:108 uses AM effective date.
  items/learningitems/rules/LearningCatalogItemsPreCreateDefaultsRule.java:150
  defaults omitted status to Active: always send Draft explicitly on create.
- [Oracle date-effective UPDATE](https://docs.oracle.com/en/cloud/saas/human-resources/farws/Date_Effective_Update.html)
  requires RangeMode=UPDATE; omitted RangeStartDate defaults to context date.
- Observed prior loader activation failed without effectiveOf; a corrected
  explicit-date PATCH succeeded and Active/Public was read back. Stored date
  boundaries were not exposed. Default-date loader activation remains unverified
  until a separately approved live test; offline checks cannot certify it.

## Date policy

Normalize absent date, "today" and unqualified activation to effectiveDateIntent
current. Fusion chooses its context date when processing, normally server sysdate;
do not read the laptop clock or set a date context from a previous request.
Preview: **Effective on Fusion's current date when processed**. A load crossing
midnight follows this policy, rather than freezing the preview day's date.

An explicit calendar date is an ISO YYYY-MM-DD intent and must match the header.
Ask only for ambiguous dates or unresolved explicitly requested timezone semantics.
Do not silently add RangeEndDate/RangeSpan, correction mode, EffectiveStartDate or
EffectiveEndDate body values. A requested range/correction needs a separately
established contract and is blocked by this checker. Publish dates are independent.

For the supported loader route, retain RestAction=PATCH and effectiveOf in the
captured input. For an already-authorized Direct REST exception, the equivalent
is the Effective-Of header; this loader checker does not enable that exception
or automatically fall back to REST.

## Captured-input integration

New sessions use [the Course live-session workflow](session-workflow.md).
`course_capture.validate(request, facts, event)` applies
`validate_contract(value, captured=True)` to independently resolved business rows,
then compares them to Core's captured input and current all-section registration.
The final Catalog gate also requires all applicable business evidence. No execution
archive exists before Core approval, and no placeholder digest is allowed.

The following legacy evidence shape is retained only to investigate earlier
archive-based receipts. It cannot authorize a new session:

```json
{
  "environment": "synthetic-test-target",
  "artifactRef": "<actual SHA-256 of FINAL.zip>",
  "loaderContract": {
    "businessObject": "learningCourses",
    "environment": "synthetic-test-target",
    "evidenceRef": "current-core-preapproval-metadata-and-mapping-reference",
    "checkedAt": "<current timezone-aware ISO timestamp>",
    "expiresAt": "<timezone-aware timestamp within fifteen minutes>",
    "identityAttribute": "learningItemNumber",
    "operations": ["POST", "PATCH"],
    "attributes": ["learningItemNumber", "learningItemTitle", "learningItemStatus", "effectiveOf", "RestAction"]
  },
  "rows": [{
    "rowId": "course-1",
    "effectiveDateIntent": "current",
    "payload": {
      "learningItemNumber": "COURSE-SYNTHETIC-1",
      "learningItemStatus": "ORA_ACTIVE",
      "effectiveOf": "RangeMode=UPDATE",
      "RestAction": "PATCH"
    }
  }]
}
```

The agent derives attributes, identityAttribute (number or ID), operations and
evidenceRef from the current core loader registration/template/mapping evidence.
Normalize identity values to strings. Never treat example flags, user assertions,
or the reference text as live capability evidence. The checker cannot authenticate
evidence provenance. The historical artifact validator verifies the digest and
compares every parent row in the DAT/ZIP to the expected rows, in order. New
sessions instead compare every captured row to independently resolved intent;
persist only sanitized business evidence, not captured execution input.

Record row findings under CRS.VALIDATE_INPUT and mapping failures under
CRS.CHECK_DEPENDENCIES. Any BLOCKED result follows CRS.HANDLE_ERROR and prevents
approval/upload. Valid independent rows remain reviewable; excluding or correcting
rows requires cancellation, fresh capture and validation. Exit 0 and
ELIGIBLE_FOR_FURTHER_VALIDATION mean only these checks passed; finish target
values, privileges, business rules and Core's exact live-session approval. Do not
rerun this checker or refresh live metadata on later approval of unchanged input.

The default checker mode supports POST Draft rows and parent PATCH rows. A supplied
PATCH title must be a nonblank string (`PATCH_TITLE_REQUIRED`); omitting the
title keeps a sparse PATCH valid. Valid title text is preserved exactly.
For parent-only requests, every populated non-root section in any DAT/ZIP member is rejected with
`UNSUPPORTED_CHILD_ROWS`. Otherwise-valid header-only sections remain permitted
under the existing restrictions; they do not authorize child writes.
The [SPL/Event selection check](spl-eligibility.md) can pass independently.
The explicit association mode in [association and activation](association-and-activation.md)
permits only expected Activities POST rows after the separate mapping gate passes.
It never waives the parent-only boundary for a parent request.

The optional `create_with_activities` mode instead validates one numberless Draft
Course followed by eligible Draft/Active SPL additions or one existing eligible Draft/Active Event
addition. Core serializes the captured sections after approval. Both sections use
the same persisted CourseImportKey, resolved by the current LOCAL/PARENT
UserKeyAttrNames mappings. Import keys are loader routing fields, excluded from
the business REST attributes. See the bounded combined scope, initialization,
captured-input contract and generated-identity recovery in
[Course creation and association](association-and-activation.md#optional-generated-number-creation-with-existing-activities).

It checks mapped attribute names, not every value or business constraint; it cannot prove live
uniqueness, status transitions, child eligibility or reference access. Omit a
generated number instead of sending a blank number. Never serialize helper
envelope keys as Fusion attributes.

## Other pure helpers and remaining manual checks

The same module exports check_offering_defaults for normalized proposal values:
minimumCapacity, maximumCapacity, waitlistEnabled (boolean), waitlistCapacity,
price, currency, currencyResolved (boolean). These are business-check inputs,
not REST names. Derive them from target-supported mappings. Optional row
offeringDefaults invokes this helper; actual wire values still require the
remaining task behavior contract checks in ora_input_validation.md. Currency resolution is attributed
evidence, not an offline lookup. Always disclose inheritance and offering overrides.

For Copy execution use [Course copy](copy-course.md) and
`course_copy_workflow.py`. Its source-qualified snapshot and exact action-body
validation replace the previous manual effects/access gap. It does not use the
parent create/PATCH artifact checker or Data Loader session. For optional pure
copy design validation, call check_copy_proposal with sourceIdentity,
sourceTitle, newTitle, copyScope (nonblank definition/defaults/access/relationships
descriptions), and noAssignmentsContractVerified. This checks proposal completeness
only. Similar titles require a correction choice; this bounded implementation
requires a distinct new title. Block copy when effects or the no-assignment
contract are unproven. After copy, independently verify Draft and no copied
assignments; never infer zero from missing metrics.

approval_matches compares already captured exact envelopes containing environment,
artifactDigest and ordered rows (including date intent). It is a diagnostic
comparison, not core approval verification, freshness detection, or authorization.
Changing the date, row selection/order, target or artifact invalidates approval.
For current-date policy, passage of time alone changes none of those inputs.

verification_summary labels supplied processing/readback facts: Accepted or In
Progress remains IN_PROGRESS; only Succeeded plus matching status yields VERIFIED.
For copy supply copy_assignments_verified_absent explicitly; false blocks a
verified overall outcome. Date boundaries are a separate explicit fact, never
inferred from status, last-modified or publication dates. Failed/partial/unknown
outcomes are ISSUES and never schedule a retry. Use per-row evidence for partial
loads; do not erase successful rows because a sibling failed.

## Freshness limitation

The shared Run Book handoff requires loader checks before approval and prohibits
repeating live checks on later submission. task behavior contract CRS-AT-08 requires postapproval
freshness detection. These are not equivalent. Record CRS-AT-08 as a gap for
loader operations; do not advertise atomic protection or bypass the loader.
Known changed evidence requires a new proposal. Direct REST exceptions retain
their own immediate pre-write checks. Closing this gap requires separately
scoped shared-owner work, not a course-local override.

## Description intent and captured-input validation

`description_values(descriptionIntent)` is Courses-local and does not import
Self-Paced Learning code. `short_description`, `summary` and
`learningItemShortDescription` map to `learningItemShortDescription`;
`description`, `long_description` and `learningItemLongDescription` map to
`learningItemLongDescription`. Matching aliases are allowed; conflicting aliases,
unknown keys, null, blank and non-string values block. Preserve exact text and
independent short/long values. Omitted fields stay absent, never cleared.

Each expected row carries `descriptionIntent`, for example
`{"short_description": "A beginner course."}`, beside its complete string-valued
`payload`. Missing intent means no description columns. Explicit
`learningItemDescription` intake requires clarification of short versus long intent;
it is never writable. Do not infer that execution approval resolves this ambiguity.
Pipes, line breaks and NUL in description text block the current DAT serializer;
do not quote around them, rewrite, or truncate user text to make validation pass.

For supplied descriptions, `loaderContract.restAttributes` must contain each
writable field's current REST `type`, `updatable`, `allowChanges` and explicit
`creatable` when available. Carry known `maxLength`/`precision` and registered
`DataLength` as `loaderLength`. Require mapping in root `attributes`, derived from
the intersection of live registration and UCM template fields. Validate operation
support separately. Unknown or contradictory metadata blocks; do not invent a
CLOB length when none is exposed. Known limits are enforced without truncation;
markup/URL safety remains with the existing task rules, not this structural checker.

`validate_contract(value)` and `validate_artifact(value, content)` retain historical
contracts for callers and investigation. `captured=True` requires no artifactRef
and rejects an archive reference. New sessions validate only Core's captured event,
never reread files, and preserve exact ordered payload/description/date semantics.

Record actual input findings under CRS.VALIDATE_INPUT, metadata findings under
CRS.CHECK_DEPENDENCIES, and complete captured-input/business validation under
CRS.ENFORCE_DESIGN. Preserve `execution_approval_ready=true` and every applicable
gate; `authorizesExecution` remains false. Corrections require cancellation,
fresh validation and Core's single new approval. No postapproval refresh or replay.

During declared post-load readback, compare explicit short/long text exactly and
assess derived plain text separately because HTML stripping can change it. Do not
claim success from load initiation or automatically repair mismatches.

## Description source evidence and deployed limitation

Requirements version 10, updated 2026-09-28, Courses requirements 3-4 and Field and reference
validations distinguish short summary and long description:
internal source retained in project evidence

Read-only ADE review in `gparuchu_bronze1`, relative to
`fusionapps/hcm/components/hcmLearn/common/model/src/oracle/apps/hcm/learn/common/model/`:

- `items/courses/view/LearnCourseLearningItemVO.xml:2738-2742` maps plain description
  to the translation entity's `Description`; lines 4432-4440 and 4464-4472 expose
  separate long/short string attributes.
- `items/courses/view/LearnCourseLearningItemVORowImpl.java:3903-3914` writes long
  description through `DescriptionLong`; lines 3947-3949 write short description
  through `setDescriptionShort`.
- `LearnLearningItemTranslationDEOImpl.java:382-412` strips HTML from long description
  and sets plain `Description`; its short-description setter is separate.
- `items/learningitems/rules/LearningCatalogItemsCommonCreateUpdatePayloadRule.java:64-83`
  has its nonpostable list commented out. This source does not prove the deployed
  rejection path or deployed build equivalence.

Controlled Courses request 22913 on 2026-09-29 imported one row but loaded zero,
with one failure: `Attribute learningItemDescription not updatable.` Live Describe
had advertised that field as writable, and it appeared in the loader template.
This confirms the deployed restriction despite metadata; it does not certify a
short-description create. The corrected mapping still requires a separately
approved load and exact readback. Preserve original failed artifacts and diagnostics.

## Registration boundary follow-up

See [date-effective loader evidence](../../references/date-effective-loader-boundary.md).
The REST `Effective-Of: RangeMode=UPDATE` contract is distinct from registration
support for loader `effectiveOf`. Require current registered attributes and
template columns before preparing a PATCH; historical successes do not establish
capability on a different registration.

## Numberless parent-only completion

[Parent-only creation](parent-only-create.md) integrates current exact-title
readiness, immutable parent bytes and post-load technical identity verification.
The functional-owner uniqueness clarification replaces the successful-loader-row
identity dependency for this bounded route. Existing association/combined and
numbered-parent contracts remain unchanged.

For bounded Draft field updates, follow [the field update contract](field-update.md).
The actual wire-field guard uses fresh baseline counterparts, and final-byte
validation/readback bind all unchanged supported defaults and descriptions.
