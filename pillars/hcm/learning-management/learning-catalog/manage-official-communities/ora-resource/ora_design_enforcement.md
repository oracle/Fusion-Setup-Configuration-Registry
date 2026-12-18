# Official Communities Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Profile and delegated-prerequisite integrity | Read only applicable effective profile values through the Application Profile Option Foundation route, record satisfied options without prompting, and require delegated CAP evidence before a unified-listing Site Y proposal |
| 2 | Access and parent-definition integrity | Require the current community-management surface, applicable scope/privilege evidence, user title, target-authoritative subtype and Active status, summary rule, visibility, dates, DFFs, and disclosed defaults |
| 3 | Manager and relationship integrity | Preserve one active manager and validate only selected catalog, membership, group, assignment, moderation, and optional-child rows |
| 4 | Approval and execution safety | Freeze every proposed profile change plus parent/child fingerprints, complete current-state checks before the loader's single approval; Direct REST exceptions re-read immediately before writing; verify profile-change readback, execute parent-first once, and verify each attempted result |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Before proposal or execution | Blocker | read_official_community_profile_options | The effective value of an applicable exposed profile option is unreadable, ambiguous, or stale | Read the exact triggered option through the Application Profile Option Foundation route and preserve its current value until exact | Yes |
| Explicit unified Redwood listing or CAP-based UI administration | Blocker | | Applicable Catalog Administration Profiles are not created or validated by the integrated CAP owner, or intended administrator access is unverified | Complete the delegated CAP prerequisite and supply readiness/access evidence; do not implement CAP setup or invent a provider skill here | Yes, outside this skill |
| ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD applies | Blocker | read_official_community_profile_options | CAP evidence is absent, the Site level is unavailable/not updatable, or Site is not Y and its exact change is not approved | After CAP readiness, propose the exact Site old-to-Y change and verify access; when already Y, record satisfied and omit from dialog | Yes |
| Requested Redwood Official Community UI readiness | Blocker | read_official_community_profile_options | Discovered ORA_WLF_COMMUNITIES_REDWOOD_ENABLED and ORA_WLF_CATG_TOP_REDWOOD_ENABLED are not both configured/effective Y, or the supported current-release surface is unverified | Discover both controls; route exact needed changes through the foundation and verify the surface; never invent an absent control. Basic REST parent create excludes this UI gate | Yes |
| Official Community catalog search is being designed or tuned | Blocker | read_official_community_profile_options | Current ORA_WLF_SS_CATALOG_SEARCH_MODE is unreadable, a change lacks broader/balanced/tighter preference, stored-value support, or exact approval, or representative searches are unverified after change | Preserve the current value unless the user approves one target-supported change; then test representative searches | Yes |
| Applicable profile option is already correct | Allowed | read_official_community_profile_options | The option is unnecessarily shown as a user decision or included as a no-op mutation | Record it as satisfied and omit it from the user dialog and write set | Yes |
| Profile change is proposed or attempted | Blocker | read_official_community_profile_options | Exact option, level, old/new values, dependent effect, approval, or configured/effective readback is missing or changed | Rebuild the proposal, obtain exact approval, submit once through the Foundation route, and verify readback before dependent work | Yes |
| Every request | Blocker | | Manager/all-items scope or the requested operation privilege is unproven | Use the existing operation-specific access assessment; person data-role/profile evidence is separate from functional privileges | Yes |
| Create | Blocker | | Title is missing or not user-provided; exact Official Community subtype, Active code, summary property, or required field is unresolved | Supply the title and approved runtime value contracts | Yes |
| Existing target | Blocker | resolve_official_community_identity | ID/number is unresolved or the selected result is inaccessible, ambiguous, or not an Official Community | Supply an exact technical identifier or select one subtype-filtered candidate | Yes |
| Visibility | Blocker | resolve_official_community_visibility | Value is missing without a confirmed Open default, disabled, expired, ambiguous, or unsupported | Select one current enabled value | Yes |
| Parent or association featured dates | Blocker | | End is present without start, values are ambiguous, or start is after end | Correct the dates and review their Featured effect | Yes |
| Manager or membership change | Blocker | read_official_community_state | Final active-manager count is below one or active/pending rows are incompatible | Retain or add an active manager and split incompatible operations | Yes |
| Add members | Blocker | | More than one selection method is staged in the transaction | Clear the staged selection and use one method | Yes |
| Criteria or group operation | Blocker | | Exact documented group capability, legacy destinations, evaluation rule, withdrawal behavior, or process/readback route is unavailable | Supply the registered capability or defer only the group row | Yes |
| Catalog learning | Blocker | read_official_community_state | Learning selector authority is absent, item is inactive/inaccessible/ambiguous/unsupported, or the association already exists | Resolve one selector-supported item and keep association dates separate | Yes |
| Catalog relationship removal | Warning | read_official_community_state | Impact has not been shown or the proposal implies deletion of the learning item | State that only this relationship is removed and obtain approval | Yes |
| Assignment operation | Blocker | read_official_community_state | Learning is absent from the community catalog, members are not required, required timing/rules are absent, or the authoritative assignment contract/privilege is unavailable | Correct scope and supply the registered assignment contract | Yes |
| Edit community assignment profile | Blocker | read_official_community_state | Request changes fields other than learner note and audience evaluation in the cited flow | Preserve start and due-date context; unchanged editable fields are No-op; a wider update needs a separately supported requirement | Yes |
| Cancel community assignment profile | Blocker | read_official_community_state | Exact profile, reason, outcome status, incomplete-assignment impact or cancellation readback is missing | Use the assignment owner route, preserve completed assignments and distinguish accepted cancellation from terminal results | Yes |
| Skills or qualifications | Blocker | | Parent is not verified or exact active-reference and child-write contracts are unavailable | Execute only as a target-confirmed post-create child operation | Yes |
| Contribution enablement | Blocker | | Enabling contributions was not requested or target capability is unproven | On create default to N, true maps to Y and false to N after capability checks; on update preserve the value when omitted | Yes |
| Rating/comment moderation | Blocker | | Applicable item access, moderation privilege, exact action schema, or requested method is absent | Permit read only or supply the exact moderation contract; never infer delete support | Yes |
| Asset, forum, related material, translation, or DFF | Blocker | | Child link/method, content constraints, DFF segment, or required value is absent in current target metadata | Correct or exclude only the affected optional child | Yes |
| Draft, deactivate, reactivate, delete-object, or generic upsert | Blocker | | Operation is outside task behavior contract Official Community scope even when generic Describe metadata exposes upsert or DELETE | Do not execute; return a scoped next step for a later approved requirement | No |
| Any approved row | Blocker | read_official_community_state | Environment, parent, manager set, capability, relationship, row selection, or fingerprint changed | Rebuild the proposal and obtain fresh approval | Yes |
| Any attempted mutation | Blocker | read_official_community_state | Parent-first dependency, single-submit rule, process reconciliation, or readback cannot be satisfied | Stop and return verified, partial, failed, or indeterminate row results | Yes |
| CAP-based administration or unified listing | Blocker | resolve_official_community_cap | Applicable CAP is missing, unusable or unresolved, or intended-administrator access lacks independent evidence | Validate the CAP through its integrated read workflow before setting ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD Site Y; do not infer contributor privileges from CAP readability | Yes, through owning workflows |
| Reconcile membership group | Blocker | | Group is Once, individual-only or file-only, or exact process/status capability is unproven | Select a supported Continuous criteria group; submission is not completed reconciliation | Yes |
| Edit legacy membership group | Blocker | | Group Type is changed, legacy destinations are flattened, or the last destination is removed | Preserve group name, read-only Type and all unselected destinations; edit only supported evaluation/withdrawal settings | Yes |
| Remove member or group | Blocker | read_official_community_state | Exact active userAccess row is missing or ambiguous, or manager removal would leave no active manager | Use the UI-observed specific-withdrawal transition through Data Loader; do not require member groups or membership criteria to be absent; verify the selected role is withdrawn and other roles remain unchanged | Yes |
| Membership counts and export | Blocker | | Incomplete pagination, criteria rows or pending/withdrawn rows are presented as complete active membership | Count active role records; keep pending requests separate and preserve legitimate multiple roles | Yes |

