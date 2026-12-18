# Performance Templates read-only REST field reference

This reference explains read-only resource ownership and field mappings.
The task permits only read-only REST; creation and updates use validated FSM
import through core.data-loader, including all template-owned child records.
Related prerequisites use the explicit owning-task routes in
[Dependency orchestration](performance-templates/SKILL.md#dependency-orchestration);
the template adapters cannot create or update them.
The target API exposing a mutation never enables it in this workflow. Validate supported read operations and fields against fresh Describe metadata
from the configured environment. Validate write columns, required values, and
defaults against the exported FSM schema and task rules. UI behavior and effective privileges must be
verified for the target release; this reference does not replace those checks.

## Resource and child ownership

The backend declares `talentPerformanceTemplates` as unlisted. Its availability
does not establish a supported public integration contract. Permit operations
only through the task's declared read-only route and target metadata.

Use `/hcmRestApi/resources/11.13.18.05/talentPerformanceTemplates` only through
the task's declared read-only adapter and configured environment. Resolve child
links from the owning record. The child suffixes below are relative to a
template singleton and include the ADF `child` segment.

| Object | Owning accessor suffix | Row identity |
| --- | --- | --- |
| Alerts | `child/alerts` | `ProcessStepId` |
| Template eligibility | `child/eligibilityProfiles` | `TalentEligibilityProfileObjectId` |
| Roles | `child/roles` | `TmplRoleId` |
| Sections | `child/sections` | `SectionId` |
| Section items | `child/sections/{SectionId}/child/items` | `ItemId` |
| Section role actions | `child/sections/{SectionId}/child/roleActions` | `TmplRoleActionId` |
| Periods | `child/periods` | `TmplPeriodId` |
| Period document types | `child/periods/{TmplPeriodId}/child/documentTypes` | `TmplPeriodDocumentTypeId` |
| Period due dates | `child/periods/{TmplPeriodId}/child/dueDates` | `TmplPeriodDateId` |
| Period eligibility | `child/periods/{TmplPeriodId}/child/eligibilityProfiles` | `TalentEligibilityProfileObjectId` |
| Period questionnaires | `child/periods/{TmplPeriodId}/child/questionnaires` | `TmplPeriodQstnrId` |

The child hierarchy does not override target operation permissions.
REST create, patch, delete, upsert, duplicate and template job actions are disabled. Never
accept a child ID from another template, section, or period as proof of
ownership.

## Root custom operations

The task execution contract declares the following actions, subject to target
metadata and privileges:

| Method | Inputs / behavior to verify |
| --- | --- |
| `findByAdvancedSearchQuery` | Search filters, limit, offset and sort; supported sort fields are Name, DateFrom and DateTo |
| `getFastFormulaList` | No inputs; read-only formula lookup; return eligible formula choices without claiming a template mutation |

Only the two read-only template custom actions above may be invoked. The related
reference adapter separately declares the fixed, no-input `isProfileV2Enabled`
capability read against `talentCheckInTemplates`, subject to fresh target metadata. Mutating actions,
including duplicate/delete and template ESS submission, are disabled regardless
of approval. Use validated FSM import for supported creation/updates; stop for
unsupported effects.

## Keep REST fields separate from FSM and entity fields

REST names come from the resource contract, not the entity attribute or CSV
heading. Use live Describe metadata to interpret read projections. Do not
assume that source attributes such as `SetId`, `BusinessGroupId`,
`ObjectVersionNumber`, `SearchTerms`, or `IncludeTalentReviewCalibrationFlag`
are exposed on the target. Use only finders declared by target
metadata; do not infer `findByWord` support from a backend declaration.

| Context | REST field | Other field name or identity domain |
| --- | --- | --- |
| Root | `Status` | Entity/FSM `StatusCode` |
| Root, only if exposed in the read projection | `SetId` | FSM `SetCode`; materialize the required FSM set defaults independently |
| Root | `AutoPopulateMatrixMgrFlag` | `AutoPopulateMmFlag` |
| Root | `UseCalculatedRatingsOnlyFlag` | `UseCalcRatingsOnlyFlag` |
| Root | `PcpnFeedbackRequestFlag` | `PcpnFeedbackReqFlag` |
| Root | `WkrSeeMgrPcpnsFlag` | `WrkSeeMgrPcpnFlag` |
| Root | `TotalMinimumPcpns`, `TotalMaximumPcpns` | `TotalMinParticipants`, `TotalMaxParticipants` |
| Root | `ShowWkrCalculatedRatingsFlag`, `ShowMgrCalculatedRatingsFlag` | `ShowWkrCalcRatingFlag`, `ShowMgrCalcRatingFlag` |
| Template role | `MinimumNumberPcpns`, `MaximumNumberPcpns` | `MinimumNumPcpns`, `MaximumNumPcpns` |
| Period | `AvailableToUseFlag` | UI label or inferred `AvailableFlag` |
| Questionnaire / role action | `TmplRoleId` | Standalone performance `RoleId` or CSV `UserRoleTypeCode` |
| Role action | `ViewMgrQstnrScoresCode`, `ViewOwnQstnrScoresCode`, `ViewPcpnQstnrScoresCode`, `ViewWkrQstnrScoresCode` | Inferred score fields ending in `Flag` |
| Item | `MinimumWeight`, `TargetPerformanceRatingId`, `TargetProficiencyRatingId` | `MinWeight`, `TargetPerfRevRatingId`, `TargetProfRevRatingId` |

Questionnaire read projections identify the owning period plus `QuestionnaireId`,
`TmplRoleId` and `SectionId`. Resolve the template role and questionnaire
section within the same template. Read-only role-action display fields include
`RoleId`, `RoleName` and `RoleTypeCode`.

Eligibility associations use `EligibilityProfileId` and boolean
`RequiredFlag`, with `TalentObjectId`/`TalentObjectType` identifying the owner.
The template and period accessors supply different owner contexts. Do not
retarget an existing association by changing its owner references.
Reject a duplicate profile within the same object ID and object type.

Do not use REST create or upsert. The following business requirements inform
FSM archive preparation; they are not REST execution instructions.

A new FSM archive requires the template name, document type, effective dates,
set defaults, and every mandatory column and reference in the exported schema.
Apply the task defaulting and validation rules to the complete archive.
Do not request a generated primary key from the administrator. A process flow
is required when a period exists; do not require it for every incomplete
definition solely because a completed template needs one.

Do not copy REST-only display, lifecycle, or ESS fields into the FSM archive.
Preserve required existing-row identities and parent references; apply the
task generated-ID rules to new rows.

## Validation and execution boundaries

For an update, validate the complete effective FSM record graph using a fresh
export and read verification. Preserve unchanged values and required lineage.
An explicit clear must satisfy mandatory and dependent-field rules and the
CSV null contract. Create defaults must not overwrite unchanged update fields.

Validation warnings must remain distinguishable from blocking errors.
Examples include star-rating/model-level warnings, inactive section/role
warnings, and the section performance-rating-model warning. Record the actual
target severity and message instead of treating every validation as an error.

An in-use flag alone is not a blanket edit prohibition. Oracle documents
specific permitted edits and an update process for existing documents. Due
date edits affect newly created documents; existing-document dates require
separate maintenance. See [Options for Updating In Use Performance Templates](https://docs.oracle.com/en/cloud/saas/talent-management/faupm/options-for-updating-in-use-performance-templates.html).

The current `PT.*` rule graph validates setup data and prepares the FSM handoff.
It contains no REST mutation executor. Reaching `PT.DONE` is not proof of a
completed Fusion operation. Continue only through the validated FSM archive
workflow and `core.data-loader`. Read-only REST may inspect dependencies and
verify saved results. An unsupported effect is an execution-route blocker;
never substitute REST mutation or treat omitted FSM rows as deletion.
