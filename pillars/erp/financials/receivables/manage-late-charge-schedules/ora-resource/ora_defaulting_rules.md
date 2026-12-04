# Manage Late Charge Schedules: explicit values and default boundaries

No automatic business default is configured. Missing business input produces a bounded missing-input result; absence of a proven default is not an incomplete defaulting algorithm. Existing values copied for preservation are not defaults.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| StartDate | No automatic default; require explicit business date | Header create | No |  |
| EndDate | No inferred default; require explicit blank or finite date in target identity | Header/line identity | No |  |
| ScheduleHeaderType and Status | No automatic default or guessed label mapping; require explicit qualified selected values | Header create or requested change | No |  |
| Amount and Rate | No zero or scale default; require intended supplied value and applicable method evidence | Line design | No |  |
| DFF fields | No generated configured value; preserve existing unless requested and deployment-qualified | Configured field changes | No | resolve_dff_context |
| Audit fields | Service-owned; clear candidate audit cells | Every included candidate row | No |  |

The EO current-date expression does not qualify an import omission default. Source IDs: SRC-CS-HDR-EO, SRC-CS-HDR-VO and task VO audit metadata.

The separate UI VO defaults Status to I. Its row implementation maps the StatusDisp checkbox true to A and false/null to I. These UI facts do not establish an FSM import default, permission to serialize a Boolean as Status, or the full accepted code domain. Import candidates retain explicit qualified Status input. The UI requires Rate when the method is RATE and Amount when it is AMOUNT; no import-side omission default or mutual-exclusion validator is inferred. Source IDs: SRC-UI-CHARGE-SCHEDULE-HEADER-VO, SRC-UI-CHARGE-SCHEDULE-HEADER-ROW, SRC-UI-INTEREST-TIER-MANAGE.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCS-CHECK-DEFAULTS | decision | 40 | apply_default | explicit->LCS-ENFORCE-DESIGN;missing->LCS-RETURN-MISSING;failed->LCS-HANDLE-ERROR | LCS-VERIFY-REFERENCES | stop | No automatic business defaults; require explicit source-required input and preserve baseline values |
