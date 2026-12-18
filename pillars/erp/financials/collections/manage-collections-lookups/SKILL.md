---
skill_id: "erp.financials.collections.manage-collections-lookups"
name: "Manage Collections Lookups Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Collections Lookups under the Collections functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Collections"
functional_area_code: "FIN_COLLECTIONS_DEPLOYED"
task_code: "IEX_MANAGE_COLLECTIONS_LOOKUPS"
task_name: "Manage Collections Lookups"
parent_skill_id: "erp.financials.collections"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "erp.financials.collections"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.fusion-api.apps-common.lookups"
  - "core.auth.fusion-oauth-authentication"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-lookups/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-lookups/current/"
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
  - "Reads lookup context and routes approved code/translation changes through existing Core Data Loader."
required_privileges:
  - "Verified acting-user privileges for the exact lookup context and FSM task import."
---

# Manage Collections Lookups

## Purpose

Maintain permitted Collections lookup codes and translations under the exact IEX parent, view and reference-set context. Resolve dependencies and preserve unrelated setup before handing an approved FSM candidate to the active Run Book and Data Loader workflow.


Maintain permitted Collections classification codes and their translations for
IEX_MANAGE_COLLECTIONS_LOOKUPS in Financials / Collections. Reuse the unchanged
[common lookup service](../../../../../core/fusion-api/apps-common/lookups/SKILL.md)
for supported reads and [Core Data Loader](../../../../../core/data-loader/SKILL.md)
for every FSM write. Reviewers are the Collections Product POC developer, PM and QA.

## Scope and current boundaries

Eligible existing types require ViewApplicationId 695 and independently verified
IEX ownership and task-specific parent evidence; no name allowlist applies. Resolve
the exact configured reference set per request; do not default COMMON or infer a
BU. A type name/prefix, visible row or User configuration level does not establish
write permission. Other families and definition create/update remain unqualified
write capabilities; never switch tasks or views to bypass this scope.

Create permitted codes; update Meaning, Description, DisplaySequence,
EnabledFlag, StartDateActive, EndDateActive and Tag under an eligible parent.
Create/update permitted translation text with exact parent and language context.
Tag updates require a User-level parent; an Extensible parent cannot change Tag.
The task-owned runtime applies code/translation policy to the common seven-command
offline package protocol. It performs no HTTP or mutation. Explicit clearing,
physical delete, key rename, requested DFF without exact configuration evidence
and definition/security/module changes are unqualified. Preserve omitted values
and unrelated types, codes and translations. Status/end-date changes are updates,
not deletion; restoration is a fresh governed update with new target evidence.
Rollback construction requires --target-evidence containing freshly reviewed
prerequisites bound to the current baseline; forward receipts are never reused. No maximum volume or transactional rollback is claimed.

## Explicit Core Lookup REST assessment

For an explicitly selected Generic Lookup REST request, use the existing Core
Apps Common Lookups service and the GET-only task reader with
`--assess-rest-contract`. Resolve the exact verified existing IEX parent at view 695,
follow returned opaque links and retain actor verification. The assessment
reports actual advertised POST/PATCH methods and editable code fields; it never
authorizes a write. Payables' view-200 routing rule and code-update ban are
Payables-specific policies, not restrictions inferred for IEX view 695.

Code POST/PATCH is an advertised service capability, subject to exact set
association, independent write authority and the operation-specific contract.
Standalone code translations are GET-only in the assessed service. A nested
translation request schema is not proof of target deep-write behavior; translation
writes through REST remain unqualified. Never infer the reference set from a
missing SetCode/SetId attribute. Preserve the original FSM code/translation
workflow for explicitly selected imports; REST contract assessment does not
qualify or execute those imports. The project's active-binding gate remains
required before any Fusion mutation. No Core path may be written.

## Source-Backed Task Behavior

