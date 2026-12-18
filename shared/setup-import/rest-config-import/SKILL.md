---
skill_id: "shared.setup-import.rest-config-import"
name: "Rest Config Import"
description: "Provides the rest config import shared setup capability for Oracle Fusion Cloud implementation workflows."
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

# Rest Config Import

## Purpose

Provides the rest config import shared setup capability for Oracle Fusion Cloud implementation workflows.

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

This skill is a capability contract without a declared REST import executor.
Before execution, require an implemented owning workflow/client for the exact
resource and operation; otherwise stop with the missing capability. Do not
invent endpoints or substitute a direct REST call. For a supported delegated
route, validate the target identity/profile, authentication/scope and privileges,
resource metadata, JSON payload and input files, selected project/output paths,
overwrite policy and exact live-operation approval before any side effects.
Use that route's preview/dry-run when supported.

## Failure handling

Follow [Error Handling Guidelines](../../../governance/error-handling-guidelines.md) for failure classes and diagnostic fields.

For a missing executor, report the unsupported route and required next action;
do not claim an import was attempted. Classify actual validation, metadata,
auth/privilege, transport/API, process and persistence failures using the
guideline taxonomy. Preserve any request/job IDs and partial successes from a
delegated implementation. Never retry POST/PATCH/DELETE after an ambiguous
failure without idempotency protection or explicit approval. Token refresh may
retry a safe read once through the owning auth workflow.

Use the delegated route's polling deadline; on timeout stop, save the last
status and IDs, report environment, operation, elapsed wait and supported resume
guidance, and ask before another window. Retrieve available failure/status logs
through the declared client. Persist redacted diagnostics in the selected
project with stage, failure_class, message, recommended_action, external IDs,
artifact_refs and partial errors. Record failure/unresolved results accurately;
this documentation does not implement an executor or define new exit codes.

## Redaction

Redact diagnostic summaries and logs before saving or sharing them. Never print
or persist credentials, access/refresh tokens, token-cache contents, private keys,
Authorization headers or full base64 ZIP payloads. Keep customer row values out
of diagnostics; retain authorized setup packages only in the selected project's
untracked export/artifact destinations.
