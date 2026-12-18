---
skill_id: "shared.setup-export.functional-area-export"
name: "Functional Area Export"
description: "Exports Oracle Fusion functional-area CSV template/spec packages by default; exports setup data only when explicitly requested."
layer: "shared"
pillar: "Common"
type: "export"
execution_mode: "hybrid"
owner_team: "Shared implementation enablement team"
version: "0.1.0"
inputs:
  - "fusion_environment_context"
  - "request_payload"
  - "execution_options"
outputs:
  - "export_package"
  - "template_package"
  - "process_log"
  - "diagnostics"
  - "audit_summary"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.fsm-csv-export"
  - "core.auth.fusion-oauth-authentication"
uses_core:
  - "core.auth.fusion-oauth-authentication"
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
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects:
  - "Connects to a Fusion environment when approved."
  - "Uses the shared FSM CSV export engine to create a setup offering CSV export or template export scoped by FunctionalAreaCode."
  - "Writes exported ZIP or process log artifacts to the local workspace."
required_privileges:
  - "Fusion privileges appropriate to find setup feature codes and run setup offering CSV export"
---

# Functional Area Export

## FSM Run Book exception

Read [FSM prerequisites](../fsm-csv-export/references/prerequisites.md) before applying framework gates.
This skill does not require Run Book creation or an active Run Book.

## Purpose

Exports a CSV template/spec package for one Oracle Fusion functional area by
default. It exports setup data only when explicitly requested. This is a
hierarchy wrapper over `shared.setup-export.fsm-csv-export`; it resolves
Offering and Functional Area feature codes when names are supplied, then
delegates create/poll/download/package behavior to the shared FSM CSV export
engine.

## REST Flow

1. Resolve `OfferingCode` from
   the effective offering catalog, and
   `FunctionalAreaCode` from
   the effective functional-area catalog when the
   user supplies names instead of codes; fall back to the Fusion `features`
   resource when the local catalog has no match.
2. By default, create a `setupOfferingCSVTemplateExports` process with both
   codes.
3. Poll `SetupOfferingCSVTemplateExportProcess/{ProcessId}`.
4. Download `FileContent` on success or `ProcessLog` on error.

Unless the user explicitly asks for setup data, use the template/spec route:
`setupOfferingCSVTemplateExports` with both `OfferingCode` and
`FunctionalAreaCode`, polling `SetupOfferingCSVTemplateExportProcess/{ProcessId}`
and downloading only the template/spec ZIP from `FileContent`. Pass `--data`
only for an explicit setup-data request; it uses `setupOfferingCSVExports`,
which returns CSV files populated with current values.

Oracle references:

- https://docs.oracle.com/en/cloud/saas/applications-shared/26b/farca/Find_Offering_Code.html
- https://docs.oracle.com/en/cloud/saas/applications-shared/26b/farca/Offering_CSV_Export.html
- https://docs.oracle.com/en/cloud/saas/applications-shared/26b/farca/api-setup-offering-csv-exports.html

## Project Scripts

Run from the repository root:

```bash
python3 shared/setup-export/functional-area-export/scripts/export_functional_area_csv.py \
  --offering-name "Order Management" \
  --functional-area-name "Order Management" \
  --token-cache auto \
  --wait-seconds 300
```

For an explicit setup-data request:

```bash
python3 shared/setup-export/functional-area-export/scripts/export_functional_area_csv.py \
  --offering-name "Order Management" \
  --functional-area-name "Order Management" \
  --data \
  --token-cache auto \
  --wait-seconds 300
```

When codes are already known:

```bash
python3 shared/setup-export/functional-area-export/scripts/export_functional_area_csv.py \
  --offering-code DOO_ORCHESTRATION \
  --functional-area-code ORA_DOO_ORDER_MANAGEMENT \
  --token-cache auto \
  --wait-seconds 300
```

The script imports:

```text
shared/setup-export/fsm-csv-export/scripts/fsm_csv_export_engine.py
```

## Inputs

- `fusion_environment_context`
- `request_payload`: offering name/code and functional area name/code.
- `execution_options`: token cache, polling interval, wait timeout, output
  directory, optional existing `ProcessId`, and optional explicit `data` mode;
  template/spec mode is the default.

## Outputs

- `export_package`
- `template_package`
- `process_log`
- `diagnostics`
- `audit_summary`

## Implementation Notes

Do not duplicate FSM CSV export REST mechanics in this skill. Keep code lookup
and hierarchy-specific validation here, and call `shared.setup-export.fsm-csv-export`
for process creation, polling, download, diagnostics, and artifact packaging.

## Preflight

Before process creation, confirm the selected environment/profile and OAuth
scope, required access, entity identifiers, requested mode and payload shape.
Resolve OfferingCode and FunctionalAreaCode together; reject ambiguous names
or a functional area outside the selected offering.
Keep the current template/spec default and require an explicit setup-data
request for data mode. Review the exact endpoint and payload before approval;
do not send data-export criteria to a template endpoint. Confirm the selected
project, writable export destination and overwrite protections. For a supplied
ProcessId, verify the saved environment/scope/mode binding and use the existing
result route; never create a new export just to check status.

## Failure handling

Follow [Error Handling Guidelines](../../../governance/error-handling-guidelines.md) for failure classes and diagnostic fields.

Classify lookup/input, auth/privilege, transport, Fusion API, process and
artifact-persistence failures using the guideline taxonomy. Stop before process
creation on invalid input or missing approval. Preserve any returned ProcessId
immediately. Do not replay process creation after an ambiguous error; only a
safe read may retry once after cached-token refresh. A new submission requires
idempotency protection or explicit approval after checking existing evidence.

At the configured polling timeout, stop and save environment, scope/mode,
ProcessId, last status, elapsed wait and the existing result/resume command;
ask before polling again. On terminal failure, retrieve available ProcessLog or
status diagnostics through the delegated client. Preserve partial artifacts
and validation errors, and report the observed status and actual wrapper exit;
a downloaded file alone is not export success. Keep current status/package
validation rules unchanged. Persist redacted diagnostics under the selected
project with stage, failure_class, message, recommended_action and artifact_refs.

## Redaction

Redact diagnostic summaries and logs before saving or sharing them. Never print
or persist credentials, access/refresh tokens, token-cache contents, private keys,
Authorization headers or full base64 ZIP payloads. Keep customer row values out
of diagnostics; retain authorized setup packages only in the selected project's
untracked export/artifact destinations.
