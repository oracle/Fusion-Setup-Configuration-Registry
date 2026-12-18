# Learning Audience Design Enforcement

Scope comes from the supplied Learning taxonomy, baseline and
learningOrganizations /describe response. Contract and execution boundaries
below apply the repository's workflow rules to those sources. No source
establishes local enforcement authority; any unresolved evaluation contract is
an explicit unsupported-operation boundary and blocks only applicable mutations.

Optional existing-group title hints follow the bounded, nonblocking contract in
[Learning transport recovery and import checks](../../learning-management-common/references/transport-and-import-checks.md),
reconciled with the merged guidance . Required proposed-row,
identity, relationship and create-only checks remain unchanged.

## Enforcement Order

| Task Code | Task Name | Sequence | Step | What Must Happen |
|---|---|---|---|---|
| CUSTOM_MANAGE_LEARNING_AUDIENCE_CRITERIA | Manage Learning Audience Criteria | 1 | Confirm product scope | Keep criteria setup in Learning Audience and shared filtered-list capability with HCM Tool |
| CUSTOM_MANAGE_LEARNING_AUDIENCE_CRITERIA | Manage Learning Audience Criteria | 2 | Confirm contract coverage | Require documented criteria-definition semantics; extracted-item storage is insufficient |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | 1 | Confirm product scope | Keep user-group setup in Learning Audience; access-group catalog setup belongs to Learning Catalog |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | 2 | Resolve operation identity | For existing-record work, resolve the exact parent and requested child. For new root POST, omit generated identifiers and do not demand an existing-parent lookup |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | 3 | Preserve relationship roles | Keep managerCriteria linked through ManagerRelationId and participantCriteria linked through ParticipantRelationId; never substitute the sibling relationship |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | 4 | Enforce the mutation route | Use a validated core.data-loader artifact by default. Permit only the documented, explicitly requested existing-parent criteria-create fallback after the Data Loader registration mismatch is proven; bind one separately approved collection POST to the exact composite parent key |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | 5 | Prevent duplicate criteria | Check resolved proposed rows within each parent and role; for existing parents also compare with live criteria. An update excludes its own criteriaId, not other matching rows |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | 6 | Confirm remaining contract coverage | Apply the conditional provider check from ora_dependency_readiness.md; direct-person criteria and participant ORA_ANALYSIS/reportName criteria do not require filtered-list evidence. Keep applicable LOV codes, loader-specific effective-date semantics, privileges and reconciliation verification gates |

## Design Rules

