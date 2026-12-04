# Work Skills REST Execution

## Route Selection

`ora_rest_execution` is the default and only execution direction. The task-owned adapter and shared Core REST client perform current-state preflight, immutable preview, explicit approval, no-retry writes and GET verification. Reject other directions before transport; do not delegate to a loader or substitute another endpoint family.

## Machine-Readable Operation Contract

```json
{
  "schemaVersion": "1.0",
  "taskCode": "ORA_FFS_TS_WORK_SKILLS",
  "defaultDirection": "ora_rest_execution",
  "executionDirections": {
    "ora_rest_execution": {
      "orchestration": "pillar-direct-rest",
      "executorSkill": "core.fusion-api.rest-api-client"
    }
  },
  "operations": [
    {
      "operationId": "put-work-skill",
      "method": "PUT",
      "pathTemplate": "/api/field-service/configuration/v1/workSkills/{label}",
      "requiredBodyFields": [
        "name",
        "active",
        "sharing",
        "translations"
      ],
      "requiresCurrentState": false,
      "requiresExactPreview": true,
      "requiresExplicitApproval": true,
      "retryPolicy": "never",
      "verification": {
        "method": "GET",
        "pathTemplate": "/api/field-service/configuration/v1/workSkills/{label}"
      }
    },
    {
      "operationId": "put-work-skill-group",
      "method": "PUT",
      "pathTemplate": "/api/field-service/configuration/v1/workSkillGroups/{label}",
      "requiredBodyFields": [
        "active",
        "assignToResource",
        "addToCapacityCategory",
        "translations",
        "workSkills"
      ],
      "requiresCurrentState": false,
      "requiresExactPreview": true,
      "requiresExplicitApproval": true,
      "retryPolicy": "never",
      "verification": {
        "method": "GET",
        "pathTemplate": "/api/field-service/configuration/v1/workSkillGroups/{label}"
      }
    }
  ]
}
```

## Free-Format Workbook and Write Rules

1. Read any `.xlsx` worksheet containing the specified field/value pairs. Do not require the implementation template. Require Work Skill Label, English Name, Active, and Sharing of the skill in teamwork for Work Skills. For groups, require a Work Skill Group Label, English Name, Active, and at least one member row with Work Skill Label and Ratio. `Assign to Resource` and `Add to Capacity Category` default to false unless explicitly enabled.
2. Require Active to be unambiguous. Accept the documented sharing values `no sharing`, `maximal`, `minimal`, and `summary`; reject unknown modes. Group member ratios must be whole numbers from 1 through 100.
4. Authenticate through `core.auth.fusion-oauth-authentication`; use the shared Core REST client. Require an active English language label of `en` or `en-*` before mapping a request.
4. Build an immutable preview with environment identity, route, method, path, body, current-state baseline (or explicit absence), and SHA-256 checksum. Require explicit approval of that exact checksum before every PUT.
5. Issue Work Skill PUTs first and Work Skill Group PUTs second, each in displayed workbook order. The Configuration API declares both PUTs as upserts, so a missing GET baseline is a creation candidate; do not retry PUT, fall back to the other route, or delete. Every group member must be included in the workbook or already exist in the target environment. GET-verify each successful PUT.
7. Persist only redacted diagnostics and run evidence under `project/{project_id}`. Never persist credentials, tokens, private keys, or customer payloads there.

## OFSC Metadata Endpoints

| Action | Method | Relative path |
|---|---|---|
| List Work Skills | GET | `/api/field-service/configuration/v1/workSkills/` |
| Read Work Skill | GET | `/api/field-service/configuration/v1/workSkills/{label}` |
| Update Work Skill | PUT | `/api/field-service/configuration/v1/workSkills/{label}` |
| Delete Work Skill | DELETE | `/api/field-service/configuration/v1/workSkills/{label}` |
| List Work Skill Groups | GET | `/api/field-service/configuration/v1/workSkillGroups/` |
| Read Work Skill Group | GET | `/api/field-service/configuration/v1/workSkillGroups/{label}` |
| Update Work Skill Group | PUT | `/api/field-service/configuration/v1/workSkillGroups/{label}` |
| Delete Work Skill Group | DELETE | `/api/field-service/configuration/v1/workSkillGroups/{label}` |
| List instance languages | GET | `/api/field-service/configuration/v1/languages` |

