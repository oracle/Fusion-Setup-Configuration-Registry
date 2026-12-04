# Design Enforcement

Source: design sections 6–11. This is an SME-review contract, not evidence that all listed importer behaviors have been tested.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Resolve state | Use required identity evidence; when DFF values are requested, resolve existing fields and constraints through the declared Foundation export/service handoff |
| 2 | Validate intervals | Compare effective start/end dates |
| 3 | Apply operation policy | Allow ordinary To Date changes subject to Fusion business validation; do not claim complete usage checks |
| 4 | Select outcome | Distinguish create, fixed-name update, verified no-op and conflict |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Effective end supplied | Error | | End is earlier than the effective From Date after supplied, defaulted or preserved start-date resolution | Correct dates; equality is allowed; use scripts/resolve_from_date.py validate_interval before packaging | Yes |
| Existing name found | Error | find_expenditure_category | Attempt to create a duplicate instead of reconciliation | Choose explicit update or verified no-op | Yes |
| Exact supported state requested again | Information | find_expenditure_category | Complete state evidence absent | Report verified no-op only with exact evidence and without submission | No |
| Physical deletion | Error | | Any physical-delete request | Physical delete and cascading dependency changes are outside scope | No |
| Translation maintenance | Error | | Request or preparation would add, modify or submit translation data rows | Keep the native template translation member unchanged and header-only; ask before expanding scope if required by Fusion | No |
| Existing category identity | Error | find_expenditure_category | An update requests a changed name | Keep the existing name unchanged; UI rename does not establish FSM rename | No |
| Requested extension values or explicit DFF changes | Error | resolve_expenditure_category_dff | Exact current metadata, enabled writable mapping or applicable value-set validation is missing, ambiguous, conflicting or stale | Acquire/reuse evidence through the declared owners and run the offline reader; block the entire affected request, never guess or omit a requested field. Mapping preparation is not deployment or UI acceptance | No |
| Customer DFF configuration ownership | Error | | Customer-specific segment names, mappings, contexts, lengths, value sets or allowed values are embedded as reusable skill defaults, or reused after target/configuration changes without confirmation | Keep customer configuration in runtime inputs; refresh applicable mapping evidence when configuration or target changes. The seeded flexfield identity and native template columns are technical contracts, not customer defaults | Yes |
| Description preservation on update | Error | find_expenditure_category | Description was omitted by the user but the prepared value differs from the resolved baseline, or the baseline value is missing or unknown | Apply the preservation rule in ora_defaulting_rules.md; do not silently clear an unspecified field | Yes |
| Explicit Description clearing | Error | find_expenditure_category | Clear intent is absent or ambiguous, or the preview does not disclose the old value and intended clearing | Use the Description serialization contract only for an explicit clear request on the resolved category; require normal immutable-package approval | No |
| Explicit To Date or optional DFF clearing | Error | | Native execution representation is not established for the requested clear | Resolve intent and hold only the affected execution until its native encoding is proven; do not generalize the Description result | No |
| Keyed merge and atomicity | Error | | Request requires guaranteed all-or-nothing bulk processing or assumes an uncertain submission made no changes | Do not promise atomicity or retry; preserve original submission identity and partial outcomes, and reconcile through the declared read-back route | No |

The design defines keyed create/update and category-plus-language translation merge, not replacement. Its atomic-request statement is not proof that a multi-row FSM package cannot partially succeed. Do not discard partial-success diagnostics.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_expenditure_category | Create/update/no-op reconciliation | Exact match count and complete supported state | ora_reference_lookups.md |
| resolve_expenditure_category_dff | Requested extension values or explicit DFF changes only | Bound Foundation metadata, exact field/name/prompt/context/column mapping, verified applicable constraints and preservation/disposition results; no new acquisition for a basic no-DFF request | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EXPCAT.ENFORCE_DESIGN | decision | 5 | design_enforcement | pass->EXPCAT.EXECUTION_GATE;blocked->EXPCAT.RETURN_ISSUES | EXPCAT.CHECK_READINESS | stop | Apply bounded operation and dependency policies |
