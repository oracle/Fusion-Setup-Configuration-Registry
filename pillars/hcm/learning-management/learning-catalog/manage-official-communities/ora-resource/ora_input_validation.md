# Official Communities Input Validation

Sources: the current task behavior contract, the effective Learning taxonomy,
and current target `learningCommunities` Describe metadata.


## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Request identity | target environment; requested operation; stable parent row ID; stable child row IDs | Stop the affected row before preview | Supply one exact environment, supported operation, and row identity | All requests | |
| Official Community definition | user-provided title; summary or approved generation when tenant-required; Official Community subtype; Active create intent; visibility; optional featured dates and contribution intent | Return the exact missing fields; never derive the title | Supply the title and resolve every runtime-required value before execution | Create or parent update | |
| Existing Official Community identity | learningItemId, learningItemNumber, or subtype-filtered title plus explicit selection when ambiguous | Stop before a non-create proposal | Resolve one exact accessible Official Community and follow its returned item link | Retrieve, update, child mutation, duplicate review, or reconciliation | resolve_official_community_identity |
| Catalog relationship row | parent row ID; learning identifier; requested add, date change, or removal; optional association featured dates | Block only the affected relationship row | Supply one relationship intent and a uniquely resolvable supported learning item | Catalog learning is managed | |
| Membership selection | exactly one selection method; required or voluntary membership type; compatible active or pending state; stable member/group row IDs | Block the affected transaction | Choose one supported method and clear staged selections before switching | Membership, pending request, type change, removal, or group operation | |
| Assignment plan | learning already associated to the community; required-member target; supported start, due date, note, evaluation rule; cancellation reason and outcome when applicable | Block the assignment row | Complete the operation-specific assignment inputs | Assign, edit, or cancel community learning | |
| Optional child plan | exact asset, conversation, related-material, translation, DFF, skill, qualification, or rating intent tied to one parent | Exclude or block only the affected optional child | Correct the row or explicitly exclude it from the next proposal | An optional child operation is requested | |
| Related profile-option intent | applicable task behavior contract trigger; current effective value; CAP readiness evidence when unified listing applies; optional search preference; exact proposed option name, level, old value, and new value | Stop only the dependent operation or preserve the current value | Read through the Application Profile Option Foundation route and supply the missing decision or delegated CAP evidence | Before proposal or execution; a profile change is proposed only when applicable and needed | read_official_community_profile_options |
| Approval evidence | immutable proposal version; exact environment; selected parent and child rows; every proposed profile change; current-state fingerprint; fresh exact approval | Stop before every mutation | Refresh evidence and approve the exact current proposal, including profile option name, level, old value, and new value | Any live mutation | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| An applicable profile-option effective value cannot be read through the Application Profile Option Foundation route | Blocked | Read only the triggered option and preserve the current value until its contract is exact | read_official_community_profile_options |
| Unified Redwood catalog listing or CAP-based administration applies but applicable Catalog Administration Profile readiness is unproven | Blocked | Complete or validate the delegated CAP prerequisite; do not implement CAP setup in this skill | |
| ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD is applicable and not already Site Y | Change decision required | After CAP readiness, propose Site Y and intended-administrator access verification; omit the option from the dialog when already satisfied | read_official_community_profile_options |
| ORA_WLF_COMMUNITIES_REDWOOD_ENABLED is exposed by the current tenant and release | Runtime verification required | Verify the effective value and community-management surface; do not hard-code a value | read_official_community_profile_options |
| ORA_WLF_COMMUNITIES_REDWOOD_ENABLED is absent | Runtime control discovery required | Do not propose a value or manufacture a replacement; require evidence for the current supported control and management surface | read_official_community_profile_options |
| Catalog search behavior is being designed or tuned | Decision required only when a change is needed | Ask for broader recall, balanced matching, or tighter precision; preserve the current ORA_WLF_SS_CATALOG_SEARCH_MODE value without exact approval | read_official_community_profile_options |
| An applicable option is already correctly populated | Satisfied | Record the dependency and omit it from the user dialog | read_official_community_profile_options |
| ID or number does not resolve exactly, or subtype-filtered title yields zero or multiple accessible results | Invalid | Supply an exact ID/number or select one returned Official Community | resolve_official_community_identity |
| Visibility is omitted or supplied as a translated meaning | Lookup required | Resolve one enabled runtime value and disclose any Open default | resolve_official_community_visibility |
| Known subtype/status/visibility fails live compatibility, or summary/another required business mapping remains unresolved | Blocked | Run resolve_community_parent_create and report the specific failed lookup, field or owner check; never ask the user for lookup codes | |
| A person, learning, filtered-list, criteria, user-group, hierarchy, skill, qualification, or moderation reference lacks a documented resolver | Blocked for that child row | Preserve unrelated valid rows and report the exact missing authority | |
| Current manager count or selected child state cannot be read completely | Stale or incomplete | Refresh the parent and applicable returned child links before preview | read_official_community_state |
| A requested child write is absent from the registered target capability | Blocked for that child row | Name the missing operation contract; do not substitute another child resource | |
| Parent, manager set, capability, or selected child relationship changed after approval | Stale | Skip the affected action, rebuild the proposal, and obtain new approval | read_official_community_state |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Exact REST/component mapping | Validate every requested scalar payload against its full canonical Describe path and current registered template with catalog_component_contract.assess; never silently discard unmapped fields. Child rows require their own ancestry. Continue task-specific business checks after eligibility | A parent or child loader mutation is prepared | resolve_official_community_loader_registration |
| Title is user-provided, nonblank, and within the runtime limit | Reject blank, generated, or over-limit title input | Create | |
| Parent type and subtype identify an Official Community | Require the Describe-confirmed ORA_COMMUNITY type and a target-authoritative Official Community subtype; reject Topic, Category, or self-service results | Create, retrieve, update, or child mutation | resolve_official_community_identity |
| Summary follows the parent REST contract | Map plain-text summary to learningItemDescription; require text only when target create metadata requires it; enforce source 4000 and tighter live limits | Create or summary update | |
| Featured dates are coherent | Reject ambiguous dates, start after end, or end without start; show current or future Featured effect | Parent or association featured dates are supplied | |
| Lookup-backed values are target-supported | Require current codes for status, visibility, contribution, conversation, membership, processing, assignment, and other lookup-backed fields | A lookup-backed value is used | resolve_official_community_visibility |
| Person and membership rows are structurally valid | Accept full name, person number, or work email; CSV rows use one supported identifier and isolate blank, malformed, duplicate, unresolved, or inaccessible rows | Membership or manager rows are supplied | |
| One add-members method is selected | Reject mixed selection methods within one staged transaction | Add members | |
| Final active-manager count remains at least one | Reject individual or bulk actions that would leave zero active managers | Manager or membership change | read_official_community_state |
| Learning relationship is valid | Reject inactive, inaccessible, ambiguous, unsupported, or already-associated learning and preserve its actual subtype and state | Catalog relationship add or update | |
| Assignment input is scoped | Reject learning outside the community catalog, non-required-member targets, missing timing/rules, or incomplete cancellation reason/outcome | Assignment operation | read_official_community_state |
| Post-create-only children wait for parent readback | Skills and qualifications and any other child requiring identity cannot run before verified parent creation | Create with child operations | |
| Operation is in story scope | Permit parent read, create Active, update, and only target-confirmed children; reject generic upsert, Draft, deactivate, reactivate, and delete-object | Any requested operation | |
| Profile-option trigger and value are exact | Evaluate only triggered options; reject a proposed change without current effective/configured values, target-supported level/value, or required CAP evidence | Before proposal or profile mutation | read_official_community_profile_options |
| Profile-option dialog is minimal | Record already-correct triggered options as satisfied and do not ask the user to reconfirm them | Before proposal | read_official_community_profile_options |
| Profile-option change is approval-bound and verified | Require its exact option, level, old value, new value, and dependent effect in approval; read back configured and effective values before community work | Profile mutation | read_official_community_profile_options |
| Approved selection is unchanged | Invalidate approval when a row is corrected, excluded, added, removed, reordered, or has changed evidence | After preview | read_official_community_state |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| OCM.VALIDATE_INPUT | decision | 1 | validate_input | valid->OCM.CHECK_DEPENDENCIES;invalid->OCM.HANDLE_ERROR | none | stop | One or more Official Community parent or child rows are normalized |
| OCM.EVALUATE_RESULT | decision | 7 | evaluate_result | verified->OCM.RETURN_SUCCESS;issues->OCM.HANDLE_ERROR | OCM.EXECUTION_GATE | stop | Validation or mutation evidence is reconciled with the approved profile-change, parent, and child previews |