| Task Code | Task Name | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|---|
| CUSTOM_MANAGE_LEARNING_AUDIENCE_CRITERIA | Manage Learning Audience Criteria | Learning-item list creation is proposed | Error | resolve_learning_audience_criteria | Supplied request shape is known, but identity, create-conflict behavior, filter semantics or relationship to the shared provider is undocumented | Complete the semantic and identity contracts; retain creation intent rather than silently updating or upserting a matching list | No automatic correction |
| CUSTOM_MANAGE_LEARNING_AUDIENCE_CRITERIA | Manage Learning Audience Criteria | Cross-product policy is evaluated | Error |  | Authority and evaluation method for provider-specific filtering restrictions are unresolved | Obtain provider-owned policy and documented evaluation evidence | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Creating a user group | Error |  | The create artifact supplies generated root identifiers or status, requires a pre-create identity lookup, or silently selects upsert | Omit learningOrganizationId, learningOrganizationNumber and status. Do not assert title uniqueness without a documented business-key contract; validate criteria within the request and capture server-returned parent identity after creation. Resolve uncertain previous submissions before considering a new POST | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Updating, deleting, reconciling or reading children of a user group | Error | resolve_learning_user_group | The requested identifier does not resolve exactly one user group | Stop and require an unambiguous learningOrganizationId or learningOrganizationNumber | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Creating or updating learningOrganizations, managerCriteria or participantCriteria | Error |  | A direct REST mutation is proposed outside the narrowly documented existing-parent criteria-create fallback, or the fallback lacks evidence of both Data Loader `Not Found` failures, exact composite parent resolution, duplicate validation, an exact payload preview or separate approval | Route ordinary mutations through core.data-loader. For the established registration-mismatch fallback, allow only a user-requested managerCriteria or participantCriteria collection POST through the core Fusion REST client after all fallback gates pass; PATCH requires an existing criteriaId and is not a create substitute | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Manager criteria are supplied | Error |  | The criteria are placed under participantCriteria or mapped through ParticipantRelationId | Keep the row under managerCriteria and preserve the /describe relationship ManagerRelationId to RelationId | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Preparing managers for a new user group | Error |  | A new group lacks verified creator identity | Require at least one manager per new root; participants remain optional. Resolve each supplied manager on the selected target. Include the creator alongside supplied managers using trusted logged-in identity and target-bound person resolution; never copy participants or assume a loader default. Unrelated PATCH operations preserve existing membership | Resolve the logged-in creator on every create; show the creator and additional resolved managers in preview |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | An Analysis participant is proposed | Error |  | The declared ORA_ANALYSIS/reportName row is changed into a person or filtered-list rule, requires an invented report ID/sourceId, or is moved to managerCriteria | Preserve the exact supplied reportName in participantCriteria. Apply Analysis input validation and the source-specific duplicate check. This contract removes the sourceId and filtered-list-provider requirement for this shape only; it does not prove report access or successful creation, relax live loader validation, or waive other task readiness and approval gates | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Participant criteria are supplied | Error |  | The criteria are placed under managerCriteria or mapped through ManagerRelationId | Keep the row under participantCriteria and preserve the /describe relationship ParticipantRelationId to RelationId | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | A manager or participant person's supplied or selected input is Fusion Username | Error | resolve_participant_person_by_username | Username does not resolve exactly once to a non-null PersonId or the returned Username is not an exact case-insensitive match | Use the user-selected input branch, with no precedence or separate Username-versus-PersonId conflict checking. If both were independently supplied and the branch is unspecified, ask which to use. Show the resolved PersonId and ORA_PERSON in preview. If resolution fails, ask for corrected Username or an ID-only reference and resume | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Creating or updating either criteria role under an existing parent | Error | check_duplicate_learning_user_group_criteria | Another criterion in the same exact parent and role has the final proposed sourceType/sourceId for a person or sourceType/literal reportName for an Analysis participant, or the duplicate read is incomplete; PATCH excludes only its own resolved criteriaId | Show existing criterion evidence and ask whether to skip/correct the proposed row. Do not silently create, update or upsert a duplicate; preserve independent work and revalidate after correction | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Creating managerCriteria or participantCriteria under an existing effective-dated user group | Error | resolve_learning_user_group | The Data Loader registration mismatch has been demonstrated but another loader retry is proposed, or the direct-child fallback uses the numeric parent key, PATCH without criteriaId, a sibling child role, or an unapproved payload | Stop loader retries. If the user explicitly requests the fallback, retain the exact returned composite parent key and requested child role, re-run duplicate validation, preview one collection POST, and require separate approval | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Updating or deleting an existing criterion | Error | resolve_learning_user_group_criteria | criteriaId does not resolve exactly once under the requested parent and exact child role | Resolve the criterion under managerCriteria or participantCriteria as requested; never fall back to the sibling collection | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | A request attempts to create managerPersonList or participantPersonList rows | Error |  | The /describe contract advertises collection GET but no collection create for either person-list resource | Keep criteria input in managerCriteria or participantCriteria; use person-list resources only through a separately documented workflow | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Creating a root or changing its title | Error |  | Complete accessible-title duplicate-check evidence is missing or conflicts exist | Require the target-bound proposal receipt in user_group_followup.title_uniqueness before final artifact publication. Optional title hints and criteria GET checks do not satisfy this gate. Run the bounded core-client title GET automatically; incomplete reads block publication | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | A new group has no participant criteria | Error |  | The explicit create-without-participants choice is absent, cancelled or still awaiting participant input | Offer Add participants, Create without participants, Cancel. Retain the explicit choice per root and pass participant_decisions to preparation; invalid supplied rules are not an empty group | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Reconcile action is proposed | Error | resolve_learning_user_group | Successful setup/readback, complete associated criteria counts or explicit conditional follow-up approval is missing | Use the automatic ESS follow-up after successful POST/PATCH with either criteria role. Submit the declared parameter-free EarHcmEss request once through core ESS and retain its ID; missing criteria reads are not zero | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Modifying an existing seeded group or supplying tenancy fields | Error |  | A seeded-group modification or tenancy-field write is requested; no supported policy is established | Reject this operation in the shipped scope. Do not apply this restriction to custom-group person criteria or waive it with authoring readiness approval | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | A person ID is the supplied or user-selected input | Error | validate_criteria_person_id | Malformed ID, returned identity mismatch or person identity cannot be verified | Notify the user and ask for a corrected ID, exact Username or missing authoritative evidence; never guess a replacement or equate access denial with nonexistence | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Multiple criteria rows are proposed for one parent | Error |  | Repeated source-specific create tuples in the same role, colliding final proposed source identities or conflicting changes to the same criteriaId | Ask which rows to skip/correct; preserve role boundaries, lossless person sourceId values and literal Analysis reportName values. New parents use this in-request check without requiring a nonexistent server key | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Reviewing optional existing-group title hints | Warning |  | None from a skipped, failed or incomplete optional hint; returned same-title candidates alone do not prove a duplicate or require another approval | Apply find_learning_user_group_title_candidates only within its declared retained-evidence or bounded-query contract. Disclose candidates and not_checked or incomplete status, preserve explicit create intent and continue normal preparation and import gates. Resolve a known create-versus-reuse ambiguity in the ordinary proposal; never turn POST into update or claim uniqueness | No automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Reviewing possible duplicate proposed new groups | Warning requiring intent confirmation |  | A new-root title matches another proposed row without an explicit decision to create separate same-title groups; identical untitled create rows also need review | Apply the required proposed-root comparison in ora_reference_lookups.md. Show affected sheet/row references and ask to retain separate creates, rename/correct or skip. An existing explicit separate-create decision for the same proposal satisfies the intent check. Never merge parents, turn POST into update or treat the decision as a uniqueness claim | User decision only; no automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | Multiple operations target an existing root or criterion | Error |  | The proposed-root or proposed-criteria comparison reports repeated or conflicting writes to the same resolved target | Show all affected workbook/sheet/row references and ask which to retain/correct or whether to consolidate compatible changes. Revalidate the changed artifact; do not use first-row-wins, last-row-wins or silent deduplication | User decision only; no automatic correction |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | A multi-row artifact is prepared for approval | Error |  | Any populated row is omitted from validation, parent attribution is ambiguous, an applicable required duplicate/reference check is incomplete, or a required proposed-row duplicate/conflict decision remains unresolved; optional title-hint not_checked or incomplete status is not a blocker | Preserve independent validated rows but pause the entire proposed artifact for a required check before approval. Ask for the missing row-specific correction or mapping. Automatic single-parent file preparation needs no separate permission when ownership is known and all rows are preserved; each artifact still requires normal loader validation and submission approval. Submitting a subset requires the user's explicit selection and a newly validated preview; never submit a subset implicitly. Optional title-hint warnings continue through these normal gates | User decision only; no automatic correction |

