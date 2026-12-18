---
skill_id: "hcm.learning-management.learning-catalog.manage-official-communities"
name: "Manage Official Communities Setup Task Guidance"
description: "Plans, validates, previews, executes, and verifies approval-gated Official Community changes through Data Loader BC REST, with documented Direct REST exceptions."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Learning Catalog"
functional_area_code: "ORA_LEARNING_CATALOG"
task_code: "CUSTOM_OFFICIAL_COMMUNITIES"
task_name: "Manage Official Communities"
parent_skill_id: "hcm.learning-management.learning-catalog"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: "learningCommunities"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "HCM learning management pillar team"
version: "1.13.2"
inputs:
  - "optional_community_intake_workbook"
  - "operation_scope"
  - "preflight_evidence"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_operation"
  - "cap_intent"
  - "require_redwood_summary_equivalence"
  - "target_environment"
  - "official_community_definition"
  - "catalog_relationships"
  - "membership_and_group_plan"
  - "native_membership_csv_files (optional explicit person-number or email files)"
  - "completed_csv_attachment_checkpoints (optional prior same-role file reconciliation)"
  - "verified_process_user_access_job_contract"
  - "assignment_plan"
  - "multi_row_manifest"
  - "current_state_evidence"
  - "execution_intent"
  - "approval"
outputs:
  - "community_workbook_validation_and_unit_manifest"
  - "source_backed_readiness"
  - "community_create_resolution"
  - "community_create_preview"
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "dependency_readiness"
  - "change_preview"
  - "profile_option_results"
  - "row_and_child_results"
  - "execution_authorization"
  - "execution_result"
  - "post_action_verification"
  - "membership_processing_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - "hcm.learning-management.learning-catalog.manage-catalog-administration-profiles"
  - "core.fusion-api.rest-api-client"
  - "core.data-loader"
  - "core.fusion-api.ess-job-submitter"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.fusion-api.apps-common.profile-options"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "hcm.hcm-security.hcm-security-profile"
  - "hcm.hcm-security.hcm-data-role"
uses_core:
  - "core.fusion-api.rest-api-client"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.diagnostics.role-access-check"
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: "per_skill_run"
  artifact_type: "token_usage_record"
  default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
  estimation_method: "chars/4 estimate unless exact tokenizer or API accounting is available"
  required_fields:
    - "activity_start_time"
    - "skill_id"
    - "task"
    - "trigger"
    - "artifacts_written"
    - "files_read"
    - "estimated_input_tokens"
    - "estimated_output_tokens"
    - "estimated_total_tokens"
    - "estimation_method"
    - "notes"
state_updates:
  - "setup_task_sequence"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/manage-official-communities/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/manage-official-communities/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
oracle_supplied_guidance_files:
  - purpose: "Input and row-scoped validation"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Operation-scoped dependency readiness"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Read-only lookup contracts"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Safe defaults"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Official Community policy and capability gates"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Approval, retry, and reconciliation gates"
    location: "ora-resource/ora_error_handling.md"
oracle_supplied_guidance_status: "Reviewed 2026-10-05 against Learning Catalog Setup requirements v10, task requirements and Redwood Community Management/Categories and Topics designs; source differences and unverified child execution are explicit in references/end-to-end-contract.md"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "26.10 or newer"
side_effects:
  - "After exact approval, may update an applicable supported profile-option value through the Application Profile Option Foundation route and read it back before the dependent Official Community operation."
  - "After live registration validation, a fresh immutable preview, and exact approval, may submit one supported Official Community parent create or update through core.data-loader."
  - "After parent readback, separate applicability checks, and unavailable Data Loader operation evidence, may submit a listed Direct REST exception for supported child operations."
  - "A multi-row request may submit only its independently approved valid rows once and returns row- and child-scoped results."
  - "After any successful individual Required/Voluntary member or Manager role addition, must evaluate Process User Access and verify the requested active userAccess role; submit or track the Expansion job only when the role is still pending/missing, prior automatic processing is reconciled, the job contract is verified, and the exact ESS payload and global scope are covered by the combined setup approval. Use community_membership_session_runner for the captured-input session and automatic continuation after the approved load; do not ask again for an unchanged approved ESS follow-up."
