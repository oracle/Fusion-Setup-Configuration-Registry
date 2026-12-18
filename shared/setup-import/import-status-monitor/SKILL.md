---
skill_id: "shared.setup-import.import-status-monitor"
name: "Import Status Monitor"
description: "Provides the import status monitor shared setup capability for Oracle Fusion Cloud implementation workflows."
layer: "shared"
pillar: "Common"
type: "import"
execution_mode: "hybrid"
owner_team: "Shared implementation enablement team"
version: "0.1.0"
inputs: 
  - "fusion_environment_context"
  - "request_payload"
  - "execution_options"
outputs: 
  - "execution_result"
  - "diagnostics"
  - "audit_summary"
  - "token_usage_record"
depends_on: []
uses_core: []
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
  - "May connect to a Fusion environment when implemented and approved."
required_privileges: 
  - "Fusion privileges appropriate to the requested operation"
---

# Import Status Monitor

## Purpose

Provides the import status monitor shared setup capability for Oracle Fusion Cloud implementation workflows.

## When to Use

Use this shared skill when another router, shared, or pillar skill needs a reusable cross-pillar setup import or export capability instead of duplicating implementation-specific connection, loading, export, import, or diagnostic logic.

## Inputs

- `fusion_environment_context`
- `request_payload`
- `execution_options`

## Outputs

- `execution_result`
- `diagnostics`
- `audit_summary`

## Implementation Notes

This file defines the contract for the capability. Implementations must record request parameters, environment identity, side effects, and any job or API identifiers returned by Fusion.

## Preflight

Confirm the originating import skill, target environment/profile, entity scope,
saved ProcessId and original process binding before monitoring. Validate the
selected project, writable diagnostic paths, authentication/access and the
caller's polling limit. This contract declares no polling executor: use only an
implemented result helper selected by the owning import workflow. If none is
available, stop with the missing capability; do not construct a direct REST
fallback or start another import.

## Failure handling

Follow [Error Handling Guidelines](../../../governance/error-handling-guidelines.md) for failure classes and diagnostic fields.

Use the guideline failure classes for invalid/mismatched process bindings,
authentication/privilege, transport/API, process and persistence failures.
Missing executor guidance blocks monitoring and must not be reported as success.
Monitoring is read-only: never upload a ZIP, resubmit an import or replay a write.
A safe status read may refresh a rejected cached token once through the owning
auth workflow; stop on remaining authorization or transport errors.

At the owner's polling limit, stop, save the existing ID and last status, and
report environment, entity scope, elapsed wait and the supported next-check
command; ask before another window. Retrieve available ProcessLog/status details
on terminal failure via that helper. Unknown status remains unresolved even if
a completed flag is set. Preserve partial results and redacted diagnostics in
the selected project with stage, failure_class, message, recommended_action,
external IDs and artifact_refs; keep the owning importer's status/exit contract.

## Redaction

Redact diagnostic summaries and logs before saving or sharing them. Never print
or persist credentials, access/refresh tokens, token-cache contents, private keys,
Authorization headers or full base64 ZIP payloads. Keep customer row values out
of diagnostics; retain authorized setup packages only in the selected project's
untracked export/artifact destinations.
