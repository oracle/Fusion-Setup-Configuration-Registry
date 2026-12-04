# Project Unit Set Assignment Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target and operation | Target environment and Operation | Block | Select one exact environment and read, validate, update, export or import | Always |  |
| Project unit | Exact Project Unit Code or exact Project Unit Name; both may be supplied | Block when neither is supplied | Resolve exactly one active/effective unit and its stored code, name and native identity from authoritative joined evidence; supplied code/name must agree | Always | find_project_unit_identity |
| Assignment request | Project Definition Set Code and/or Project Transaction Types Set Code; omission is permitted | Preserve or default under the default rules | Reject explicit null, empty or whitespace; resolve each supplied code | Changing an assignment | resolve_project_unit_sets |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Target, operation and unit identity presence | Require target, operation and at least one exact unit code or name. Reject explicit null, blank or non-text supplied identity values; a name-only request omits the code | Always |  |
| Operation enumeration | Accept read, validate, update, export and import only; refuse delete, copy and replacement-by-absence | Always |  |
| Set-code shape | Nonblank string, maximum 30 characters; omission differs from explicit null/blank | A set code is supplied |  |
| Reference group | Accept PJF_DEFINITION and PJF_TRANSACTION_TYPES only; require their exact corresponding visible labels | A reference group or portable row is supplied |  |
| Dates and identifiers | No assignment date input or internal identifier column is accepted in the portable package | Import preparation |  |
| Expected current values | Optional object of expected codes for either/both reference groups; compare only supplied guards | Guard supplied | find_project_unit_assignments |
| Portable row shape | Require SetCode, Name, VisibleGroupName and ReferenceGroupName; reject unknown columns, null/blank required values and duplicate composite keys | Import preparation |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PUSA.INPUT | decision | 1 | validate_input | valid->PUSA.LOOKUPS;invalid->PUSA.ISSUES | none | stop | Validate required groups and field shape for the requested operation |
