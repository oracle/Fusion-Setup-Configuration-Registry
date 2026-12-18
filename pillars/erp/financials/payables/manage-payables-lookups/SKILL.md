---
skill_id: "erp.financials.payables.manage-payables-lookups"
name: "Manage Payables Lookups"
description: "Reads existing seeded Payables lookup types and codes in view 200. Delegates lookup-type text updates to Core Apps Common Lookups and code changes to FSM CSV import."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Payables"
functional_area_code: "FIN_PAYABLES_DEPLOYED"
task_code: "AP_MANAGE_PAYABLES_LOOKUPS"
task_name: "Manage Payables Lookups"
parent_skill_id: "erp.financials.payables"
available_flag: "Y"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
inputs: ["project_context", "fusion_environment_context", "lookup_request", "execution_options"]
outputs: ["normalized_request", "validation_result", "execution_result", "verification_result", "skill_run_record", "token_usage_record"]
depends_on: ["core.fusion-api.apps-common.lookups", "core.data-loader", "shared.setup-export.task-level-export"]
uses_core:
  - "core.data-loader"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.rest-api-client"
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
  required_fields: ["activity_start_time", "skill_id", "task", "trigger", "artifacts_written", "files_read", "estimated_input_tokens", "estimated_output_tokens", "estimated_total_tokens", "estimation_method", "notes"]
state_updates: ["design_decisions", "configuration_blueprints", "validation_results", "token_usage_records"]
workspace_outputs:
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payables/manage-payables-lookups/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
applicability:
  industries: ["All"]
  countries: ["All"]
  fusion_releases: ["Current Oracle Fusion Cloud release"]
side_effects: ["Reads lookup resources, delegates approved parent text PATCHes to Core Apps Common Lookups, and performs approved code FSM CSV imports."]
required_privileges: ["Fusion privileges for the selected lookup operation or FSM task export/import"]
---

# Manage Payables Lookups

## Purpose

Use AP_MANAGE_PAYABLES_LOOKUPS for existing Oracle-seeded Payables lookup types
and their associated codes in view application 200. Apply the Manage Payables
Lookups UI rules before delegating to the selected Core workflow.

## Supported operations

