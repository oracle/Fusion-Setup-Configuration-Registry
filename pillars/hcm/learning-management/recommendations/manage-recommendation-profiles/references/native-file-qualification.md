# Native FILE qualification decision

Recommendations currently prepares inline native files through Core Data Loader.
The criteriaId LOCAL/PARENT text-linkage checks protect that temporary-key design;
they are not established as a requirement for every possible native-file route.
Keep those executable checks until a replacement route is independently qualified.
Do not substitute a sibling's mapping rows.

Both linking attributes must advertise their actual source-key storage:
`profileCriteria.criteriaId` is `ORA_SURROGATE_KEY` / LOCAL and
`personListAttachment.criteriaId` is `ORA_PARENT_SURROGATE_KEY` / PARENT, with
`AttributeDatatype=ORA_VARCHAR`. New preparation uses `F` plus 16 hex characters
(17 total); both declared lengths must accommodate it. The 20 November FaaS4
metadata read returned length 18 on both columns. No registration change is needed
to accommodate this new token. The source key is never a generated business ID.

Old `REC_FILE_` plus 24-hex captures remain recognizable only with their exact
original linkage and at least 33-character capacity. They are not truncated or
migrated. Existing proposal section fingerprints change when regenerated, so
rebuild the proposal and obtain a fresh Core capture/preview/approval; never reuse
an old approval for new keys. Actual capture rechecks both storage columns.

For new 17-character keys, raw exclusion rows are optional, following Assignment's safe text-key pattern. Missing public flags mean unknown, not failed. Exposed
payload flags and any supplied raw rows must establish N; contradictory, empty,
partial or malformed evidence blocks. Legacy 33-character captures still require
raw exclusion evidence. A nonnumeric key cannot silently become a numeric business
identity; if the loader sends it to an incompatible business field, retain the
actual failure and original receipt rather than retrying with a number.

This compatibility check does not prove a successful target upload or release
other native dependency gates. Saved attachment metadata still needs an independent complete read. Complete effective membership is a separate
diagnostic; its absence does not block a controlled saved-list/file creation test.
Never report that diagnostic as passed from file persistence or a caller flag.

## Alternative: create criterion, then attach using generated identity

Communities implements this pattern in
`learning-catalog/scripts/community_file_membership.py`: create a FILE criterion
without an invented criterion ID, read back exactly one new criterion and its
destination ID against a complete baseline, then PATCH the real criterion with
a nested attachment POST. Both stage mappings are preflighted before stage one.
Its `effectiveOf` requirement belongs to Communities and must not be copied
into Recommendations without a Recommendations contract.

Recommendations has supporting but incomplete evidence:

| Compatibility question | Evidence and conclusion |
| --- | --- |
| Can the backend allocate the attachment source identity before receiving bytes? | Captured `AttachmentRecommendationsHelper.process` generates and assigns `criteriaSourceId`; `PersonListCriteriaHelper.validateCriteriaData` performs no checks. This supports feasibility, not successful empty-criterion persistence. |
| Can an attachment use the existing destination identity? | The attachment helper uses `Pk1Value` to create the assignment-destination attachment row; the captured VO link connects the parent attachment key to that value. This supports the relationship model, not target acceptance of a second loader operation. |
| Does it eliminate the reason for temporary-key exclusion? | A design that omits invented IDs on create and uses verified generated IDs for stage two avoids that specific collision mechanism. Other payload and action requirements still apply. |
| Is the inter-stage lifecycle safe? | Unqualified. Establish whether saving the fileless criterion initiates processing, what an incomplete file criterion does, and whether later attachment is processed correctly. Do not infer a hold from future dates or invent a draft status. |
| Does the current Recommendations workflow allow this? | No. Profile maintenance excludes attachment mutation. The candidate needs its own declared two-stage contract and Core captures, approvals, partial-outcome handling and readback. |

