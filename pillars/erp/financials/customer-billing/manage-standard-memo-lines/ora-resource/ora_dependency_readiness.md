# Memo line dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Project and catalog | Resolve the active target, setup language, task scope, principal, catalog CSV flags and task/data privileges |
| 2 | Identity and references | Verify an absence decision for every key and resolve selected business references |
| 3 | Current template | Obtain a fresh target task template, build the candidate and reconcile all rows with the business request |
| 4 | Data Loader | Return validated task evidence for preview and approval of the same artifact |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| sml_set | Memo Line Set | Yes | Every line | Lookup | Current target set evidence | resolve_memo_line_set | The set identifies the record with its name | Choose one exact set | SetCode and display name |
| sml_refs | Business references | Conditional | Optional choices supplied | Verify | Project reference evidence from the selected target | resolve_memo_line_references | Valid accounts, units, language, rules, tax and flexfields depend on target configuration | Correct or disambiguate only the unresolved value | Confirmed mappings for preview |
| sml_source | Duplicate evidence | Yes | Every create | Verify | Selected REST, extract or fallback receipt | | An import can update a match | Existing or unknown blocks the requested create | Per-key decision and scope |
| sml_template | Compatible FSM template | Yes | Package construction | Verify | Shared task template export | | Preserve target business object and child shapes | Refresh template after drift | Metadata, headers and candidate fingerprint |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Evidence covers this target, request and effective period | Continue to design |
| Lookup | Selected option needs a current target reference | Authorized reads only |
| Blocked | Missing, stale, contradictory or ambiguous evidence | Stop before approval |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SML.READINESS | decision | 70 | resolve_dependency | ready->SML.DESIGN;blocked->SML.ERROR | SML.REFERENCES | stop | Require current template and project, source and business reference receipts |