Source: [2026-10-05 implementation detail](../references/end-to-end-contract.md)
and its linked Redwood Community Management requirements sections 5.0–5.5. These checks do not enable
a missing membership/group executor.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| read_official_community_profile_options | Before proposal/execution and after an approved profile change | Applicable option presence, effective/configured values, enabled/updatable level evidence, satisfied/decision status, and readback | ora_reference_lookups.md |
| resolve_official_community_identity | Existing target, duplicate review, child operation, or reconciliation | Exact identity, subtype, state, item link, and fingerprint | ora_reference_lookups.md |
| resolve_official_community_visibility | Create or visibility update | Current enabled code, meaning, and default evidence | ora_reference_lookups.md |
| read_official_community_state | Manager safety, relationship impact, stale-state check, or readback | Manager count, selected child state, last-modified evidence, impact, and fingerprint | ora_reference_lookups.md |
| resolve_official_community_cap | CAP-based administration, private access, default CAP or unified listing | Exact CAP identity, active/processing state, visibility and timestamp; authorization remains separate | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| OCM.ENFORCE_DESIGN | decision | 5 | design_enforcement | passed->OCM.EXECUTION_GATE;blocked->OCM.HANDLE_ERROR | OCM.APPLY_DEFAULTS | stop | Validated rows have completed applicable dependencies, lookups, defaults, capability gates, and manager-safety checks |

