# Resource Management Options Defaults and Preservation

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PRMIO.DEFAULTS | step | 40 | apply_default | resolved->PRMIO.DESIGN;conflict->PRMIO.ISSUES | PRMIO.DEPENDENCIES | stop | Retain supplied source values and explicit changes |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Unrequested options | Retain existing source values and supplied verified current values when available | Natural-language request omits an option | No | |
| EnterprisePercentage | Retain source enterprise target percentage | Requested change concerns other implementation options | No | |
| Explicit choice | Keep the resolved requested code/value | User supplies a valid unambiguous option change | No | |

No enterprise identifier, date, code or current option value is invented.
A separate optional reader is not required. Use the native carrier and supplied
verified state when available. Do not substitute a seed baseline for existing
configuration or turn an omitted choice into an explicit No. Preserve native
source blank values without asserting that every blank is a verified clear;
native import remains authoritative for its field-presence behavior.

## Seeded Baseline Context

The seeded baseline is descriptive, not an instruction to reset configuration:
target percentage100; proposal/request/assignment/cancellation notification Y;
pool security N; actual-hours source ORA_PJR_SPREADSHEET_IMPORT; approver NP;
overbooking Y; availability ALL_ASSIGN_AND_NPE; rejection reason
ORA_PJR_REJECT_MORE_SUITABLE; PTO subtraction N; staffing-owner restriction N.
