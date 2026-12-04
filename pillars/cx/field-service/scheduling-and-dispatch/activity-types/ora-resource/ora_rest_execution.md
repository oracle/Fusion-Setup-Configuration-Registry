# Activity Types REST Execution

## Route Selection

`ora_rest_execution` is the default and only execution direction. The pillar owns workbook validation, current-state preflight, immutable previews, explicit approval, ordered writes and GET verification through the shared REST client. Other execution directions are rejected before transport.

## Machine-Readable Operation Contract

```json
{
  "schemaVersion": "1.0",
  "taskCode": "ORA_FFS_TS_ACTIVITY_TYPES",
  "defaultDirection": "ora_rest_execution",
  "executionDirections": {
    "ora_rest_execution": {
      "orchestration": "pillar-direct-rest",
      "executorSkill": "core.fusion-api.rest-api-client"
    }
  },
  "operations": [
    {
      "operationId": "put-activity-type",
      "method": "PUT",
      "pathTemplate": "/api/field-service/configuration/v1/activityTypes/{label}",
      "requiredBodyFields": [
        "label",
        "active",
        "groupLabel",
        "defaultDuration",
        "translations"
      ],
      "requiresCurrentState": true,
      "requiresExactPreview": true,
      "requiresExplicitApproval": true,
      "retryPolicy": "never",
      "verification": {
        "method": "GET",
        "pathTemplate": "/api/field-service/configuration/v1/activityTypes/{label}"
      }
    }
  ]
}
```

## Execution Rules

1. Resolve active languages, the selected group, and every Activity Type by label using the OFSC Metadata API before mapping a payload. Require an active English label: base `en` or a regional English label such as `en-US`; accept the API's boolean or legacy string representation of `active`.
2. Treat a `404` Activity Type read as a create candidate with optional capabilities disabled under the default policy. Treat a `200` as an update candidate: preserve the complete boolean feature state, colors, time-slot associations, segment settings and other-language translations from the baseline. Send only language/name translation fields, omitting GET-only languageISO metadata. Omit an unchanged record from the write preview and retain its unchanged count. The default builder does not authorize clearing existing settings; explicit feature changes require a separate assessed design and fresh exact preview. Incomplete or unmapped baseline features/translations block preview. Stop on any other read result.
3. Build an immutable preview containing selected direction, environment identity, method, path, request body, current-state summary, field-level diff, and SHA-256 digest. Any direction, body, path, environment, or current-state change invalidates it.
4. Require explicit approval bound to that digest immediately before each `PUT`. Do not retry a `PUT`, substitute a write, delete, or roll back. Unsupported execution directions stop before preview; no fallback is selected.
5. `ora_rest_execution` is a mutating route after its approval gate; its preflight GETs are not its terminal behavior. After each successful `PUT`, issue the declared `GET` verification and compare returned required fields with the approved request. Persist only redacted diagnostics and references under the project workspace. Do not fall back after a failure.

## OFSC Metadata Endpoints

| Action | Method | Relative path |
|---|---|---|
| Discover active languages | GET | `/api/field-service/configuration/v1/languages` |
| Read group | GET | `/api/field-service/configuration/v1/activityTypeGroups/{label}` |
| Read Activity Type | GET | `/api/field-service/configuration/v1/activityTypes/{label}` |
| Create or update Activity Type | PUT | `/api/field-service/configuration/v1/activityTypes/{label}` |

The shared REST client resolves these relative paths from the selected FSCR environment profile. Do not substitute a different endpoint family for this execution route.

## Explicit feature selections

Use canonical feature keys (for example `supportOfWorkSkills` or `features.supportOfWorkSkills`) as field names in vertical or matrix input. Nonblank true/false selections override that feature only. Blank or absent feature fields preserve existing values on replacement and default to false on creates. The complete merged feature object participates in approval and GET verification. Unknown `features.*` keys block input rather than silently dropping customer intent.

## Configuration payload preservation and completeness

Existing Configuration API responses may include the derived `features.warehouseVisit` flag. Accept that known response field without treating it as a workbook override. Preserve its group identity and verify the derived flag after the approved write. Unknown feature keys still block replacement.

All executable metadata and reference lookups use `/api/field-service/configuration/v1`. Public Metadata API documentation supplies field semantics where applicable; it does not imply an executable alias or override the selected Configuration API contract. The target deployment still requires its normal routed preflight and approval checks.