The helper captures are from local merged artifacts without a build/release
identity. Indexed source is not proven to match the target environment. Neither
source evidence nor Communities' implementation is live qualification for
Recommendations.

Qualification order: establish lifecycle safety and supported child actions;
preflight both stage registrations and observation capabilities; prepare separate
Core previews with stage two bound to observed generated IDs; perform an approved
bounded trial; verify preserved baseline, linked bytes, processing and membership.
Stop on ambiguous identities or partial outcomes without replaying stage one.
Evaluate this candidate before requesting hidden-flag changes as the sole remedy.

### Lifecycle qualification finding

Bounded inspection of the local merged `RecommendationProfilesEOImpl` establishes
an automatic-processing path in that artifact: `validateRecommendationProfiles`
calls `updateUploadSource`; `afterCommit` can call `submitJob`, which submits
`WlfRecommendationsJob` ("Process New Recommendation Profile") and records its
request ID. `RecommendationCriteriaEOImpl.processBeforeUpdateRules` calls
`updateRecommendationProfile`, which reaches the profile's `updateUploadSource`.
These are concrete reasons not to assume a quiet interval between loader commits.
They do not establish that every criterion-only update submits a job.

The inspected `RecommendationsUtil.skipRecommendationProfileProcess` tests
`AdditionalInfo.isGDAChildProfile` for `y`/`Y`. This is a specialized child-profile
condition, not evidence of a supported general processing hold. Do not inject
that property or use internal `setIsSubmitEssJob` as an exposed client contract.

Qualification therefore remains blocked before live writes: establish, for the
target build, either supported deferred processing or safe incomplete-criterion
handling plus a reliable processing trigger after attachment. Also establish
second-stage child-action acceptance and receipt-bound observation. The available
merged artifacts have unknown release provenance; their lifecycle evidence is a
risk finding, not proof that the target rejects the two-stage design. No existing
working flow or exclusion guard is changed by this assessment.

## Why the sibling flows differ

Assignment's [person-file source contract](../../../learning-assignment/references/person-file-source-contract.md)
documents a permanent-ID collision from a supplied staging key and subsequent
successful corrected-registration verification. Its explicit payload-exclusion
check addresses observed behavior, not a generic feature requirement.

Audience's [participant attachment contract](../../../learning-audience/references/participant-person-attachments.md)
states that inline document handling failed live and remains unqualified. Its
less strict local metadata validator is not proof that payload exclusion is
unnecessary. Its deferred-upload trial still retains loader staging keys.
CAP uses a separately declared nested REST create following a verified transfer;
that bypasses loader staging for CAP, not the Recommendations workflow.

Current indexed DataLoaderAMImpl.java revision 99 (header 12 November 2026)
separates staged relationship keys from payload fields. Explicit POST preserves
supplied IDs (10380–10405); ADF REST payload assembly/serialization honors
includeInPayload (8159–8189, 11702–11739). Registration maps N to excluded and
H to a header, so H does not establish a staging-only value (13745–13788).
Automatic nested-parent omission at 11482–11498 belongs to BOSS. Recommendations
is ADF_REST; do not borrow that behavior. Indexed/deployed correspondence remains
unverified. Retain current target qualification separately from source reasoning.

## Phase boundaries

Before preview require qualified current registration, resolved input identities
and supported methods for receipt-bound configuration and file observation. Do not
require results for a not-yet-created profile. Keep exact bytes and schema in the
existing Core capture/approval flow. After accepted submission, verify generated
identities, linked attachment metadata and processing through the declared readers.
Returned bytes must match; omitted bytes remain explicitly unverified. Complete
effective membership and delivery remain separate unavailable/unverified diagnostics
unless explicitly requested and independently observed. Missing required creation
readers are pre-submit capability blockers; missing or mismatched
post-submit observations are incomplete/failed acceptance, never a reason to replay.

The existing native dependency registry remains blocked because these capability
contracts are not yet all qualified. This document does not release execution or
add a REST, database, validation-job or upload fallback.
