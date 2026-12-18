# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Environment and task access | Invoking workflow establishes target, available task, allowed FSM mode, and required read/export/import privileges. |
| 2 | Reference set and method identity | Resolve the selected Reference Data Set and the exact code/life/set definition before comparing configuration. |
| 3 | Applicable method details | Resolve rate/formula children and the named basis rule when applicable. Existing definitions are comparison-only. |
| 4 | Export and import contract | Parent obtains the same-task metadata through its declared export workflow before package preparation. |
| 5 | Downstream assignment boundary | Return annuity/book requirements to the owning book/category workflow. A standalone method definition does not create or require a new book. |

## Package Readiness

| Prerequisite | Required condition | Blocks Progress When |
|---|---|---|
| Package source | Current same-target task schema and complete absence evidence for a new definition | Required schema or qualified absence evidence is missing. |
| Package inventory | Per-file counts, exact method triples, subtypes, owned children, and approved delta | Missing/unexpected rows, duplicate identities, orphan children, or unapproved subtype rows. |
| CSV package shape | Exact header bytes/order/BOM; correct row widths and valid quoting | Any changed member violates the proven contract. |
| First-time definition | Complete absence evidence and approved inputs/defaults; header-only schema is valid | A donor is wrongly required or a template is wrongly treated as absence evidence. |
| Flat basis-rule serialization | Exact selected-label-to-import-value evidence from the current task contract when applicable | A fixed label is known but its import value or applicable blank encoding is unproven; UI option tokens are not import IDs |
| Import readiness | Sources, required fields/members, exact target/hash, and parent/Data Loader preview/approval state | Any applicable readiness item remains unresolved. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| method_reference_set | Reference Data Set | Yes | A method is selected or created | Lookup | Complete result from DEPM.LOOKUP_REFERENCE_SET | resolve_method_reference_set | Identity is set-aware | Use the supplied or defaulted name; report invalid names or code-mapping gaps | Validated set name/code and internal ID only when required |
| export_metadata | Same-task schema | Yes | Package design or immutable-artifact validation | Verify | Completed current template/spec ZIP and metadata through the shared exporter | resolve_method_export_metadata | The parent, rate, formula, keys, and batch mappings must match the actual task | Do not request current setup data merely to inspect the schema | Proven member/header/type/order and metadata receipt |
| existing_method | Existing definition | Yes | Create or exact-match verification | Verify | Target method view plus complete same-task export where required | resolve_existing_depreciation_method | Code alone is not identity | Preserve requested code, life, and set | Exact identity and comparison classification |
| method_children | Rate/formula detail | Conditional | Table, Flat-rate, or Formula configuration is involved | Verify | Proven current schema plus complete authorized populated export when comparing existing values | resolve_method_child_configuration | Header equality cannot prove complete method equivalence | Use the exact child keys and member mapping; current template has no existing values | Complete owned rate/formula values or an explicit value-level gap |
| basis_rule | Depreciation Basis Rule selection | Conditional | Flat-rate method with a supplied rule name | Lookup | Packaged fixed UI-choice list in ora_reference_lookups.md | resolve_depreciable_basis_rule | This dropdown applies only to Flat | Preserve the selected label; skip this dependency for other method types | Validated business label only; import mapping belongs to the export contract |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Exact applicable prerequisite is supported by current target evidence | Continue within the selected route; no new write authorization |
| Missing | Required input or complete successful lookup finds no exact prerequisite | Request the business value or route the missing setup through its owner |
| Ambiguous | Multiple distinct matching identities or conflicting supplied selectors | Stop selection; present business choices |
| Incomplete | Missing endpoint, metadata, permissions, child ownership, or complete response | Stop affected work; record the contract gap |
| Not Applicable | Dependency condition is false for this request | Skip the dependency without fabricating evidence |

## Ownership Boundary

This file owns dependency order, package readiness and package-source selection.
ora_reference_lookups.md owns read/export mechanics, target comparison, and
reference-parent evidence. ora_input_validation.md owns shape and supported FSM
choices. ora_defaulting_rules.md owns first-create defaults and blank handling.
ora_design_enforcement.md owns policy blockers. ora_error_handling.md owns
failure classification, disclosure, recovery and post-import handoff.

Use core.fusion-api.rest-api-client for declared reads,
shared.setup-export.task-level-export for schema/current-data exports, and
core.data-loader for approval-gated submission and process tracking. Do not
replace them with direct FSM import, BOSS write, SQL, or browser operations.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DEPM.RESOLVE_DEPENDENCIES | decision | 20 | resolve_dependency | ready->DEPM.LOOKUP_EXISTING;blocked->DEPM.HANDLE_DEPENDENCY | DEPM.CHECK_BASIS_RULE | stop | Reference-set and applicable local basis-rule selection checks passed; evaluate only dependencies applicable to the requested action. A new definition skips update-eligibility; non-Flat methods and omitted rule selections skip the Flat-only named-rule dependency. Resolve a supplied rule through the reference file's internal mapping. Route verification_required to blocked; do not perform an undeclared call. |
| DEPM.SELECT_PACKAGE_SOURCE | decision | 45 | resolve_dependency | export_contract->DEPM.ENFORCE_DESIGN;blocked->DEPM.HANDLE_DEPENDENCY | DEPM.RESOLVE_CREATE_EVIDENCE | stop | New-definition package only: use current schema, complete absence evidence (an empty full-scope data export is valid) and the compatible maintained creation profile; use verified subtype mappings without copying donor business values. Existing-definition amendments cannot enter this node. |
