# Topics Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Profile, access, and parent readiness | Validate target, all applicable profile-option values and prerequisites, intended-role privilege and HCM data-role access, user-provided title, Topic subtype, Active status, visibility, DFFs, and current parent state |
| 2 | Relationship integrity | Resolve Category and catalog learning references, exact capabilities, dates, duplicates, self-reference, and graph cycles |
| 3 | Membership and optional-child integrity | Preserve one manager and validate membership, contributions, skills, moderation, media, related materials, and independent child outcomes |
| 4 | Proposal and execution safety | Show defaults and impacts, preserve stable row selection, recheck fingerprints, require exact approval, and verify each attempted result |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Separately requested Redwood/UI readiness | Blocker | resolve_topic_profile_option | ORA_WLF_CATG_TOP_REDWOOD_ENABLED configured Site and current-session effective values are not Y | Route any requested change separately through the foundation; REST-only parent creation excludes this UI gate | Yes |
| Unified catalog listing or CAP-based administration | Blocker | resolve_topic_profile_option | ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD is not effective Site Y, applicable CAP readiness is absent, or the exact change lacks approval or readback | Validate existing CAPs through the integrated CAP read workflow, then approve and verify only the profile change | Yes |
| Topic catalog-search design or tuning | Blocker | resolve_topic_profile_option | Current ORA_WLF_SS_CATALOG_SEARCH_MODE is unread, the recall/precision preference is unresolved, or a proposed change lacks exact approval, readback, or representative testing | Preserve the current value or approve one explicit broader, balanced, or tighter setting and test representative searches | Yes |
| Any managed operation | Blocker | resolve_topic_access | Applicable manage privilege, HCM data-role access, or manager-scoped or all-items access is absent | Use an authorized caller with the required role and data scope | Yes |
| Create | Blocker | resolve_topic_runtime_values | Title is absent or generated, Topic subtype is unresolved, or Active status is not target-confirmed | Supply the title and resolve exact current values | Yes |
| Create without Category | Allowed | | No Category relationship is supplied | Create the Topic as standalone and disclose that Categories can be associated later | Not needed |
| Category relationship | Blocker | resolve_topic_category | Reference is missing, ambiguous, inaccessible, wrong subtype, duplicate, self-referential, cyclic, stale, or lacks an exact registered write capability | Correct or exclude the child row; never serialize it as catalog learning | Yes |
| Catalog learning relationship | Blocker | resolve_topic_catalog_learning | Item is missing, ambiguous, inaccessible, inactive, unsupported, Category, Topic, self, duplicate, stale, or lacks an exact association capability | Select one allowed accessible learning item or exclude the child row | Yes |
| Association featured dates | Blocker | read_topic_relationships | End has no start, start is after end, or parent dates are substituted for relationship dates | Correct and preserve the dates on the exact association | Yes |
| Membership or group change | Blocker | read_topic_relationships | Method or capability is unsupported, rows mix incompatible states, graph is stale, or final active manager count is zero | Select one supported method, refresh membership, and preserve a manager | Yes |
| Member contributions | Blocker | resolve_topic_capability | Target capability or privilege is absent, or learner-facing effect is not disclosed | Keep disabled or obtain exact capability, privilege, and approval | Yes |
| Skill or qualification | Blocker | resolve_topic_skill_qualification | Topic does not yet exist or reference or post-create capability is invalid | Create and verify the Topic first, then use one exact active reference | Yes |
| Rating or comment moderation | Blocker | resolve_topic_access | Moderation privilege, Topic access, exact action, or registered capability is absent | Preserve read-only access and defer the mutation | Yes |
| Media, related material, conversation, or DFF | Blocker | resolve_topic_capability | Child contract, limits, processing, visibility, required segment, or readback route is unresolved | Correct or exclude the optional child; resolve a tenant-required DFF before parent execution | Yes |
| Draft, deactivate, reactivate, or Topic delete | Blocker | | Operation is outside current supported scope | Return a scoped unsupported result without invoking root DELETE or a status change | No |
| Multi-row request | Blocker | | Graph contains a cycle, self-edge, duplicate edge, or child of a failed parent | Correct the graph and issue a revised versioned proposal | Yes |
| Any approved row | Blocker | read_topic_relationships | Environment, included rows, Topic, manager set, reference, relationship, capability, or fingerprint changed | Skip the stale action, rebuild the proposal, and obtain new approval | Yes |
| CAP-based administration or unified listing | Blocker | resolve_topic_cap | Applicable CAP is missing, unusable or unresolved, or intended-administrator access lacks independent evidence | Validate the CAP through its integrated read workflow before setting ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD Site Y; do not infer contributor privileges from CAP readability | Yes, through owning workflows |
| Reconcile membership group | Blocker | | Group is Once, individual-only or file-only, or exact process/status capability is unproven | Select a supported Continuous criteria group; submission is not completed reconciliation | Yes |
| Edit legacy membership group | Blocker | | Group Type is changed, legacy destinations are flattened, or the last destination is removed | Preserve group name, read-only Type and all unselected destinations; edit only supported evaluation/withdrawal settings | Yes |
| Remove member or group | Blocker | read_topic_relationships | Exact active userAccess row is missing or ambiguous, or manager removal would leave no active manager | Use the UI-observed specific-withdrawal transition through Data Loader; do not require member groups or membership criteria to be absent; verify the selected role is withdrawn and other roles remain unchanged | Yes |
| Membership counts and export | Blocker | | Incomplete pagination, criteria rows or pending/withdrawn rows are presented as complete active membership | Count active role records; keep pending requests separate and preserve legitimate multiple roles | Yes |