## Conditions collection input and preservation

A `Work Skill Conditions` worksheet may contain these table columns:

| Column | Meaning |
|---|---|
| Internal ID | Positive request-local integer, unique in this input. It is not a persistent server identity. |
| Work Skill Label | Exact existing skill label or a skill defined in this workbook. |
| Required Level | Integer 0–100. |
| Preferred Level | Integer 1–100. |
| Conditions JSON | Array of predicates using exact activity-property `label`, documented `function`, and `value` or `valueList`. Use `[]` only for deliberate unconditional eligibility. |
| Dependencies JSON | Optional array of `selected`/`notSelected` dependencies referring to request-local internal IDs. Blank means `[]`. |

Example predicate: `[{"label":"WO_TYPE","function":"in","valueList":["repair"]}]`.
Example dependency: `[{"type":"selected","dependency":[{"internalId":1}]}]`.
All predicates in an item are evaluated together. Unknown functions, unresolved activity-property labels, invalid levels, duplicate IDs, missing references, cycles and excessive dependency depth block preview. The legacy design-only worksheet is not executable unchanged: display names are not API attribute labels. Populate the canonical columns above; do not reinterpret Condition Label as a persistent condition identity.

Conditions are currently a read-only comparison in this runner. Read the complete
bounded collection, resolve exact activity-property labels, and compare the
validated input with the current semantic graph. Matching input adds no write
request. If any addition or other difference would require full collection
replacement, stop with `WS.CONDITION_CONCURRENCY` before any Work Skill, Group or
Conditions write. Do not drop populated Conditions rows to continue the task.
A prior approval cannot enable the blocked operation.

The selected Configuration API has no verified server-enforced concurrency
contract in this package. Another GET, approval checksum, local process lock or
post-write verification cannot protect other writers during replacement. Do not
send speculative `If-Match` headers or BOSS `$context.etag` fields to this API.
Re-enable replacement only after the exact endpoint's atomic precondition
semantics are authoritative, carried through preview and execution, and tested
with a deterministic competing writer and stale-precondition rejection.

Local merge/graph helpers support validation and comparison only. Their preservation
of snapshotted records does not authorize a collection replacement. Skills and
Groups retain their declared PUT route and exact-preview approval requirements.

At the Conditions GET boundary only, project the documented response-only item
fields `status`, `created`, `createdBy`, `lastUpdated`, `lastUpdatedBy`,
`lastUpdatedByLogin`, and `links` out of the writable items. Keep the original
response baseline unchanged in memory, and validate all remaining mapped
fields, levels, predicates, numeric IDs and dependencies before comparison. Unknown
item fields still block comparison; do not discard them speculatively. Authored
requests reject response-only fields, including `links`.

Require a complete, bounded collection before projection: `hasMore` must be
false, an included `offset` must be zero, the total must match the item count,
and no collection link may indicate a next page. Malformed pagination metadata
blocks comparison. Apply the same response projection for semantic comparison. Strip no metadata from nested predicates or dependency
objects; their strict request schemas remain authoritative. Projection never
changes the source baseline or follows a response link.

Public Oracle cumulative Metadata API references were rechecked on 2026-11-15; the latest-update portal resolves to 26D. These sources document replacement semantics for the Metadata route; they do not establish the selected Configuration API's schema or concurrency support. Target deployment release remains independently subject to project readiness checks.

Sources: [Conditions PUT](https://docs.oracle.com/en/cloud/saas/field-service/cxfsc/op-rest-ofscmetadata-v1-workskillconditions-put.html), [Conditions GET](https://docs.oracle.com/en/cloud/saas/field-service/cxfsc/op-rest-ofscmetadata-v1-workskillconditions-get.html), [Property GET](https://docs.oracle.com/en/cloud/saas/field-service/cxfsc/op-rest-ofscmetadata-v1-properties-label-get.html).

## Configuration payload preservation and completeness

Accept all four documented teamwork sharing modes: `no sharing`, `maximal`, `minimal`, and `summary`. Group member ratios must be integer values from 1 through 100 inclusive. Do not force a business choice to Maximal merely to pass validation.

All executable metadata and reference lookups use `/api/field-service/configuration/v1`. Public Metadata API documentation supplies field semantics where applicable; it does not imply an executable alias or override the selected Configuration API contract. The target deployment still requires its normal routed preflight and approval checks.
