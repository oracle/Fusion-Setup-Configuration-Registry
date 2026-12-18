# Manage Tax Regions — Dependency Readiness

Dependencies are limited to maintaining the requested region records.
Reporting calculations, tax-year rules, filing participation, related BU options
and invoice distributions are not prerequisites for this task.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Task and package identity | Validate AP_MANAGE_TAX_REGIONS and the complete exported FSM schema through the selected Data Loader route |
| 2 | Region baseline | Read complete current rows for exact-State matching and supplied Code uniqueness |
| 3 | Execution prerequisites | Use the selected environment's authentication, preflight, Task Hook preview and exact-package approval |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| TR_BASELINE | Complete persisted region baseline | Yes | Creating, comparing or verifying rows | Lookup | Fresh complete populated FSM task data export obtained through shared.setup-export.task-level-export with --data and evaluated locally | find_income_tax_regions | Prevent duplicate State/Code, false missing-row and stale-value decisions | Validate environment, task/object, capture time, archive digest, all 27 headers, every row and unfiltered scope. A template-only or failed export is not a baseline; optional REST is not required | Exact-State baseline and completeness |

Task identity, Method serialization and package structure are literal checks
owned by ora_input_validation.md and ora_design_enforcement.md. Authentication,
metadata availability, upload/initiation access and approval are enforced by
the selected core.data-loader workflow. This skill does not infer access from
a role label or require a separate privilege-inheritance/audit-policy discovery
operation. An access failure on the required export or Data Loader step blocks that step.
An optional REST access failure alone does not block a complete export baseline.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Complete current baseline and required input checks pass | Only the next declared workflow step; import still requires route approval |
| Lookup | The declared read contract is selected by the workflow | Read only through that route |
| Blocked | Missing, conflicting, incomplete or stale baseline, failed access, or unsupported requested operation | No mutation; report the specific prerequisite |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TR.DEPENDENCIES | step | 30 | resolve_dependency | satisfied->TR.DEFAULTS;blocked->TR.ERROR | TR.LOOKUPS | stop | Evaluate applicable dependencies using the named lookup results |