required_privileges:
  - "Authenticated Data Loader access to the registered learningCommunities business object and supported components"
  - "Authenticated read access to learningCommunities and applicable write access for a listed Direct REST exception"
  - "Official Community manager scope or the applicable all-items access for the selected operation"
  - "Operation-specific membership, required-learning assignment, contribution, and rating-moderation privileges when those operations are requested"
  - "Verified privilege to submit and track the target Process User Access ESS job"
  - "FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV when an approved profile-option change is requested"
---

## Current Data Loader session route

For one new parent followed by memberships or child work, use the maintained
[parent session and identity continuation](../references/community-parent-session.md).
It binds a complete pre-create baseline to the current Core session and accepted
receipt; parent-only rule readiness does not qualify this handoff.

For import execution, follow [CAP and Community session imports](../references/session-import.md).
This supersedes legacy file-based preflight, saved approval and separate submit
instructions below. Existing native sources and privately staged sources from
reviewed Community intent use the Learning session launcher. Resolve business
fields before staging; evaluate captured rows against current evidence in the
session. Preserve all business checks. Do not invoke retired handoffs or persist
generated execution payloads in project artifacts.


# Manage Official Communities Setup Task Guidance

When this skill uses Core workbook parsing or Data Loader, select the
[Learning parser/session adapter](../../learning-management-common/references/interactive-import.md#learning-parser-transport).
Retain the task's declared execution route and approval gates.

## FA pod release support

Supported pod release: **26.10 or newer**. Before pod-specific routing, setup
guidance or live work, apply [Learning REST/release support](../../learning-management-common/references/pod-release-support.md).
Use the Environment Information skill for `releaseVersion` and `releaseName`;
compare the selected REST resources with the canonical map. Local explanations
and source preparation may continue without a pod lookup, with support unverified.
Release eligibility does not waive this skill's operation, privilege or approval checks.

Apply [combined setup and ESS approval](../../learning-management-common/references/ess-follow-up-approval.md) to this skill’s declared one-time follow-ups. Include exact jobs in the final preview and continue automatically under that approval; honor setup-only and stop requests.

## Community Run Book scope

Before mapping a Run Book request to this task, apply the
[community Run Book scope default](../references/runbook-handoff.md#community-run-book-scope-default).
An unqualified HCM Learning community Run Book includes Official Communities,
Topics and Categories; this skill's selection must not silently narrow that scope.
Explicit subtype requests keep their stated scope.

## Required template presentation

For create/update intake, a new community project or CRUD Run Book, or a request
for setup details or required fields, apply the
[template presentation gate](../references/community-workbook-intake.md#template-presentation-gate)
before the first substantive response. Deliver and link a private working copy
of the Community request workbook in that response; saying a template is
available or providing only a field checklist does not satisfy the gate.
Workbook use remains optional. Respect explicit chat-only input and reuse an
already supplied or delivered workbook as described in the shared gate.

## Transport and pre-import checks

Read [Learning transport recovery and import checks](../../learning-management-common/references/transport-and-import-checks.md) before
login, live lookup or import preparation, including direct invocation.
Do not export solely for duplicate detection. Optional duplicate hints
are bounded and nonblocking; required identity and create-only guards
retain their task contracts. Use the same guidance for proxy recovery
and evidence-based post-import outcome reporting. After an accepted load, follow
[automatic Data Loader monitoring](../../learning-management-common/references/data-loader-monitoring.md):
check every 30 seconds, announce how to stop, and require no extra status prompt.

## Implemented parent workflow (steps 1–3)

Use [parent workflow and CLI](references/parent-workflow.md) for task-local
`plan`, `resolve`, `prepare` and `verify`. The operation inventory is
[operation-contracts.json](references/operation-contracts.json). Create reuses the
catalog parent resolver; update has a separate metadata-checked PATCH preparation
path. Both produce the existing core Data Loader approval handoff, then use
Learning automatic monitoring and independent parent/manager readback.
Children remain retained and gated; these commands neither approve nor submit.
Follow the workflow's exact project, evidence and artifact requirements before
external reads or preparation. Source support and offline tests are not target
certification.

Update preparation uses the [template-first transport assessment](references/parent-workflow.md#update-transport-assessment).
It records assessed readiness without claiming deployed loader mapping is verified.
Supplied owner mapping evidence must still pass its full validation; contradictory
metadata, missing transport columns and permission denials remain blockers.

## End-to-end implementation detail

For parent intake, preparation and verification, read the
[operation contract](references/parent-workflow.md). Other operations require
their own resolved execution contracts.

For business intake, membership/relationship decisions or implementation work,
read [the task end-to-end contract](references/end-to-end-contract.md).
It maps the current documented requirements and all eight task acceptance cases to
required evidence. Read [the shared source review and capability backlog](../references/community-end-to-end-readiness.md)
when a route is missing or design sources disagree. These references distinguish
existing parent preparation from unimplemented or target-unverified child flows;
they do not authorize a new adapter or bypass the workflow below.

## Release contract reconciliation

Read [REST and registration reconciliation](../references/rest-registration-contract.md)
for the requirements version 10 review and supplied Describe/workbook discrepancies.
This task is in the current release; independently verified operations may
proceed through the existing approval route while unsupported operations remain
explicitly blocked. Static metadata is not live acceptance evidence.

## Early readiness gate

Before detailed proposal refinement, read [the preflight contract](../references/preflight-contract.md),
[task access mappings](references/access-contract.json), and
[task foundation routes](references/foundation-contract.json).
As soon as task, operation and target are known, normalize retained intent and run
`../scripts/catalog_preflight.py` through the declared read-only route.
Use `resolve_official_community_preflight` at OCM.CHECK_DEPENDENCIES; a compiled ready graph
is an executable instruction plan, not evidence that live checks passed.
Initial proposals may contain unresolved findings. Only a final result with
`execution_approval_ready=true`, plus all existing task-specific gates, may
reach the existing executor's exact approval. Never accept bare verified flags.

Sequence: normalize intent -> early identity/access and applicable foundations ->
refine proposal -> final artifact/dependency validation -> exact approval ->
existing executor -> automatic load monitoring and declared verification.
Reuse matching fresh evidence only; principal, target, operation, scope or artifact changes invalidate it.
For Data Loader, finish live checks before its one exact-artifact approval; do
not add a second approval or refresh unchanged loads after approval. Direct REST
exceptions keep immediate pre-write checks. Unobserved post-approval concurrent
changes remain a limitation, not full stale-state protection.


### Loader access compatibility

For Data Loader operations, use the catalog-local assessed-access policy in
`../references/preflight-contract.md`. Absent independent loader audit evidence
may produce `assessed` only from current verified identity and successful
request-bound loader metadata reads, with no known denial or failed reads.
Disclose `grantsVerified: false` and Fusion enforcement of the exact approved
operation. Invalid supplied evidence remains blocking. All other task checks
and the single exact-artifact approval remain required; CAP is unchanged.


## Optional Excel intake

Apply the required template presentation gate above. Read the
[versioned workbook route](../references/community-workbook-intake.md) before
workbook delivery or processing. Use the declared metadata reads only when
project-specific visibility choices are requested and their prerequisites pass. Keep filled intake and parsed JSON outside the repository;
only redacted intake summaries belong in project records. The local parser retains cell provenance and
blocks the whole request on errors. Resolve every included unit, then prepare
selected units through the existing parent, combined-create or association
adapter. Workbook content never grants approval; use core.data-loader's exact
preview approval once. This intake permits Data Loader association previews only.

## Purpose

Use this canonical task skill to create, retrieve, and update Official
Communities and to manage only the catalog, membership, assignment, rating,
skills and qualifications, media, related-material, translation, and DFF
operations proven for the current target. It converts user intent into a
versioned proposal, preserves manager safety, obtains exact approval before
each mutation set, and reads back the parent and every attempted child.

## Route Summary

Read the [Run Book handoff contract](../references/runbook-handoff.md) before
planning a Run Book or handing this task to Data Loader. It governs task
identity, preapproval freshness checks, the single loader approval and deferred
verification. Run Book intent selects Oracle Run Book orchestration; only an
explicit document request selects document authoring.

- Canonical parent create and update route: `core.data-loader` with business
  object `learningCommunities` and the exact Official Community subtype.
- Require one exact registration, current template and component attributes,
  supported operation, and subtype before preparing an immutable artifact.
- Use Direct REST for Describe, identity/current-state reads, relationship and
  dependency lookups, and post-load verification.
- Child and action mutations are Direct REST exceptions only when live Data
  Loader metadata does not expose the exact operation and the current returned
  REST link confirms it. Never fall back automatically.
- Block any mutation without a supported loader operation or a listed,
  capability-gated exception.

## Source Contract

The business rules come from the task behavior contract packaged with this
skill. The effective Learning taxonomy maps Official Communities to REST resource
`/learningCommunities` and Product UI route
`redwood/learning-catalog/main/manage-communities`. The approved taxonomy maps
Official Communities to Learning Catalog (`ORA_LEARNING_CATALOG`) with sequence
31.

The wire evidence is the user-supplied `learningCommunities` Describe. It has
22 resource nodes, 420 attributes, 36 LOV-decorated attributes, and 359
queryable attributes. It confirms parent collection GET and POST, item GET and
PATCH, exact ID and number finders, word and manage-scope finders, and returned
child links. Although generic Describe metadata also exposes collection upsert
and item DELETE, the task behavior contract excludes user-facing upsert, Draft, deactivate,
reactivate, and delete-object behavior from this story. The Describe's generic
Learning Topics labels do not establish Official Community subtype values.

Always filter and verify the target subtype before treating a returned item as
an Official Community. Follow the item and child links returned by Fusion;
never construct an opaque item hash. No supplied source confirms ETag or
If-Match, so freshness uses immediate reads, normalized fingerprints, one
submission, and post-write readback rather than an atomic-concurrency claim.
Do not persist the source environment hostname or treat its enabled values as
portable between pods.

## Supported Operations

| Operation | Contract Status | Required Safeguard |
|---|---|---|
| List, search, or retrieve | Confirmed parent GET and finders | Apply manager or all-items view scope, require subtype isolation, and follow returned links |
| Create Active Official Community | Data Loader BC REST for learningCommunities; exact subtype and runtime-required fields remain target-resolved | Require exact registration, user title, summary rule, target values, immutable artifact, approval, and parent readback |
| Update parent | Data Loader BC REST for learningCommunities | Resolve one exact Official Community, verify update support, and compare a fresh current-state fingerprint |
| Profile-option readiness or change | Application Profile Option Foundation route | Read only applicable effective values before proposal; omit satisfied options from the dialog; include each proposed change in exact approval and read it back before dependent community work |
| Catalog learning relationships | Data Loader component when registered; otherwise the returned communityLearningCatalogItems link is a capability-gated exception | Resolve supported active learning, prevent duplicates, preview association dates and impact, and verify each relationship |
| Assets, related materials, translations, conversations, and DFFs | Registered Data Loader component when supported; otherwise an applicable returned child link exception | Validate target schema, content rules, privileges, and parent identity; isolate child failures |
| Membership, groups, assignments, skills, qualifications, contributions, and moderation | supported scope is confirmed but the supplied Describe does not prove every authoritative write route | Proceed only when the registered target exposes the exact operation contract; otherwise return a precise operation blocker |

## Read Order

1. `ora-resource/ora_input_validation.md`
2. `ora-resource/ora_dependency_readiness.md`
3. `ora-resource/ora_reference_lookups.md`
4. `ora-resource/ora_defaulting_rules.md`
5. `ora-resource/ora_design_enforcement.md`
6. `ora-resource/ora_error_handling.md`
7. `ora-resource/ora_rule_registry.json`

Before consuming the registry, load the repository Ora-Resource Task Node
Execution Guide and require a current successful planner result. A ready graph
means the authoring contract is complete; it does not mean every target
capability is available or authorize a Fusion write.

## Input Modes

- A guided request supplies one Official Community parent intent and any
  supported child-operation rows.
- A multi-row file or table has one stable parent row ID and stable child row
  IDs. Validate, resolve, preview, approve, submit, and reconcile each parent
  and child independently. A blocked optional child does not invalidate an
  otherwise valid parent unless the user made that child mandatory.
- One add-members transaction uses exactly one selection method: person, one
  supported CSV, worker-assignment filtered list, learning-assignment filtered
  list, analysis criteria, user group, hierarchy manager, or directs. Clear
  staged selection before changing methods.

## Workflow

1. Normalize the exact target environment, requested operation, parent row,
   child rows, membership selection method, and execution intent.
2. For create, require the title from the user. Resolve the Official Community
   subtype, tenant summary requirement, status, visibility, contribution
   capability, service-required fields, and target DFFs without deriving a
   title or code from a label.
3. Through `core.fusion-api.apps-common.profile-options`, read the current
   effective values of only the task behavior contract-triggered profile options. Record an
   already-correct option as satisfied and omit it from the user dialog.
   Apply the conditional CAP, unified-listing, community-control, and search
   mode rules below before proposing a change. Also require applicable
   Learning administrator access, manager or all-items scope, and the exact
   operation-specific privileges. Treat Visual Builder/Redwood enablement and
   HCM Filtered Lists as manual readiness gates where no delivered provider
   skill exists.
4. For an existing item, resolve by exact ID or number. A title search is valid
   only when subtype-filtered results yield one accessible Official Community
   or the user selects one. Fingerprint parent fields, active manager count,
   selected relationships, last-modified evidence, and child state used by the
   proposal.
5. Resolve only applicable references. People accept technical ID, person
   number, exact work email, or a uniquely selected full name. Learning accepts
   ID, number, or uniquely selected title and only current supported catalog
   types. Resolve skills, qualifications, criteria sources, groups, assets,
   related materials, translations, DFFs, and lookup-backed values through
   their documented target authority.
6. Build an immutable, sanitized, versioned proposal. Show generated or
   defaulted values, applicable unsatisfied profile dependencies, every
   proposed profile-value change, creator-as-manager, final manager count,
   parent-first ordering, child dependencies, association dates,
   member/assignment impact, optional blocked children, per-row eligibility,
   and a proposal fingerprint.
7. Complete current-state and final-artifact validation, then delegate Data Loader's
   one exact approval for the environment, proposal version,
   selected parent and child rows, resolved identities, every proposed profile
   option name, level, old value and new value, business impact, and
   fingerprint. Any correction, exclusion, reorder, capability change, or
   target-state change invalidates approval.
8. Only Direct REST exceptions reread immediately before mutation. For an approved
   profile change, use only the Application Profile Option Foundation route,
   submit it once, and read back both the configured and effective value before
   dependent community work. Submit each approved parent create or update once
   through `core.data-loader`; use only a Route Summary exception for an
   unsupported child or action operation. Create and read back the parent
   before attempting eligible child rows. Never automatically retry import,
   POST, PATCH, DELETE, upload, reconcile, assignment, group, moderation, or
   profile-value mutations when the outcome is uncertain.
9. For asynchronous reconcile, assignment, upload, or processing work, return
   the sanitized process identity, last status, elapsed time, and safe next
   check on timeout. Do not claim completion from request acceptance alone.
10. After terminal load processing, or on a later verification request, read the parent and every attempted child. Compare persisted state
    with the approved proposal and return verified, partial, blocked, failed,
    or indeterminate results for each row without hiding independent success.

## Related Setup and Profile Options

Before proposal or execution, use
`core.fusion-api.apps-common.profile-options`, the Application Profile Option
Foundation route, to read current effective values. Evaluate only each
option whose trigger applies. Record an already-correct value as a satisfied
dependency and omit it from the user dialog. Preserve current values unless a
change is needed and explicitly approved. Every proposed change belongs in the
same exact approval payload as its dependent Official Community operation and
must be read back before that operation proceeds.

| Profile Option | Applies When | Required Handling |
|---|---|---|
| ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD | Official Communities use the unified Redwood catalog listing or CAP-based administration | Require evidence from the integrated CAP read workflow that the applicable Catalog Administration Profiles are created or validated first. CAP implementation is outside this skill. Only then may the proposal set the Site value to Y and verify access with an intended community or catalog administrator. |
| ORA_WLF_COMMUNITIES_REDWOOD_ENABLED and ORA_WLF_CATG_TOP_REDWOOD_ENABLED | Redwood Official Community UI readiness is requested | Discover both controls. The Redwood Community Management requirements/SDD requires both at configured/effective Y for this UI. When absent, do not invent a control or value; establish the supported current-release surface. Basic REST parent creation retains its separate scope. |
| ORA_WLF_SS_CATALOG_SEARCH_MODE | Official Community catalog search behavior is being designed or tuned | Ask whether search should favor broader recall, balanced matching, or tighter precision only when a decision or change is required. Preserve the current value unless a target-supported value change is explicitly approved, then test representative searches. |

Delegate supported CAP validation to the integrated CAP read workflow.
Do not create or modify Catalog Administration Profiles implicitly. When the unified-listing
trigger applies and CAP evidence is absent, return the exact delegated CAP
prerequisite as a runtime blocker. HCM Filtered Lists remains a separate manual
readiness gate for applicable membership selection methods.

## Membership and Relationship Safety

- The backend attempts creator-manager assignment after commit and may log an independent failure. Verify the resulting membership only during declared post-load readback.
  No individual or bulk operation may leave fewer than one active manager.
- Required and voluntary membership types may be changed only for eligible
  active members. Preserve already-matching rows and disclose that required
  membership can drive community learning assignments.
- Closed-community pending requests may be approved or rejected only with the
  target capability and compatible pending state. Approval creates an active
  voluntary member; rejection removes the active/pending request.
- Criteria evaluation is Once or Continuous. Continuous withdrawal is allowed
  only for a supported criteria type and target contract. Preserve legacy
  multi-destination groups and never flatten them into a single destination.
- Group edit, remove, and reconcile require the documented runtime group
  capability. Group removal and reconcile must preview membership impact.
- Individual removal is a soft functional removal and administrator override.
  Preserve target retention/exclusion behavior so later reconciliation does
  not silently re-add the person when exclusion is required.
- Catalog learning is limited to selector-supported accessible self-paced
  learning, standalone events, courses, and learning paths. Removal deletes
  only the association, not the catalog item.
- Assign Learning requires learning already associated with the community and
  required members. Cancel requires reason, outcome status, impact preview,
  and confirmation.

## Data Loader Preparation

REST endpoint availability or the taxonomy mapping alone is not proof that
`learningCommunities` is registered. Route registration discovery, sample
generation, source mapping, immutable artifact preparation, validation,
approval, upload, and initiation through `core.data-loader`. Keep generated
workbooks together, validate the exact subtype and every supplied component,
and treat sample generation as read-only rather than approval to load.

## Preflight, Failure, and Redaction

Preflight every selected row before exact artifact approval (or immediately before a Direct REST exception). Reconfirm target
identity, subtype, applicable effective and configured profile-option values,
CAP evidence when required, privileges, exact operation capability, registered
route, parent and child links, DFF context, final manager count, current
fingerprint, preview selection, and approval. Read back every approved profile
change before dependent work. Stop only the affected row when a validation or
optional child dependency fails. Stop later submissions after an uncertain
mutation until safe reads reconcile it.

Never print or persist credentials, tokens, binary bodies, source environment
hostnames, opaque URLs, raw sensitive responses, membership CSV contents, or
unnecessary person data. Retain only sanitized identifiers, counts, statuses,
evidence references, and diagnostics needed for a safe next action.

## Execution and Refusal Rules

- Data Loader BC REST through `core.data-loader` is the canonical parent
  mutation route. Catalog CSV flags are `N`; user-supplied spreadsheets are
  intake, not native task-level CSV export/import support.
- Do not use a Direct REST mutation as a fallback. It must be a listed child or
  action exception with live unsupported-operation evidence from Data Loader,
  a current returned route, an exact preview, and operation-specific approval.
- Do not infer an Official Community subtype from the resource name or generic
  Learning Topics labels. Do not infer lookup codes from translated meanings.
- Do not offer generic upsert, Draft, deactivate, reactivate, or delete-object
  operations in this release, even though generic Describe metadata exposes an
  upsert header and DELETE method.
- Do not implement CAP writes here or set
  `ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD` to Y before applicable CAP readiness
  and intended-administrator access are evidenced.
- Do not hard-code or propose `ORA_WLF_COMMUNITIES_REDWOOD_ENABLED` when the
  current tenant and release do not expose it. Do not change
  `ORA_WLF_SS_CATALOG_SEARCH_MODE` without an applicable search-design trigger,
  a target-supported value, and exact approval.
- Do not show already-satisfied profile options as user decisions. Do not
  execute a profile-value change omitted from the exact approved proposal or
  continue dependent work until the configured and effective value readback
  agrees.
- Do not execute a membership, group, assignment, skills/qualifications,
  contribution, or moderation write when the registered target lacks its exact
  authoritative operation contract. Return the missing capability and preserve
  unaffected rows.
- Do not remove the last active manager, mix membership selection methods in
  one add flow, flatten legacy group destinations, assign learning absent from
  the community catalog, or treat contributions as manager access.
- Do not call a child operation before parent readback, and do not roll back or
  hide an independently successful parent because an optional child failed.
- Do not treat HTTP success, a process ID, or a registry entry as persisted
  success. Report success only after the required readback agrees.

## Coverage and Approval Ownership

See behavior traceability and contract backlog
for requirement ownership, acceptance coverage, recorded contract evidence,
and unresolved operations. Business rules use task behavior contract, updated
2026-09-24 06:19:26; earlier Describe dates remain wire-evidence provenance.
Offline authoring and test results are not live certification.

Before proposal, evaluate the task's applicable profile dependencies and CAP
readiness through their declared owners. A reference read proves only the
returned facts; it does not prove contributor privileges or learner access.

For Data Loader actions, the exact-artifact approval collected by
core.data-loader is authoritative. The task prepares the preview and consumes
that approval once; it must not add a second approval for the same load. A
different profile-value change, Direct REST exception, or learner-assignment
reconciliation still needs its own exact operation approval at its owner.
Changed rows, artifacts, targets, or evidence invalidate the affected approval.

## Shared parent creation resolution

Use [the shared source and executable contract](../references/community-create-contract.md)
and ../scripts/community_create_resolver.py for bounded parent create. It owns
the create-specific interpretation of the broader operation guidance above.
Reuse the active project/Run Book and retained inputs; resolve natural-language
type independently of words in the title and generate explicit technical codes.

The resolver reports parent_creation_ready and full_request_ready separately.
Only full_request_ready permits ../scripts/community_create_handoff.py to
prepare the source, run shared preflight and build the unapproved Task Hook
preview. No upload, initiation or community creation occurs in either helper.
A supplied CAP without cap_intent needs context-versus-association clarification;
never discard the number or invent an AccessPermissionId association.

Plain-text summary means learningItemDescription; current Redwood Summary
binding is separately checked only when explicitly required. Official Community
contributions use Y/N; Topic enablement requires current capability evidence;
Categories exclude contributions. Account access is assessed using the CAP/core
policy, never inferred as verified from GET success. UI profile absence and CAP
Needs Processing alone do not block basic REST parent creation. Required DFF
values, metadata failures and unsupported requested associations remain precise
blockers. Disclose attempted creator-manager assignment and verify it during
declared post-load readback. The single exact-artifact approval, parent-before-
child order and no uncertain-write retries are unchanged.

## Independent current-state verification

Use `scripts/official_community_workflow.py verify-current-state` as documented
in [the parent workflow](references/parent-workflow.md#independent-current-state-inspection)
when the user requests exact-title discovery and current settings/manager checks.
This authorized read-only route requires a unique Official Community match and
keeps loader correlation unverified. It does not replace executor-correlated
verification, infer creation provenance, or permit any write.

## Association removal readback

For requested read-only removal acceptance, use the [association verification route](../references/association-removal-verification.md). It verifies parent and target survival, selected-edge absence and the supplied unrelated-edge baseline through existing core GET clients. It adds no association mutation capability.

## Association add and removal adapter

Use the [association workflow](../references/association-workflow.md) for exact add/remove/list/readback work. This separate adapter preserves parent workflow boundaries and requires current relationship access, child capability, exact approval and independent verification. Known mappings use live PARENT-key metadata for the older add shape or the reviewed ParentCommunityNumber/shared LOCAL shape for add/remove. Verified active managers use the source-backed association access assessment. Unproven key/date shapes remain blocked; implementation is not live mutation acceptance.

## Association target formats

Existing Self-paced Learning targets include Document/PDF and other formats
returned by their owner API. New Community plus Self-paced Learning requests use
disclosed parent-first staging; single-DAT nested creation remains unqualified.
Follow the shared [target and lookup contract](../references/association-workflow.md#target-format-and-hierarchy-contract).
Qualified title search must be followed by exact owner readback. Missing search
evidence requires number/ID selection. Events and legacy target adapters remain
unqualified. Implementation support does not establish live acceptance.

## Combined parent and association creation

For an explicit request to create one community with existing catalog items, use
[the combined creation contract](../references/combined-community-create-contract.md).
Explicit-number mode prepares one parent-and-children Data Loader artifact with
one exact approval and independent readback. The optional `fusion_generated`
mode initializes a persisted loader-only `TopicImportKey`, validates both
registered key mappings and omits the parent number. Generated mode uses complete API mapping evidence or the narrowly scoped deployment evidence in the combined contract. Before/after candidate reconciliation verifies business state without claiming load provenance. Offline serialization is not deployed acceptance. Existing
parent and child-only routes remain available.

### Existing child featuring

Use the shared [association workflow](../references/association-workflow.md)
`feature` operation for non-null dates on an existing catalog association.
Data Loader is the only mutation route. Preserve exact relationship identity
and unrelated links; setting dates does not implement clearing or removal.

Workbook v2 exposes Feature Start Date and Feature End Date for parent creation/updates and existing child Feature actions. Follow the versioned [workbook intake contract](../references/community-workbook-intake.md); v1 workbooks remain accepted. Clearing dates remains unsupported. Requests to create a community and associations with any feature dates use staged Data Loader previews: create and verify the parent, add and verify children, then feature children. Use Communities and Content Links in the original workbook and the documented continue-stages command. Date-free combined creation remains available; clearing dates remains unsupported.

## Members and managers metadata discovery

For membership implementation or readiness requests, use the read-only
[membership and processing workflow](../references/community-membership-workflow.md).
For individual Required/Voluntary member and Manager additions, use
`../scripts/community_membership_session_runner.py`. It runs the current Catalog/Core
session, presents the load preview and conditional Expansion proposal together,
and continues through load monitoring, process reconciliation and exact active-role
readback. Keep the host attached until completion or a reported recovery condition.
See the shared workflow for its command protocol and limitations. Other membership
operations retain their existing session evaluators and do not run Expansion.

For multiple CSV membership criteria on the same Official Community, follow
[native CSV sessions](../references/community-selection-readiness.md#native-csv-session).
Process each file as its own criterion and attachment. Complete the first file's
readback before preparing the next, using its completed attachment checkpoint to
reconcile and preserve the existing criterion. Keep the user's Community and
membership role; do not merge the files or substitute additional Communities.

## Bulk parent creation and updates

For multiple parent records, follow [bulk parent session imports](../references/parent-batch-import.md).
Reuse current owner evidence and the public Core session; compatible rows share one
DAT, with a maximum of 20 rows per load. Keep child and lifecycle flows separate.

## Community intake and addition batches

Use [Community workbook sessions](../references/community-workbook-sessions.md)
for the Members and v4 Member Groups sheets, individual person selectors,
comma-separated content numbers and compatible addition batches of up to 20
rows. Keep v1/v2/v3 inputs compatible. Resolve every populated row and report unsupported requests; do not
silently skip them. Core owns each preview/approval and the existing membership
runner owns conditional Process User Access. New parent dependencies must pass
identity readback before child or member preparation.

For existing-parent addition work, prefer `community_addition_batch.prepare` and
the session runner’s `--consolidated-additions` route described in that reference.
Content, Required/Voluntary members and Managers may share one DAT with separate
component sections, including multiple parents of this same task. Keep other
operations and unresolved dependencies on their existing routes.

Existing User Group additions use `community_workbook_sessions.group_memberships`
and the runner’s separate `--group-membership` route. Select Required or Voluntary
and Once/Continuous settings (omitted Required/Voluntary evaluation defaults to Continuous and omitted Continuous withdrawal to Yes). Check the current group capability and
source-backed Once qualification scope in the shared reference; never discard
unsupported evaluation settings. Verify both the criterion and expanded active
roles. Group row counts and participant counts are separate. Existing individual
and consolidated addition routes retain their current behavior.

## Optional membership rows and completion links

In consultant workbook intake, rows with both selection method and person/group
empty request no membership. Skip these rows with source sheet/row disclosure in
the preview; continue preparing the community and content. If only one selection
field is supplied, request the missing value. Preserve populated additions and
all existing role, identity and approval checks.

For single and bulk completion responses, include one Learning Catalog listing
link when its full URL is available from the selected environment's validated UI
navigation or retained route evidence. Use the active project environment; do not
invent a URL from a REST resource or reuse another environment's link. If the UI
URL is unavailable, report that briefly alongside the verified results. A link
is navigation assistance, not evidence of successful loading or membership.

### Managers selected from a User Group

For an explicit one-time request, use the Member Groups sheet with Role Manager,
Evaluation Once and blank withdrawal, or equivalent business intake.
`community_workbook_sessions.memberships` resolves the current active group
participants into individual Manager additions, batches at the existing limit,
and uses the existing Manager session and conditional ESS flow. Disclose the
snapshot count, already-active Managers, exact additions and lack of future group
synchronization before Core approval. Keep captured people fixed through that
approval; never silently refresh the snapshot after approval. Required/Voluntary
group rules continue through `group_memberships`.

## Workbook execution schedule

After resolving the workbook, use `community_execution_batches.prepare` (or the
`community_workbook_workflow.py batches` action) to group compatible parent rows,
content/person additions and User Group criteria automatically. Keep each task,
Run Book, column shape and dependency stage separate. Review one Core preview per
actual batch. Retain original source rows and any applied defaults. For group
criteria batches use `--group-membership-batch`; verify every criterion and its
expanded roles before declaring success. See
[Community workbook sessions](../references/community-workbook-sessions.md).