## Design Lookup Requirements

| Task Code | Task Name | Resolver | When Required | Values Needed | Source File |
|---|---|---|---|---|---|
| CUSTOM_MANAGE_LEARNING_AUDIENCE_CRITERIA | Manage Learning Audience Criteria | resolve_learning_audience_criteria | Before a criteria change | No verified definition identity/current-state contract; definition mutation is unsupported | ora_reference_lookups.md |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | resolve_learning_user_group | Before operations on an existing group or read-back using returned identity; not before new root POST | Resolved group identity, exact learningOrganizationItemKey, current status and visibility, reconciliation state, ManagerRelationId, ParticipantRelationId, whereUsedCount and participantsCount | ora_reference_lookups.md |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | resolve_learning_user_group_criteria | Before updating or deleting a criterion | Exact parent identity, child role, criteriaId, sourceType and current writable values, including sourceId for a person or reportName for an Analysis participant | ora_reference_lookups.md |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | resolve_participant_person_by_username | Before either criteria role can use a supplied Fusion Username | Exact returned Username, non-null PersonId, and fixed sourceType ORA_PERSON | ora_reference_lookups.md |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | check_duplicate_learning_user_group_criteria | Before creating or updating either criteria role under an existing parent | Exact learningOrganizationItemKey, child role, final sourceType/sourceId for a person or sourceType/literal reportName for an Analysis participant, optional existing criteriaId to exclude, complete match count and existing criterion evidence | ora_reference_lookups.md |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | validate_criteria_person_id | Before submitting an ID-only person criterion | Verified PersonId and optional expected PersonNumber match; resolution status | ora_reference_lookups.md |

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| CUSTOM_MANAGE_LEARNING_AUDIENCE_CRITERIA | Manage Learning Audience Criteria | LAC.CHECK_DESIGN | decision | 40 | design_enforcement | pass->LAC.EXECUTION_GATE;blocked->LAC.HANDLE_ERROR | LAC.CHECK_DEPENDENCIES | stop | Evaluate completed criteria design contracts and their declared authority |
| CUSTOM_MANAGE_USER_GROUPS | Manage User Groups | LUG.CHECK_DESIGN | decision | 40 | design_enforcement | pass->LUG.EXECUTION_GATE;blocked->LUG.HANDLE_ERROR | LUG.CHECK_DEPENDENCIES | stop | Evaluate completed user-group design contracts and their declared authority |

