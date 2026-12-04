# Shifts and Schedules REST Execution

## Route Selection

`ora_rest_execution` is the default and only execution direction. Use the task-owned adapter and shared REST client. Work Schedules and Shifts metadata are independently selectable by populated workbook sheets. Resolve assignment parents before item operations. Reject other execution directions before transport.

## Machine-Readable Execution Contract

```json
{
  "schemaVersion": "1.1",
  "taskCode": "ORA_FFS_TS_SHIFTS_AND_SCHEDULES",
  "defaultDirection": "ora_rest_execution",
  "executionDirections": {
    "ora_rest_execution": {
      "orchestration": "pillar-direct-rest",
      "executorSkill": "core.fusion-api.rest-api-client"
    }
  },
  "operations": [
    {
      "operationId": "work-schedule",
      "methods": [
        "GET",
        "PUT"
      ],
      "pathTemplate": "/api/field-service/configuration/v1/workSchedules/{label}",
      "semantics": "upsert",
      "requiresExactPreview": true
    },
    {
      "operationId": "shift",
      "methods": [
        "GET",
        "PUT"
      ],
      "pathTemplate": "/api/field-service/configuration/v1/shifts/{label}",
      "semantics": "upsert",
      "requiresExactPreview": true
    },
    {
      "operationId": "work-schedule-item",
      "methods": [
        "GET",
        "POST",
        "PUT",
        "DELETE"
      ],
      "readPathTemplate": "/api/field-service/configuration/v1/workSchedules/{label}/items",
      "writePathTemplate": "/api/field-service/configuration/v1/workSchedules/{label}/items/{itemId}",
      "requiresCurrentState": true,
      "requiresExactPreview": true,
      "requiresExplicitApproval": true,
      "retryPolicy": "never",
      "verification": {
        "method": "GET",
        "pathTemplate": "/api/field-service/configuration/v1/workSchedules/{label}/items"
      }
    }
  ]
}
```

## Required REST Sequence

1. GET each work schedule by label. A 404 is a creation baseline; PUT the workbook parent with `If-None-Match: {label}`.
2. GET each shift by label. A 404 is a creation baseline; PUT the workbook parent with `If-None-Match: {label}`.
3. After the ordered parent requests are planned, GET `/api/field-service/configuration/v1/workSchedules/{label}/items` and reconcile proposed item POSTs before preview. The creation key is the schedule plus item type, shift/non-working label, shift type, start date and recurrence type/every/weekdays (weekday order is immaterial). Omit an exact existing match. Block duplicate workbook keys, multiple existing matches, changed content for an existing key, or an incomplete/paginated baseline; use an explicit itemId update for changed content. Do not infer absence from a missing collection for an existing parent.
4. After a POST, require a positive itemId in the write response that was absent from the approved collection baseline. Bind GET verification to that returned ID, rather than any item with matching content. Missing or reused IDs stop execution for reconciliation without retry. After every write, GET the resource or item collection and verify the exact changed values. Stop on the first failure.

## API Mapping

| Resource | Method | Relative path | Documented request fields |
|---|---|---|---|
| Work schedule | GET / PUT | `/api/field-service/configuration/v1/workSchedules/{label}` | `name`, `active` |
| Shift | GET / PUT | `/api/field-service/configuration/v1/shifts/{label}` | `name`, `active`, `type`, `points`, `workTimeStart`, `workTimeEnd` |
| Work-schedule item | GET / POST | `/api/field-service/configuration/v1/workSchedules/{label}/items` | `type`, `label`, `shiftType` for shift items, `startDate`, `endDate`, `recurrence`, `comments` |
| Work-schedule item | PUT / DELETE | `/api/field-service/configuration/v1/workSchedules/{label}/items/{itemId}` | Workbook `itemId` supplies the documented item identity plus the same item body fields |

The filled workbook retains implementor-friendly columns: `shiftLabel` maps to item `label`; `nonWorkingReasonLabel` maps to item `label`; `repeatType` and `repeatDays` map to `recurrence.type` and full weekday values in `recurrence.weekdays`. `itemId` is OFSC-generated for POST and is used only in PUT and DELETE paths.

Source: Configuration API contract (public source verification pending), Work Schedules and Shifts v1 sections.

Assignment-only input may reference existing schedules and shifts without repeating metadata rows. Resolve each omitted parent through its declared singular GET; a missing parent blocks and requires a metadata row. Copy the verified existing shift type (and on-call decoration) into the item body, include reference baselines in approval, and emit no parent PUT for these references.

## Configuration payload preservation and completeness

For Work Schedule updates, preserve the baseline organization and translations when the source does not author them. Strip response-only translation metadata, update the English name to the requested Name, and verify all preserved fields. Missing baseline translations block replacement. On-call shifts cannot carry Points Limit. Yearly recurrence requires both startDate and endDate before reference reads.

All executable metadata and reference lookups use `/api/field-service/configuration/v1`. Public Metadata API documentation supplies field semantics where applicable; it does not imply an executable alias or override the selected Configuration API contract. The target deployment still requires its normal routed preflight and approval checks.
