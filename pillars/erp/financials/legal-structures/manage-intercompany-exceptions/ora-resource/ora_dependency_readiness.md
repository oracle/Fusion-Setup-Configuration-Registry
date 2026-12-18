# Manage Intercompany Exceptions Dependency Readiness

This task requires existing legal entities and a verified native association export. It does not create prerequisite setup objects or orchestrate other tasks.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| ICEX.LEGAL_ENTITIES | Both ends of each ordered pair exist uniquely in the target | Yes | Every row | Resolve before preview | Live legalEntitiesLOV response | resolve_legal_entity | Import resolves natural identifiers to target-local legal entity IDs | Correct unresolved inputs or finish the owning legal-entity setup task | Canonical subject and object identifiers; names; ID evidence |
| ICEX.BASELINE | Populated XLE_MANAGE_ASSOCIATED_BUSINESS_ENTITIES export | Yes | Every create or update | Validate before preview | Completed target export receipt, XML metadata and XLE_ASSOCIATION.csv | select_association_baseline | The original business task export does not contain exception associations in the verified mapping | Obtain the declared association export; do not relabel an original-task package | Header, metadata, seed/type evidence and existing rows |
| ICEX.TASK_BINDING | Selected Intercompany Exceptions task with FSM Data Loader route | Yes | Every import | Confirm in active Run Book | Persisted task context resolved by core.runbook | | Business task attribution and native transport task have distinct roles | Refresh stale task context through core.runbook; do not fabricate it | Business task code, skill path, FSM route |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Input and target | Confirm the requested pairs, active environment and supported operation |
| 2 | Existing legal entities | Resolve both identities using the declared live lookup |
| 3 | Association baseline | Confirm native export provenance, type/context mapping and existing pair state |
| 4 | Local task validation | Apply defaults and design rules, then return the result to the caller's preview |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| ready | Prerequisite is supported by current target evidence | Declared read-only lookup allowed; no prerequisite creation here |
| unresolved | Identity is missing, ambiguous or not found | Read-only lookup or clarification only |
| unsupported | Package mapping, task route or historical scope is incompatible | No import; report the exact unsupported condition |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICEX.DEPENDENCIES | decision | 20 | resolve_dependency | ready->ICEX.LOOKUPS;blocked->ICEX.ISSUES | ICEX.INPUT | stop | Prerequisite evidence must be available to the selected workflow |
