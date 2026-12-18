---
skill_id: "erp.financials.collections.manage-collections-task-default-profile-option"
name: "Manage Collections Task Default Profile Option Setup Task Guidance"
description: "Reads and maintains requested Collections profile values through the Apps Common Profile Options REST services."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Collections"
functional_area_code: "FIN_COLLECTIONS_DEPLOYED"
task_code: "IEX_MANAGE_COLLECTIONS_TASK_DEFAULT_PROFILE_OPTION"
task_name: "Manage Collections Task Default Profile Option"
parent_skill_id: "erp.financials.collections"
available_flag: "Y"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "fusion_environment_context"
  - "profile_option_request"
  - "execution_options"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "profile_option_result"
  - "setup_export_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.apps-common.profile-options"
  - "shared.setup-export.task-level-export"
uses_core:
  - "core.fusion-api.apps-common.profile-options"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-task-default-profile-option/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-task-default-profile-option/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects:
  - "Reads profile definitions and configured or effective profile values through Apps Common Profile Options."
  - "May create or update an explicitly approved configured profile value through the existing core skill."
  - "May export the task's setup data through the shared task export skill."
required_privileges:
  - "FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV for configured profile-value writes"
---

# Manage Collections Task Default Profile Option

## Purpose

Use this assisted orchestration skill for requested Collections profile values under IEX_MANAGE_COLLECTIONS_TASK_DEFAULT_PROFILE_OPTION, Financials / Collections (XLE_FINANCIALS_JUR / FIN_COLLECTIONS_DEPLOYED). Accept any exact requested profile whose fresh Core definition matches that code and ApplicationShortName IEX and whose membership in this task is confirmed through the selected task/Core workflow. There is no hard-coded profile-code allowlist; a name prefix or an old export sample does not establish eligibility. Catalog export/import flags are Y; this wrapper does not implement FSM CSV import or declare a Data Loader business object.

## Execution discipline

Start with the [implementation router](../../../../../router/implementation-router/SKILL.md) and an explicit project. Load unchanged [Core Profile Options](../../../../../core/fusion-api/apps-common/profile-options/SKILL.md) and its [reference](../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md). Core owns HTTP, authentication/cache, service metadata, resource keys, user GUID resolution, write privilege enforcement, exact preview/approval, single submission and readback. This task owns the narrower business scope and policy only.

Read the six resources in this order: [validation](ora-resource/ora_input_validation.md), [lookups](ora-resource/ora_reference_lookups.md), [dependencies](ora-resource/ora_dependency_readiness.md), [defaults](ora-resource/ora_defaulting_rules.md), [design](ora-resource/ora_design_enforcement.md), [errors](ora-resource/ora_error_handling.md). Validate the [compiled registry](ora-resource/ora_rule_registry.json) and source rows before any external operation. Require the unique exact task, ready registry/nodes, valid prerequisites and transitions, and resolved named lookups. Begin at ICP.INPUT; follow each declared outcome, routing failure through ICP.ERROR to ICP.FAILED. Record skipped conditional rows explicitly. ICP.READY means eligible for Core handoff only; it authorizes no write and proves no saved state.

## Workflow