- Identify code records by LookupType, LookupCode, ViewApplicationId and explicit SetCode; translation identity adds the exact parent key and Language. No reference-set or BU default is inferred.
- Resolve each requested existing parent at view application 695 through fresh task-specific evidence. Independently verify IEX ownership, existence, current configuration level, configured set and effective write privileges. A type name, prefix or view alone is insufficient; missing/foreign/unqualified parents stop.
- Code and explicit translation creates serialize ChangeSinceLastRefresh=N as a required technical default, following the delivered Expenses pattern. Disclose the default; reject other flag values and flag update input. Application-created translation propagation remains subject to target qualification.
- Code create requires Meaning and the complete natural key. EnabledFlag defaults to Y only on code create; omitted update fields retain their prior values.
- Code update permits Meaning, Description, DisplaySequence, EnabledFlag, StartDateActive, EndDateActive and Tag. Identity, definition/security/module fields and service-owned audit fields cannot be supplied as editable values.
- Translation create requires Meaning, Language and SourceLang with verified installed-language context; derive duplicated parent transport columns only from that translation's exact key. Translation updates permit Meaning and Description.
- User-level parents permit the qualified operations subject to authorization. System-level parents stop. Extensible-level updates additionally require proof that the target code is customer-created; visible seeded definitions do not establish write eligibility.
- Validate strict calendar dates and the resulting start/end order, canonical enabled codes, supported integer sequence values, field lengths where units are established, and exact translation-parent association before packaging.
- Baseline-aware preparation requires one reviewed target receipt bound to the baseline hash, environment, release, actor and exact identity, including independent write-privilege evidence. Read visibility cannot satisfy that permission requirement.
- Preserve omitted fields and unrelated records and validate the whole bulk/mixed request before a candidate. Nonseeded export filtering limits absence evidence; transactional rollback and maximum supported volume are unproven.
- Physical deletion, identity renaming, explicit clearing, type-definition changes and unqualified DFF requests are unsupported by this task. Restoration requires a fresh current baseline and fresh reviewed target evidence followed by the active workflow's candidate-specific approval; create cleanup remains to be qualified.

## Read order

1. [Input and physical-field contracts](ora-resource/ora_input_validation.md).
2. [Target evidence](ora-resource/ora_reference_lookups.md) and
   [dependencies](ora-resource/ora_dependency_readiness.md).
3. [Defaults](ora-resource/ora_defaulting_rules.md),
   [design policy](ora-resource/ora_design_enforcement.md) and
   [failure handling](ora-resource/ora_error_handling.md).
4. [Lookup contract](references/lookup-contract.md) and
   [guarded execution](references/guarded-execution.md) before a protected call.

Select this exact task in ora-resource/ora_rule_registry.json, require a ready
acyclic graph with valid source anchors and follow its declared start/prerequisite/
outcome transitions. Missing/unknown results stop the task. A successful rule
terminal is validation only; active Run Book/Data Loader retain orchestration,
immutable candidate validation, business design confirmation, execution approval
and one-submission controls. No task resource or runtime submits to Fusion.

## Guarded workflow

Select the existing project and expected acting username explicitly. Use the
task-bound guarded read/export/adapter/loader entry points, retaining the parent's
fixed origins, actor checks and selected-project containment. Do not use generic
REST writes, direct import services, browser upload or another task's wrapper.
The parent dependency must include this exact task registration; missing support
stops execution. Existing Core cache-isolation holds remain open and are not
resolved by task consumer guards.

Obtain a fresh exact-task template/current export and applicable target reads;
resolve type/code/view/set/language identity and authorization before packaging.
Normalize only explicit business intent, source-backed defaults and reviewed
target evidence. Ask bounded questions for material gaps. Validate the entire
bulk/mixed design before one candidate; reject known-invalid rows. Preserve exact
template headers and baseline metadata bytes. Use the declared guarded adapter
for deterministic build and independent validation. A valid package is not live
qualification or approval.

Present the complete business design, then follow the active Core's separate
immutable preview/approval protocol. Submit once. On failure or uncertainty,
establish actual persisted state through the selected status/export workflow
before another candidate; never retry a live write automatically. Require a
terminal successful process with zero failed rows and no unresolved warnings,
then reconcile every requested value and all applicable preservation requirements
against a fresh exact-task export. Verify the dependent UI choice where useful.
State unexecuted checks and cleanup/retained-row limitations explicitly.

## Release and evidence