## Current User Group workflow decisions

Before final preparation, apply `user_group_followup.title_uniqueness` to every
root POST and title-changing PATCH using complete accessible-title lookup evidence. This is
a required gate independent of optional title hints. The live lookup now produces these receipts automatically; incomplete reads block; the existing criteria duplicate GET remains unchanged.
For an empty new group, retain the explicit add/create-empty/cancel choice and use
`prepare_groups` with `participant_decisions`; an omitted choice cannot publish an
import. Omitted PATCH participants preserve existing participants.

After verified successful POST/PATCH readback with any associated manager or
participant criteria, automatically use `reconciliation_handoff` and the
[post-save processing workflow](../references/user-group-decisions-and-processing.md).
Include the exact conditional job in the setup approval preview. Use the established
ReconcileLearningOrgJob / EarHcmEss parameter-free payload with default job scope.
Do not invent a group filter or require a second approval for an unchanged explicitly
approved follow-up. Retain submission intent/request ID and poll rather than replay.

The mandatory duplicate-title check supersedes earlier optional guidance allowing
separate same-title creates; a confirmed conflict requires renaming or exclusion.

## Manager maintenance route

Explicit manager replacement/removal follows [manager maintenance](../references/manager-maintenance.md). All criterion mutations use Data Loader. Validate the final distinct-person manager set, add and verify replacements first, and recheck before each separate removal load. Zero remaining managers blocks removal. REST is read-only for this workflow. Non-person manager criteria need a verified population contract; a rule count is not a person count.

## Native participant list creation

Person Number List and Person Work Email List use the [person attachment contract](../references/participant-person-attachments.md). Require current enabled native attachment metadata, exact same-group criterion/file linkage, complete target-bound person resolution, duplicate review and exact Core capture matching. Preserve the selected sourceType and omit the generated sourceId. All writes use Core Data Loader; verify attachment bytes independently before reporting setup success and reconcile membership separately.


## Existing filtered-list mapping (v1)

Apply the [source-backed filtered-list contract](../references/filtered-list-source-contract.md). It supersedes
older statements below or above that ListId-to-sourceId equivalence is unknown
or requires independent per-run proof. Resolve the unique active list on the
selected target, then map sourceId=ListId through the shared preparation helper.
Use the target-observed versioned resources or runtime hcmLists collection.
Preserve all live schema, registration, duplicate, approval and readback checks.