1. Resolve the environment and explicit project through the selected workflow. Collect exact profile, read intent or set/create/update intent, and applicable level/scope/value. Definition and authenticated-session effective reads do not require a configured scope. A target User assignment does not identify the acting account.
2. Use task-local [guarded_rest.py](scripts/guarded_rest.py) and [authenticated_actor.py](scripts/authenticated_actor.py) around the unchanged Core client. Select the acting account explicitly with expected_username before authentication; the actual actor is independently resolved using Core selfDetails and bound to environment/client/scope/token context. Bind the gate to the selected --properties configuration path and reuse it throughout preflight, preview and submission; a changed configuration or account requires fresh preflight and the applicable existing approval. Any replacement token must pass the same gate. A separate call must retain the established expected_username. No CLI tokens, credential files, raw response output files or subprocess token arguments are allowed.
3. Read definition, level capabilities and complete exact scoped state via Core. Unknown/ambiguous reads are not absence. Actual expanded profileOptionLevels rows must retain their LevelName/EnabledFlag/UpdateableFlag provenance; never invent absent SiteLevelEnabled aliases. Core must independently accept its final capability contract before execution. An unresolved mismatch stops the handoff without modifying Core.
4. Use [profile_policy.py](scripts/profile_policy.py) for the exact value-only request. Use the exact requested profile; require the matching Core-resolved IEX definition and complete state for that same profile. Build its relative resource paths from the canonical encoded profile key and bind every prepared request to that profile, so changing the target after preparation is rejected. Require an explicit supplied string value and preserve it for Core/Fusion validation; execute no SQL and infer no finite domain, numeric range or default. Apply an optional ValueContract only for a separately established business restriction. Absence of such a restriction is not a write blocker or proof that Fusion will accept the value. A prior successful write is not required to prepare the first approved operation. Select create/update from fresh scoped evidence, preserving explicit restrictions. Equal stored value is a no-op. Include only ProfileOptionValue and Core-required create identity fields. On the qualified USER service, create requires UserName plus LevelValue from the resolved UserGuid; existing USER writes retain the stored LevelValue GUID for identity consistency and use the Core-validated relative item endpoint from the fresh self link for the exact UserName. Never infer an item URI from the PrimaryKey finder alone. Definition, capability, audit, ownership and other exported fields are read-only.
5. Show the complete normalized business design for confirmation. For one differing-value operation, show Core's exact environment, actor, profile, level/scope, old/new value, method, endpoint, body and cleanup plan; obtain Core's explicit approval immediately before submission. Approval of planning or this skill never approves a live write. No batch, upsert or lifecycle execution is provided. Clarify conflicting rows before a preview.
6. After Core approval invoke guarded_rest.run_client(client, gate, prepared=request) in process using load_core_client(). The prepared immutable request must exactly match native method, endpoint and parsed body; no alternate headers/query/body-file are accepted. Supply the preflight Core-issued access token only in process through the existing client interface. The adapter is a dedicated single-threaded process and rejects repeat submission of the same request object. It is an integration guard, not an independent approval authority. Never replay approval or automatically retry a write; any subsequent attempt requires fresh state, fresh preparation and fresh approval.
7. After success delegate fresh same-scope readback to Core. Compare the exact stored value and preserve omitted fields/unrelated assignments. Report authenticated-session effective value separately; absence from profileValues is unavailable evidence, not proof of no configured value. Verify precedence with the applicable site/user/product context without impersonating or changing other users. Where business acceptance requires a consuming activity/default demonstration, use its separately selected supported workflow; do not infer the consuming behavior of one profile from another. A successful PATCH alone is not a verified business outcome.
8. Restore/unset only through a supported separately approved cleanup route; do not perform arbitrary DELETE here. If no supported route is established, stop before a test that needs it. Never claim cleanup without fresh verification. Persist sanitized outcomes through the declared project services and token log; no protected live/session state in reports.

## Task export

Load [Shared Task Export](../../../../../shared/setup-export/task-level-export/SKILL.md). Invoke [guarded_task_export.py](scripts/guarded_task_export.py) with the exact task code, explicit project ID, Financials / Collections, and selected environment. Export process creation needs its own routed approval. Use --data only for requested current data; otherwise use the template option. Shared owns discovery, process, polling, download and byte writing. The guard binds the actor and a fresh private destination beneath the selected project's exports, rejects traversal/links/overwrites and binds token logging to that project. No browser/direct REST fallback is authorized by a failed exporter.

## Task-specific Core cache selection

For cache-managed reads and exports, supply the workflow-selected acting account through --expected-username and keep one selected --properties configuration. The actor gate selects an explicit cache path beneath Core's approved external authentication home, partitioned by this task, exact acting account, resolved configuration path, environment and Core's issuer/client/service/scope fingerprint. Different resolved configuration paths represent separate authentication profiles even when their contents match. The adapter converts the default auto selection to this isolated path and rejects a supplied path that differs from it; it never falls back to Core's automatic cache. The same gate rejects a later change to configuration or selected properties.

Core's existing token-cache parameter owns all cache reads/writes, expiry, private permissions, symlink checks and atomic persistence. This task selects a path only; it neither opens a cache nor implements authentication. The requested account and filename are not proof of token identity: the same acquired token must pass selfDetails verification before discovery, a profile business read, export creation, polling or download. A replacement token must resolve to the same approved actor. A mismatch stops without a business request or automatic recovery; follow Core's existing fresh-login/preflight procedure if the selected cache contains another account's token. Do not delete or migrate another cache automatically.

