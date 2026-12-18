# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Task and target identity | Confirm exact context before the standard REST reader |
| 2 | Existing type; conditional native schema and enterprise | Resolve LOV identity first; only absent create preparation needs native package schema and enterprise |
| 3 | Validation result | Release only fully resolved task facts to defaulting and design checks |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJE_DT_TASK_SCHEMA | Matching native task schema | Conditional | New absent create package preparation | Verify | Configured target task metadata and native template | verify_deliverable_type_task_schema | Another release's package is not compatibility proof | Resolve schema differences before preparing a change | task_identity, schema_release, member_inventory |
| PJE_DT_EXISTING_TYPE | Existing type and conflict state | Yes | Create, existing comparison or independent verification | Lookup | Complete same-target deliverableTypesLOV response through standard REST workflow | find_deliverable_type_by_identity | Reliable absence, stable identity and current values are required | Resolve all pages and visibility; failed or active-only reads never prove absence | existing_type, existing_values, original_identity, deliverable_type_id |
| PJE_DT_ENTERPRISE | Target enterprise context | Conditional | New absent create package preparation only | Lookup | Unique enterprise across the complete native snapshot | resolve_deliverable_type_enterprise | EnterpriseId is required for native writes and absent from LOV | Resolve ambiguity rather than using a seed value | target_enterprise_id |
| PJE_DT_CREATION_DATE | Confirmed creation-date context | Conditional | Only absent new creates with From Date omitted | Lookup | Explicitly supplied local execution_date_context | resolve_deliverable_type_creation_date | An omitted date needs one confirmed request-level default | Supply confirmed context or an explicit From Date; existing comparisons and supplied dates do not require this dependency | resolved_creation_date, creation_date_provenance |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Reliable applicable evidence is available | Read only the declared lookup when needed; no dependent setup creation |
| Lookup | Applicable evidence must be obtained | Declared read only after its contract is complete |
| Blocked | Missing contract, ambiguity, read failure or incompatible context | No configuration action |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJE.DT.DEPENDENCIES | decision | 30 | resolve_dependency | satisfied->PJE.DT.DEFAULTS;blocked->PJE.DT.RETURN_ISSUES | PJE.DT.REFERENCES | stop | Require complete current LOV identity evidence; require native schema and target enterprise only for absent create preparation; require resolved creation-date context only for absent new creates with From Date omitted |