## Shared create contract

For parent creation, use the shared executable contract: plain-text summary maps to learningItemDescription (source limit 4000, tighter live limits apply); never write communitySummary. Named IDs, numbers, effective dates and audit attributes are server-generated. Official contributions use Y/N; Topic enablement needs current capability evidence; Categories exclude contributions. A supplied CAP requires administration_context or association intent. Context does not write an association; unsupported requested association blocks full-request readiness. Needs Processing and UI profile absence alone are not REST parent blockers. Authorization delegates to the task-local early preflight: functional access and object scope remain required; loader access alone may be assessed under the documented compatibility policy, with unverified grants disclosed and all other approval gates retained. CAP runtime policy is unchanged. Deployed DFF requirements and complete intended payload are checked before preparation. Creator-manager assignment is attempted after commit and requires separate readback.

See [shared evidence and executable interface](../../references/community-create-contract.md).

## Parent CLI intake

The [parent workflow](../references/parent-workflow.md) accepts one guided row or
1–100 stable parent rows with explicit operation and preserved child dispositions.
`official_community_proposal.validate_row` enforces the parent shape, identifier
choice, booleans, supported fields and ISO date syntax; field limits and writable
metadata are checked by `official_community_operations.validate_fields`. Null
means requested clearing, not omission, and requires a confirmed serializer.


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

Generated mode requires `number_mode=fusion_generated` and a persisted `import_key`; reject parent number/ID aliases and mixed modes. Use initialize once and resume its retained request. Validate every final DAT row against the resolved graph.

Supported individual member and manager operations use the dedicated session evaluator in `community_membership_live.py`, following [Community membership workflow](../../references/community-membership-workflow.md). Each operation remains limited to its own source evidence, role safeguards and Data Loader mapping; association rule results cannot substitute for membership validation.

Apply the shared [association target contract](../../references/association-workflow.md#target-format-and-hierarchy-contract) for owner/catalog format mapping, subtype compatibility, qualified title discovery and retained child-content checks. New Self-paced Learning and Category-to-Official requests use disclosed parent-first staging. Unqualified title search requires exact number/ID selection.
