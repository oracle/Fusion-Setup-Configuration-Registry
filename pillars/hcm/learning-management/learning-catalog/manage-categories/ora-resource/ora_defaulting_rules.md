# Categories Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| learningItemType | ORA_COMMUNITY | Create omits the shared parent type | No; this does not replace Category subtype validation | |
| learningItemSubType | ORA_CATEGORY_COMMUNITY selected from natural-language task intent | Every create | No; always serialize explicitly after target lookup compatibility validation | resolve_community_parent_create |
| learningItemStatus | ORA_ACTIVE | Every parent create | No; confirm the current enabled Active lookup; do not offer Draft | resolve_community_parent_create |
| learningItemViewModeESS | Current confirmed Open value | Create omits visibility | No; disclose the code and meaning in the proposal and never widen visibility silently | resolve_category_field_values |
| Summary | Omit if optional; use the supplied title verbatim if the target requires a description | Create omits summary and generation is not disabled | Never replace authored text; disclose generated text in the final preview for approval | resolve_community_parent_create |
| User Group evaluation | Continuous | Required/Voluntary evaluation is omitted | Preserve explicit choices; omitted Continuous withdrawal defaults to Yes; Manager expansion remains Once | resolve_community_group_evaluation |
| ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD | Preserve current effective value | Unified listing/CAP administration does not apply, or an applicable value change is not exactly approved | No; Site Y may be proposed only after applicable CAP validation | resolve_single_catalog_listing_profile |
| ORA_WLF_SS_CATALOG_SEARCH_MODE | Preserve current effective value | Category catalog search is not being designed/tuned, or no exact change is approved | No; never infer a new value from general search intent | resolve_category_search_mode_profile |
| Featured dates | No start and no end | Parent or Topic association dates are omitted | Yes; accept a valid start, or valid start/end pair | |
| Initial manager | Authenticated creator as system-populated manager | Create | No; display the relationship and preserve at least one active manager | |
| Batch failure scope | Block only the affected parent or child row | Some rows are invalid or a child capability is unavailable | No; preserve valid independent rows and stable row IDs | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CAT.APPLY_DEFAULTS | decision | 4 | apply_default | applied->CAT.ENFORCE_DESIGN;preserved->CAT.ENFORCE_DESIGN;blocked->CAT.HANDLE_ERROR | CAT.RESOLVE_REFERENCE | stop | Validated profile decisions and Category rows preserve or apply only documented, disclosed safe defaults |

## Shared create contract

For parent creation, use the shared executable contract: plain-text summary maps to learningItemDescription (source limit 4000, tighter live limits apply); never write communitySummary. Named IDs, numbers, effective dates and audit attributes are server-generated. Official contributions use Y/N; Topic enablement needs current capability evidence; Categories exclude contributions. A supplied CAP requires administration_context or association intent. Context does not write an association; unsupported requested association blocks full-request readiness. Needs Processing and UI profile absence alone are not REST parent blockers. Authorization delegates to the task-local early preflight: functional access and object scope remain required; loader access alone may be assessed under the documented compatibility policy, with unverified grants disclosed and all other approval gates retained. CAP runtime policy is unchanged. Deployed DFF requirements and complete intended payload are checked before preparation. Creator-manager assignment is attempted after commit and requires separate readback.

See [shared evidence and executable interface](../../references/community-create-contract.md).


## Association add/remove validation route

For existing-parent learning-item or Category-to-Topic/Official association requests, use the
[shared association workflow](../../references/association-workflow.md). Its
strict input excludes parent edits, profile changes, UI setup, dates, memberships
and other child operations. Apply this resource's association rules through that
adapter; unselected parent-create and UI/profile rules are not triggered.
The adapter records source-specific validation evidence before Task Hook preview.
A passed preparation rule means validation passed; upload, approval, process
completion and association readback remain pending and must not be reported as
completed. New rule resources block until their evaluator coverage is added.

## Combined creation

For create-with-associations, follow [the combined contract](../../references/combined-community-create-contract.md) and its task-owned evaluator. Require the complete parent/child request, source-backed LOCAL/PARENT staging mapping, current creation access, exact immutable approval, and separate parent/child readback. No existing-parent manager assertion or automatic fallback applies.

Initialize a loader-only TopicImportKey once and persist it before reads. This key is not a business number or retry guarantee. Fusion assigns the parent number; never send a blank or synthesized learningItemNumber in generated mode.

Supported individual member and manager operations use the dedicated session evaluator in `community_membership_live.py`, following [Community membership workflow](../../references/community-membership-workflow.md). Each operation remains limited to its own source evidence, role safeguards and Data Loader mapping; association rule results cannot substitute for membership validation.

Apply the shared [association target contract](../../references/association-workflow.md#target-format-and-hierarchy-contract) for owner/catalog format mapping, subtype compatibility, qualified title discovery and retained child-content checks. New Self-paced Learning and Category-to-Official requests use disclosed parent-first staging. Unqualified title search requires exact number/ID selection.