Use matching exact-task evidence for the selected environment/release and record
compatibility gaps. Reviewed public documentation is 26D; indexed implementation
evidence and a newer-pod export do not prove behavior on every release. Refresh
the contract before execution. Store exports only in the selected project's
untracked exports directory and credentials/tokens only in approved external
storage. Record project artifacts, skill runs and token usage per manifest.


<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: FUN_APP_GENERIC_LOOKUP_TRANSLATION::ChangeSinceLastRefresh, FUN_APP_GENERIC_LOOKUP::ChangeSinceLastRefresh, FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::EnabledFlag, FUN_APP_GENERIC_LOOKUP::EndDateActive, FUN_APP_GENERIC_LOOKUP::LookupCode, FUN_APP_GENERIC_LOOKUP::LookupType, FUN_APP_GENERIC_LOOKUP::Meaning, FUN_APP_GENERIC_LOOKUP::StartDateActive, FUN_APP_GENERIC_LOOKUP::Tag, FUN_APP_GENERIC_LOOKUP::ViewApplicationId, FUN_APP_GENERIC_LOOKUP::SetCode, FUN_APP_GENERIC_LOOKUP_TRANSLATION::Description, FUN_APP_GENERIC_LOOKUP_TRANSLATION::Language, FUN_APP_GENERIC_LOOKUP_TRANSLATION::LookupCode, FUN_APP_GENERIC_LOOKUP_TRANSLATION::LookupType, FUN_APP_GENERIC_LOOKUP_TRANSLATION::Meaning, FUN_APP_GENERIC_LOOKUP_TRANSLATION::SourceLang, FUN_APP_GENERIC_LOOKUP_TRANSLATION::ViewApplicationId, FUN_APP_GENERIC_LOOKUP_TRANSLATION::FUN_APP_GENERIC_LOOKUP.LookupType, FUN_APP_GENERIC_LOOKUP_TRANSLATION::FUN_APP_GENERIC_LOOKUP.LookupCode, FUN_APP_GENERIC_LOOKUP_TRANSLATION::FUN_APP_GENERIC_LOOKUP.ViewApplicationId, FUN_APP_GENERIC_LOOKUP_TRANSLATION::FUN_APP_GENERIC_LOOKUP.SetCode -->
<!-- fscr-update-fields: FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::EnabledFlag, FUN_APP_GENERIC_LOOKUP::EndDateActive, FUN_APP_GENERIC_LOOKUP::Meaning, FUN_APP_GENERIC_LOOKUP::StartDateActive, FUN_APP_GENERIC_LOOKUP::Tag, FUN_APP_GENERIC_LOOKUP_TRANSLATION::Description, FUN_APP_GENERIC_LOOKUP_TRANSLATION::Meaning -->


## Required existing parent context for translation packages

An explicit translation create/update under an existing code requires that exact
code row in the same FSM package. The task runtime derives it from the fresh
current-data baseline when no explicit code operation already supplies it.
Deduplicate by LookupType/LookupCode/ViewApplicationId/SetCode. Preserve all
parent business values, including EnabledFlag and existing blanks; blank only
the declared audit columns. This is required transport context, not a new
business operation, default, parent creation, privilege grant or permission to
edit a service-owned field. The business preview discloses these extra rows.
Missing/mismatched parent evidence stops before output. Explicit code operations
remain subject to normal code policy; a parent context cannot override them.
Validate the exact parent row and independently reconcile parent presence and
business-value preservation. A TL-only business request is supported; a physical
translation-only package without its required parent is rejected. Scope and
write authority remain with the selected task/actor and native FSM validation.
Parent context follows exact-task hierarchy metadata and observed importer
validation. Refresh the task metadata and qualify behavior for the selected
release; no other field, parent, volume or release is qualified by this rule.

### Offline runtime ownership

The Builder customer-runtime contract places this offline adapter in the task
folder. It prepares only Manage Collections Lookups data: every public package
operation requires the adjacent exact task, package, normalization and semantic
model. Alternate task/descriptor models are unsupported. Developer-only legacy
test overlays may restore test controls without changing these product sections.
IEX rules remain in `scripts/lookup_policy.py`. The seven-command protocol is a
task preparation boundary; it is not a general package service. Authentication,
Run Book, Task Hook, approval, upload, initiation and status remain with Core.