## Shared create contract

For parent creation, use the shared executable contract: plain-text summary maps to learningItemDescription (source limit 4000, tighter live limits apply); never write communitySummary. Named IDs, numbers, effective dates and audit attributes are server-generated. Official contributions use Y/N; Topic enablement needs current capability evidence; Categories exclude contributions. A supplied CAP requires administration_context or association intent. Context does not write an association; unsupported requested association blocks full-request readiness. Needs Processing and UI profile absence alone are not REST parent blockers. Authorization delegates to the task-local early preflight: functional access and object scope remain required; loader access alone may be assessed under the documented compatibility policy, with unverified grants disclosed and all other approval gates retained. CAP runtime policy is unchanged. Deployed DFF requirements and complete intended payload are checked before preparation. Creator-manager assignment is attempted after commit and requires separate readback.

See [shared evidence and executable interface](../../references/community-create-contract.md).

## Preapproval readiness policy

The OCM-DEP-EARLY-PREFLIGHT dependency owns the executable access/foundation
assessment. Run its resolver before refinement and final exact-artifact approval;
do not duplicate its rules here. All existing subtype, manager-safety, graph,
date-effective, lifecycle and unsupported-operation gates remain necessary.
Creation is Active-only; Draft is not supported. Requested optional children
stay visible and individually blocked until resolved or explicitly deselected.
An independently valid parent may proceed only after the approved scope explicitly
excludes or defers blocked children; never silently drop requested work.

## Executable parent preparation

The task-local [parent workflow](../references/parent-workflow.md) implements
single-parent preparation after multi-row proposal resolution. Included or
required unsupported children block handoff; optional deferred/excluded children
remain in the preview. Repeated update targets must be consolidated. No-op updates
produce no artifact. Parent and creator-manager outcomes are verified separately.
Explicit null clears remain blocked until a supported loader encoding is known.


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

Preserve explicit-number mode. Generated mode serializes one parent and its children using a shared registered import key, with existing target IDs retained. Do not enable submission based on a caller assertion that generated identity correlation is supported.

Supported individual member and manager operations use the dedicated session evaluator in `community_membership_live.py`, following [Community membership workflow](../../references/community-membership-workflow.md). Each operation remains limited to its own source evidence, role safeguards and Data Loader mapping; association rule results cannot substitute for membership validation.

Apply the shared [association target contract](../../references/association-workflow.md#target-format-and-hierarchy-contract) for owner/catalog format mapping, subtype compatibility, qualified title discovery and retained child-content checks. New Self-paced Learning and Category-to-Official requests use disclosed parent-first staging. Unqualified title search requires exact number/ID selection.
