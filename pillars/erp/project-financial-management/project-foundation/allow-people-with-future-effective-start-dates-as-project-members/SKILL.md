---
skill_id: "erp.project-financial-management.project-foundation.allow-people-with-future-effective-start-dates-as-project-members"
name: "Allow People with Future Effective Start Dates as Project Members Setup Task Guidance"
description: "Views or updates the existing Site value of PJF_ALLOW_FDE_AS_PM through Apps Common Profile Options."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_ALLOW_FUTUREDATED_PEOPLE_PROJECT_MEMBERS_PROFILE_OPT"
task_name: "Allow People with Future Effective Start Dates as Project Members"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.1.0"
inputs:
  - "fusion_environment_context"
  - "profile_option_request"
  - "project_context"
  - "execution_options"
outputs:
  - "profile_option_result"
  - "diagnostics"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.apps-common.profile-options"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/allow-people-with-future-effective-start-dates-as-project-members/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/allow-people-with-future-effective-start-dates-as-project-members/current/"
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
  - "Reads the fixed profile definition, level metadata, and Site value in the selected environment."
  - "After approval, delegates one existing Site-value update to Apps Common Profile Options and verifies the saved value."
  - "Records sanitized run evidence and token usage in the selected project."
required_privileges:
  - "FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV for a Site-value update"
---

# Allow People with Future Effective Start Dates as Project Members

## Purpose

View or set the existing Site value of `PJF_ALLOW_FDE_AS_PM` for setup task
`PJF_ALLOW_FUTUREDATED_PEOPLE_PROJECT_MEMBERS_PROFILE_OPT`. The
`PJF_YES_NO` lookup maps Yes to `Y` and No to `N`. The delivered
Site value is `Y`. Treat the saved target value as the baseline and require
an explicit update value. The profile controls whether eligible people with
future effective start dates can be selected as project members in supporting
flows. Project membership and assignment dates are managed by those flows.

## Usage

- “Show whether people with future effective start dates can be project members” requests a view.
- “Allow people with future effective start dates as project members” requests Yes.
- “Set Allow People with Future Effective Start Dates as Project Members to No” requests No.

Use one selected FSCR project and registered Fusion environment. The
`profile_option_request` contains `operation: view` or `operation: set`
and, for set, an explicit `allow_future_people` of Yes, No, Y or N.
An omitted operation with an explicit value selects set. Omitting both selects
view. An explicit set with no value, or view with a value, is invalid. Ask for
clarification when the business intent is ambiguous. The only writable field
is the existing Site value. Scope, profile identity, application, module,
profile definition and level flags are fixed or read-only.

## Runtime Rule Execution

1. Load the single matching ready schema-version 3.0 task from
   `ora-resource/ora_rule_registry.json` and its owning Markdown rules.
   Check known actions, unique node IDs, valid source anchors and resolver
   names, satisfiable prerequisites and transitions, and complete reachable
   rules. Stop on ambiguous or incomplete resources. Registry compilation and
   planning are development checks.
2. Start at the declared node and follow the observed outcome's exact
   transition. Require successful prerequisites for the current run. Apply
   only the declared lookup, input, defaulting or design rule. Use the
   [Apps Common Profile Options workflow](../../../../../core/fusion-api/apps-common/profile-options/SKILL.md)
   and its referenced client for Fusion reads and the approved update.
   Bind the runtime configuration and Fusion identity to the selected project.
   When the cache cannot be tied to the intended identity, use the provider's
   fresh login and a dedicated private cache in the approved authentication
   store via its `--force-login` and `--token-cache` options. Keep that cache
   scoped to the same run and identity. Stop if the authentication context
   changes before dispatch.
3. A view returns the verified saved value or unconfigured status. An
   equal-value set returns a verified no-op. Both paths complete without
   write approval or dispatch. A set against a verified missing Site row
   returns an issue. `UPDATE_READY` hands off validated facts for the
   execution contract below. It carries neither approval nor a saved result.

## Preflight and Approved Site Update

1. Read the exact active profile, level rows and complete Site collection.
   Confirm the exact Site item agrees with the collection. An existing row
   must contain `Y` or `N`. A failed read, disagreement or incomplete page
   blocks dispatch. For a changed set, require enabled and updatable SITE
   flags and advertised PATCH support for `ProfileOptionValue`.
2. Preview the registered environment, Fusion identity, environment-wide
   effect, fixed profile and Site key, before and after codes and labels,
   method, resource, and exact JSON body. Require explicit approval bound to that preview
   immediately before delegation. Fusion checks
   `FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV` on the approved request.
3. Refresh the definition, levels, complete Site collection, exact item and
   PATCH capability immediately before dispatch. If the requested value is
   already present, reconcile as a verified no-op. Any other material drift
   requires a new preview and approval. The refresh is a read-before-write
   check. Schedule a controlled administrator window when concurrent
   changes are possible.
4. Delegate exactly one **PATCH** through Apps Common Profile Options.

   ```text
   /fscmRestApi/resources/11.13.18.05/profileOptions/PJF_ALLOW_FDE_AS_PM/child/siteProfileOptionValues/SITE
   ```

   Send only `ProfileOptionValue` with the approved `Y` or `N`. For Yes,
   the exact body is `{"ProfileOptionValue":"Y"}`. Bind the shared workflow
   to the approved target, Site baseline, endpoint and payload.
5. Independently read the Site item and complete collection after dispatch.
   Verify the requested code and preservation of definition and level business
   metadata. Report verified saved state separately from the result observed
   by a consumer in a fresh Fusion session. After a verified change, tell the
   user to sign in again to check project-member eligibility.

## Error Handling and Evidence

This release supports View and Set on an existing Site item. Missing-row
creation, removal, clearing, alternate levels and FSM operations return an
unsupported-operation result. The catalog's FSM flags identify setup task
capability. This implementation has an executable Apps Common Profile Options
route for View and Set.

Classify failures under `governance/error-handling-guidelines.md` as
input, identity, authorization, transport, Fusion API, approval, receipt
persistence, or verification failures. Use the provider's bounded REST
timeout. On timeout or an uncertain update, retain the observed status
and reconcile through reads before considering any separately approved
action. A rejected update or failed readback has no automatic retry,
compensation or UI fallback.

Record task identity, target alias, request fingerprint, completed rule path,
sanitized before/after values, approval and receipt references, verification,
status and one safe next action using the declared project services. Persist
the sanitized run record and token-use entry. Redact credentials, bearer
tokens, authorization headers, private keys and sensitive profile values
from diagnostics. Keep opaque links and raw responses out of project records.

## Source Basis

- Effective task catalog and the supplied Fusion task screenshot establish task
  identity and the Site-level setup control.
- FusionApps `fusionapps/prj/pjf/db/data/PjfCommon/SetupBusinessObjectAttributeValueSD.xml`
  lines 325–327 link the task to `PJF_ALLOW_FDE_AS_PM`.
- FusionApps `fusionapps/prj/pjf/db/data/PjfCommon/ProfileOptionSD.xml`
  lines 195–245 record the validation lookup, delivered Site value and level
  capabilities. `StandardLookupTypeSD.xml` in the same folder defines
  `PJF_YES_NO` codes `N` and `Y` at lines 20162–20196.
- Apps Common Profile Options supplies the Site item read and update contract.
