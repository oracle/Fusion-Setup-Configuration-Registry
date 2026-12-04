# Resource Types REST Execution

## Route Selection

`ora_rest_execution` is the default and only execution direction. The task-owned adapter and shared Core REST client perform current-state preflight, immutable preview, explicit approval, no-retry writes and GET verification. Reject other directions before transport; do not delegate to a loader or substitute another endpoint family.

## Machine-Readable Operation Contract

```json
{
  "schemaVersion": "1.0",
  "taskCode": "ORA_FFS_TS_RESOURCE_TYPES",
  "defaultDirection": "ora_rest_execution",
  "executionDirections": {
    "ora_rest_execution": {
      "orchestration": "pillar-direct-rest",
      "executorSkill": "core.fusion-api.rest-api-client"
    }
  },
  "operations": [
    {
      "operationId": "put-resource-type",
      "method": "PUT",
      "pathTemplate": "/api/field-service/configuration/v1/resourceTypes/{label}",
      "requiredBodyFields": [
        "name",
        "active",
        "role",
        "translations"
      ],
      "requiresCurrentState": true,
      "requiresExactPreview": true,
      "requiresExplicitApproval": true,
      "retryPolicy": "never",
      "verification": {
        "method": "GET",
        "pathTemplate": "/api/field-service/configuration/v1/resourceTypes/{label}"
      }
    }
  ]
}
```

## OFSC Metadata Endpoints

| Action | Logical OFSC Metadata path | Actual path |
|---|---|---|
| List Resource Types | GET `/api/field-service/configuration/v1/resourceTypes` | `/api/field-service/configuration/v1/resourceTypes` |
| Read Resource Type | GET `/api/field-service/configuration/v1/resourceTypes/{label}` | `/api/field-service/configuration/v1/resourceTypes/{label}` |
| Create or update Resource Type | PUT `/api/field-service/configuration/v1/resourceTypes/{label}` | `/api/field-service/configuration/v1/resourceTypes/{label}` |

The Core REST client must receive the actual `/api/field-service/configuration/v1/`
paths because it does not rewrite logical OFSC Metadata aliases. Authenticate only
with `core.auth.fusion-oauth-authentication` through that client; do not use browser
automation or a separate HTTP client.

## Execution Rules

1. Read the workbook in free format. Require its `Resource Types` sheet, unique non-empty labels, unambiguous Active values, and applicable RT design-rule evidence; do not require an implementation template.
2. Require an active English language from the metadata language collection: `en` or `en-*`, including `en-US`.
3. The Configuration API PUT accepts `active`, `name`, `role`, `translations`, `features`, `loadThreshold`, `costOfTime`, `travelAllowance`, and `statistic`. On update, project the confirmed nested writable fields from a complete baseline before applying explicit workbook selections. Omitted nested values receive defaults and can reset existing settings. Block incomplete baselines and enabled features whose write contract is unknown. Strip read-only metadata. For a new Resource Type, send `If-None-Match: {label}` with explicit create defaults. Do not invent a `capabilities` object.
4. GET the Resource Types collection and then GET each requested label. Only an actual `HTTP 404` response means a create candidate; text such as OAuth or browser output containing `404` is an error, not a create candidate.
5. Build an immutable preview with environment identity, selected route, method, logical path, request body, current-state baseline, and SHA-256 checksum.
6. Require explicit approval matching that exact checksum immediately before ordered PUT execution. Never retry a PUT automatically and never change routes after a failure.
7. After every successful PUT, GET and compare the approved fields. Account for bounded read-after-write delay with up to eight GET-only confirmation attempts, three seconds apart; never retry the PUT. If the final read-back still differs, stop immediately; do not send any later PUT or auto-rollback.
8. Persist only redacted diagnostics and run evidence under `project/{project_id}`. Never persist credentials, OAuth tokens, or customer payloads.

## Synthetic API Test Fixture

For endpoint contract testing only, the runner accepts `--test-payload-file`. It must
contain exactly one PUT to an `fscr_test_` label and a body containing exactly `name`, `active`, `role`, and `translations`. Existing synthetic targets still receive the full writable baseline preservation projection. This route is not workbook authoring and must never target a
customer Resource Type. It follows the same preview, checksum approval, no-retry,
and GET verification gates.