Configured-value writes retain the preflight token only in memory, the same acting account and configuration binding, and the exact Core preview/approval. They do not acquire or refresh a cached token. This task-specific selection and actor gate address its delegated route; they do not change Core's automatic cache format or qualify other consumers. Offline tests establish these controls, not live callback acceptance, effective-value precedence or release compatibility.

## Qualification and review

Current delivery base is 26.10.main. Earlier authoring reads/exports came from a newer 11.13.27.04.0 pod; they do not qualify a deployed 26.10 runtime. Profile ownership, task membership, enabled/updatable levels and value validation are established per request through Core. Do not generalize a callback fallback, numeric domain, prior diagnostic success, allowed value, or consuming application behavior to another profile. Offline multi-profile coverage establishes the task policy and handoff, not live verification of every Collections profile. Record actual per-profile live results and unexecuted cases separately. Snapshot merge readiness and live business qualification are distinct. Generic FSM CSV Tester 23 does not qualify this REST route.

Required review: Collections Pillar Lead/SME, Product POC Dev/PM and FSCR A-Team/Core reviewer. No Core/Shared changes are included. The parent functional-area skill owns cross-task sequencing; this graph is task-local only.

## Source-Backed Task Behavior

- Identity/scope: exact Collections task and requested profile; fresh Core definition must match the requested code and ApplicationShortName IEX, with task membership confirmed by the selected task/Core workflow. No fixed profile list or name-prefix rule. SITE, IEX PRODUCT or one exact USER assignment. Source: effective catalog and SRC-LIVE-PROFILE-READ.
- Inputs: explicit requested read or set/create/update intent; configured writes need selected level/scope and supplied value. Source: SRC-CORE-PROFILES.
- Defaults: no authored profile value or universal numeric/allowed-value rule; a particular profile’s runtime fallback is not a default for another profile or a value-setting rule. Source: SRC-CORE-PROFILES; detailed source observations remain in project evidence.
- Create/update: Core-owned configured-value operations are conditional on fresh exact state, explicit supplied value, any established business restrictions and final Core capability acceptance; preserve explicit restrictions. Source: SRC-CORE-PROFILES.
- Preservation: PATCH only the supplied ProfileOptionValue; never modify definitions, flags, SQL, audit or unrelated assignments. Source: SRC-CORE-PROFILES and approved task scope.
- Prerequisites/resolvers: exact definition and complete scoped read; unique Core User GUID only for User creation; unsupported metadata stops. Source: SRC-CORE-PROFILES; SRC-LIVE-PROFILE-READ.
- Service-owned fields: USER creation includes required UserName and Core-resolved LevelValue identity; existing USER identity includes native LevelValue, while its exposed item endpoint comes from the Core-validated fresh UserName self link. Definition ownership, audit and level controls stay read-only; no exported SQL execution. Source: SRC-CORE-PROFILES and exact-task structural inventory.
- Application validation: Fusion owns authorization and server validation; login/read/flags are not privilege proof and no standalone attestation is required. Source: SRC-CORE-PROFILES.
- Unsupported operations: no profile-definition creation, level mutation, arbitrary delete, upsert, lifecycle or bulk/mixed execution. Source: approved Collections value-only scope.
- Verification: stored assignment, effective session/precedence, preservation and any applicable consuming activity/default demonstration are separate per-profile requirements. Broad offline coverage or one diagnostic does not establish live coverage for other profiles. Source: task acceptance requirements and SRC-CORE-PROFILES.
- Cleanup: capture previous state; restoration/unset requires a supported separately approved route and fresh verification; otherwise stop before the test. Source: task acceptance requirements and SRC-CORE-PROFILES.
- Acting account and cache: select an explicit acting account and authentication configuration; use task-partitioned explicit Core cache paths for reads/exports, verify the actual same-token account before business requests, and preserve the binding on refresh and approved in-memory writes. Core owns cache persistence and its safety controls; other consumers' automatic caches are unchanged. Source: public Core token-cache parameter and Payables authenticated-actor contract; task-owned offline regressions.