Source: [2026-10-05 implementation detail](../references/end-to-end-contract.md)
and its linked Redwood Community Management requirements sections 5.0–5.5. These checks do not enable
a missing membership/group executor.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_topic_profile_option | Separately requested UI readiness or applicable conditional profile trigger | Exact applicable code, trigger, configured Site and session effective value, prerequisite state, approval, readback, and test evidence when relevant | ora_reference_lookups.md |
| resolve_topic_access | Managed, contribution, or moderation operation | Manage result, HCM data-role result, manager or all-items scope, and operation privilege | ora_reference_lookups.md |
| resolve_topic_runtime_values | Create or lookup-backed update | Topic subtype, Active status, visibility, and requested current codes | ora_reference_lookups.md |
| resolve_topic_identity | Duplicate review, non-create action, stale-state comparison, or readback | Exact identity, subtype, item link, current state, and fingerprint | ora_reference_lookups.md |
| resolve_topic_capability | Any child write beyond confirmed root create or update | Exact registered route, method, keys, writable fields, and readback | ora_reference_lookups.md |
| resolve_topic_category | Category relationship | Category identity, subtype, state, link, and relationship evidence | ora_reference_lookups.md |
| resolve_topic_catalog_learning | Catalog association | Allowed learning identity, subtype, state, link, and relationship evidence | ora_reference_lookups.md |
| resolve_topic_person | Person membership row | Exact person ID, active state, display evidence, and match count | ora_reference_lookups.md |
| resolve_topic_skill_qualification | Skill or qualification child | Exact active reference, type, route, and readback evidence | ora_reference_lookups.md |
| resolve_topic_dff | Supplied or required DFF | Context, segment, type, required flag, and validated value | ora_reference_lookups.md |
| read_topic_relationships | Existing parent or child operation | Manager count, relationship keys, impact, current state, and fingerprint | ora_reference_lookups.md |
| resolve_topic_cap | CAP-based administration, private access, default CAP or unified listing | Exact CAP identity, active/processing state, visibility and timestamp; authorization remains separate | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TOP.ENFORCE_DESIGN | decision | 5 | design_enforcement | passed->TOP.EXECUTION_GATE;blocked->TOP.HANDLE_ERROR | TOP.APPLY_DEFAULTS | stop | Validated Topic rows have completed applicable dependencies, lookups, and defaults |

## Shared create contract

For parent creation, use the shared executable contract: plain-text summary maps to learningItemDescription (source limit 4000, tighter live limits apply); never write communitySummary. Named IDs, numbers, effective dates and audit attributes are server-generated. Official contributions use Y/N; Topic enablement needs current capability evidence; Categories exclude contributions. A supplied CAP requires administration_context or association intent. Context does not write an association; unsupported requested association blocks full-request readiness. Needs Processing and UI profile absence alone are not REST parent blockers. Authorization delegates to the task-local early preflight: functional access and object scope remain required; loader access alone may be assessed under the documented compatibility policy, with unverified grants disclosed and all other approval gates retained. CAP runtime policy is unchanged. Deployed DFF requirements and complete intended payload are checked before preparation. Creator-manager assignment is attempted after commit and requires separate readback.

See [shared evidence and executable interface](../../references/community-create-contract.md).

## Preapproval readiness policy

The TOP-DEP-EARLY-PREFLIGHT dependency owns the executable access/foundation
assessment. Run its resolver before refinement and final exact-artifact approval;
do not duplicate its rules here. All existing subtype, manager-safety, graph,
date-effective, lifecycle and unsupported-operation gates remain necessary.
Creation is Active-only; Draft is not supported. Requested optional children
stay visible and individually blocked until resolved or explicitly deselected.
An independently valid parent may proceed only after the approved scope explicitly
excludes or defers blocked children; never silently drop requested work.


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