## Verified write scope

Resource Type Details is optional for basic name/active/role metadata. Missing narrative evidence is a review warning. Explicit capability, cost, travel, load and statistics selections use the confirmed nested write mappings. Recognize both canonical headers and the documented teamwork aliases; conflicting aliases block preview. Explicit workbook travel allowance selections support modes 0 and 1. Mode 2 requires positive unpaidStartTravel/unpaidFinalTravel minutes, whose workbook mapping is unsupported; reject an explicit mode 2 before any REST lookup. When the selection is omitted, preserve the existing mode and unpaid-minute values from the complete baseline. Route into Sub-Buckets remains blocked because its writable mapping is unresolved. Changing Load Metric to a non-default enum also blocks until its exact writable enum is confirmed; existing units are preserved. Preserve all other mapped settings and include them in approval and GET verification. GET fields alone are not proof of write support.

## Configuration payload preservation and completeness

For a new `field_resource`, initialize the role-required `features.queueOwner`,
`features.trackLocation`, and `features.allowUsers` to `true`. The role also fixes
`bucket`, `allowChildProviders`, `warehouse`, and `maintenanceResource` to `false`.
These are role constraints, not optional routing selections: `routingAssign` and
`quota` still follow the explicit workbook decisions. Show location tracking and
user support explicitly in the exact approval preview. Apply these creation
defaults only to absent resources; never use them to reset an existing baseline.
Creation also applies the following role-required true flags; other flags begin
disabled, with optional selections applied only where the role permits them:

| Role | Required true flags |
|---|---|
| `field_resource` | `queueOwner`, `trackLocation`, `allowUsers` |
| `bucket` | `bucket`, `allowChildProviders`, `allowUsers` |
| `tool`, `vehicle` | `queueOwner`, `trackLocation`, `allowUsers`, `participate` |
| `organization_unit` | `allowChildProviders`, `allowUsers` |
| `warehouse` | `warehouse` |
| `mnt_resource` | `queueOwner`, `maintenanceResource` |

Reject explicit creation choices that conflict with fixed or normalized role
flags, including disabled team participation for Tool/Vehicle. Routing assignment
is supported only for Field Resource and Bucket in this workflow. Maintenance
resources keep the role-constrained optional flags disabled. Never normalize an
existing baseline using these creation defaults.

Source: Configuration Provider `ResourceTypeRestrictionsResolver.java`,
role policies and `FixedFlagRule.apply` at main commit
`1ab83997f1afc6affe9c136ef5fa420f5cf81a4e`,
reviewed 2026-11-14. Explicit mismatches on creation are rejected; omitted fixed
flags are normalized. Target API rejections separately confirmed the queue and
tracking constraints. Source review does not establish the target deployed build
or a successful create. The draft role matrix must
not override this implemented policy.

Preserve an existing `features.shiftStartMethod` in the PUT body and read-back
comparison. `clock_in_button` is supported for every role; `first_action` is
supported only for `field_resource`. Reject an unknown value or a role change
that would invalidate the preserved value. A missing/null value remains omitted,
using the server's existing-value fallback. Other unknown enabled/non-default
feature keys still block preview. This mapping is supported by `Features.java`,
`UpsertResourceTypeRequest.java`, `ResourceTypeValuesAssembler.java`
(`toUpdateValues`, `resolveShiftStartMethod`), and `Constant.java` at the same
source commit, reviewed 2026-11-14. It is source verification, not a fresh live
write or proof of deployed-build equivalence.

Nested write mappings are validated against the Configuration API contract. Preserve full writable `features`, `loadThreshold`, `costOfTime`, `travelAllowance`, and `statistic` state during updates; absent baseline sections block preview. Teamwork source aliases map to the same fields as canonical headers and conflicting values block. Read-only GET metadata is excluded.

All executable metadata and reference lookups use `/api/field-service/configuration/v1`. Public Metadata API documentation supplies field semantics where applicable; it does not imply an executable alias or override the selected Configuration API contract. The target deployment still requires its normal routed preflight and approval checks.
