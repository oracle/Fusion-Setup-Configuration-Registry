# Topics Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| learningItemType | ORA_COMMUNITY | Create omits the shared root type and the target confirms the supplied Describe default | No; never substitute another item type | resolve_topic_runtime_values |
| learningItemSubType | ORA_TOPIC_COMMUNITY selected from natural-language task intent | Every create | No; always serialize explicitly after target lookup compatibility validation | resolve_community_parent_create |
| learningItemStatus | ORA_ACTIVE | Every parent create | No; confirm the current enabled Active lookup; do not offer Draft | resolve_community_parent_create |
| learningItemVisibility | Target-confirmed Open value | Create omits visibility and the proposal discloses the confirmed default | No; preserve an explicit supported user value | resolve_topic_runtime_values |
| Summary | Omit if optional; use the supplied title verbatim if the target requires a description | Create omits summary and generation is not disabled | Never replace authored text; disclose generated text in the final preview for approval | resolve_community_parent_create |
| User Group evaluation | Continuous | Required/Voluntary evaluation is omitted | Preserve explicit choices; omitted Continuous withdrawal defaults to Yes; Manager expansion remains Once | resolve_community_group_evaluation |
| Member contributions | Target-confirmed disabled value | Create omits the setting and the target supports the root contribution field | An explicit enable request may override only after capability, privilege, and impact approval | resolve_topic_runtime_values |
| Initial manager | Creator as system-populated manager | Create | No; disclose and verify the automatic relationship | read_topic_relationships |
| Category relationship | Standalone Topic | Create has no approved Category child row | An approved post-create Category relationship may be added through its confirmed route | |
| ORA_WLF_SS_CATALOG_SEARCH_MODE | Preserve the current effective value | Topic catalog-search behavior is being designed or tuned and no exact change is approved | Never change silently; use only the approved broader-recall, balanced-matching, or tighter-precision choice and verify representative searches | resolve_topic_profile_option |
| Batch failure scope | Block only the affected parent or child row | Some rows are invalid or unsupported | No; preserve valid independent rows for proposal | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TOP.APPLY_DEFAULTS | decision | 4 | apply_default | applied->TOP.ENFORCE_DESIGN;preserved->TOP.ENFORCE_DESIGN;blocked->TOP.HANDLE_ERROR | TOP.RESOLVE_REFERENCE | stop | Validated Topic rows omit only a documented, target-confirmed, disclosed default |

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