- **Read a type or its codes.** Use guarded Generic GET or an authoritative
  task read for the exact existing Oracle-seeded parent in Payables view 200.
  If REST does not show a requested code, use the
  [read-only Manage Payables Lookups UI fallback](references/generic-lookups.md#show-a-code-in-the-ui-when-rest-does-not-show-it).
  Showing a code does not require an FSM export.
- **Read a code creator.** Use guarded GET and the
  [code audit read](references/lookup-code-audit.md) for the exact code's own
  `CreatedBy`.
- **Update a lookup type.** Use
  [Core Apps Common Lookups PATCH](references/parent-patch.md) for requested
  Meaning or Description changes on User, Extensible and System types.
- **Add a lookup code.** Use task-routed FSM CSV for User or Extensible types.
  Use Common Set and verify that the code key is available.
- **Update a lookup code.** Use task-routed FSM CSV only when the current
  Manage Payables Lookups data export contains the exact code and reference
  set. Verify `LastUpdatedBy` and UI eligibility. Follow the
  [FSM update eligibility rules](references/fsm-code-create.md#check-whether-fsm-can-update-the-existing-code).
  For an existing code's Meaning or Description, use the languages saved for
  that exact code and set. If several exist, ask which language to change
  or whether to apply the change across all languages. For a source-language
  edit, change the requested fields and copy every other saved translation
  unchanged. Verify the translations against a fresh export after import.

Use view application ID 200 when omitted. Reject any explicit conflicting view,
custom parent, type creation, deletion or unsupported field. Roles and privileges
still apply in the target environment. For an explicit request to create a custom
Standard lookup type, use [Core Standard Lookups](../../../../../core/fusion-api/apps-common/lookups/references/standard-lookups.md)
in view 0, including for a Payables-owned module. If the requested lookup category
is ambiguous, confirm it before choosing a task.

## Reference Data Set for lookup codes

Use Common Set (SetId `0`, CSV SetCode `COMMON`) for every new code. Use it
when the request omits the set. If the user requests another set, explain that
Payables supports only Common Set for new codes and block the requested row.
Reference Data Set is read-only for existing codes. Preserve the exact
current set in the base and translation CSVs, including existing codes in
other sets. A different CSV set can insert a second row for the same code.

## Preserve REST access

`RestAccessSecured` is **preserve-only**. Reject requests to change or clear it.
Omit it from parent PATCH. Keep both lookup-type CSVs header-only in every code
FSM package, including supplied ZIPs.

## Authenticated account

Follow the [Payables account contract](../references/authenticated-actor.md).
Use [guarded REST](../scripts/guarded_rest.py) under AP_MANAGE_PAYABLES_LOOKUPS
for the task's GETs and the [guarded Data Loader](../scripts/guarded_data_loader.py)
for FSM. Bind each later operation to the same selected Fusion account.
Core Apps Common Lookups owns parent PATCH preview, approval and execution via
the guarded in-process Core REST adapter. Core Data Loader owns code FSM
exact-artifact approval and execution.

## Read order

1. [Input validation](ora-resource/ora_input_validation.md).
2. [Reference resolution](ora-resource/ora_reference_lookups.md).
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
4. [Defaults](ora-resource/ora_defaulting_rules.md).
5. [Business policy](ora-resource/ora_design_enforcement.md).
6. [Errors and verification](ora-resource/ora_error_handling.md).

For task rules, select AP_MANAGE_PAYABLES_LOOKUPS in the compiled
[registry](ora-resource/ora_rule_registry.json). Before proceeding, check task
identity, ready status, the start node, unique node IDs, an acyclic graph, each
reachable source anchor and resolver, action, prerequisite and transition. Stop
if the graph or source is missing, inconsistent or not ready.

Start at the declared start node. Run each applicable action after its
prerequisites pass. Record each node’s sanitized evidence and outcome, then
follow the matching transition to a terminal. Stop if any outcome is missing
or unrecognized. The graph returns validation to the selected Core workflow.
Route lookup-type text changes to Apps Common Lookups and code changes to
Data Loader FSM.

## Resolve evidence and validate the change

1. Select the environment, exact LookupType and view 200. Resolve a single
   current parent and verify Payables ownership and Oracle-seeded provenance.
   Reuse sufficient current export evidence, or use the exact
   [Generic REST parent finder](references/generic-lookups.md#exact-parent-resolution).
   Return read-only results without mutation approval.
2. For an existing code edit, find the exact code and reference set in the
   current task data export. If the export omits it, stop the FSM update and
   explain the manual UI option. Check the exported `LastUpdatedBy` before
   collecting values for the CSV. Stop if Oracle seed data last updated the
   code or the last updater is unknown. Follow the
   [FSM update eligibility rules](references/fsm-code-create.md#check-whether-fsm-can-update-the-existing-code).
   For eligible edits, read the exact current business values. For Extensible
   changes to Enabled or active dates, capture whether the task UI allows
   editing each requested field on that exact code and set with the selected
   account. The preview's `uiAccess` must reflect the current UI controls.
3. Run the local checker for each proposed mutation as part of task validation.
   For parent text, follow [Core Apps Common Lookups PATCH](references/parent-patch.md).
   For code changes, follow the [FSM workflow](references/fsm-code-create.md) for
   normalized evidence, CSV mapping, package validation, approval and execution. Apply
   Core Data Loader’s Task Hook rules. Run the
   [ZIP checker](references/fsm-code-create.md#check-the-final-zip-and-report-every-blocked-record)
   on the exact final archive before approval. Report every blocked row and
   why it is blocked. Retain the entire candidate until the user explicitly
   approves any exclusions. A revised candidate needs a fresh review and
   separate import approval.
4. For mixed requests, preview both routes and report each outcome separately.
   If any requested change is unsupported, explain it and keep the full request
   pending until the user explicitly approves any exclusion.
5. Verify the saved values on the exact affected rows. Track the PATCH or import
   result separately from readback. Report missing readback as unverified.

```bash
python3 pillars/erp/financials/payables/manage-payables-lookups/scripts/check_configuration_context.py \
  --preview '<lookup-change-preview.json>' --lookup-type '<exact type>' \
  --view-application-id 200 --response-page '<parent-page.json>' \
  --project-id '<project-id>' \
  --output 'project/<project-id>/artifacts/<new-configuration-receipt.json>'
```

Repeat response-page for every page. Receipt files require the selected project
ID and a new path in an existing directory under its `artifacts/` folder.
For a code update, also pass `--data-export '<original-data-export.zip>'`
and `--target-context '<selected-target.json>'`.
Use the checker without `--output` to return JSON on stdout.
This offline checker validates policy and
selects the Core route. For parent updates it returns the exact candidate PATCH
request for Core approval. For code changes it returns the Data Loader route.
Qualify evidence provenance, validate the exact request or archive, and verify
the saved result through the selected workflow.

## Durable results

Persist sanitized request fingerprints, rule outcomes, approval fingerprints,
HTTP result identifiers, verification results and a safe resume stage in the
project workspace. Register durable outputs and record the run and token usage.
Redact credentials, tokens, authorization headers and protected field values.
Keep temporary request bodies and protected responses out of tracked files
and durable reports. Never record a raw server error as safe diagnostics.

For failed or partially completed runs, include status, stage, failure_class,
message, recommended_action, environment, skill_id, artifact_refs and available
HTTP/process identifiers in the durable diagnostic. Record the checks performed;
preserve successful outputs and identify each failed unit in errors with stage,
entity_id, message, failure_class and recommended_action. The offline checker
receipt is an input to this workflow diagnostic, not a replacement for its
environment and execution context.

## Configuration levels and field rules

Configuration levels are U (User), E (Extensible) and S (System).
The [design rules](ora-resource/ora_design_enforcement.md) define which fields
the skill can change. Use the current FSM specification to map code fields to
the exported CSV headers.
