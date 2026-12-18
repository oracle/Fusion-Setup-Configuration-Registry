# Rate Change Reason Dependency Readiness

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RCR.DEPENDENCY | step | 40 | resolve_dependency | satisfied->RCR.DESIGN;issues->RCR.ERROR | RCR.NAMING | stop | All mandatory dependency outcomes must be established; missing, failed or incompatible current native/read evidence remains blocked |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Existing reason type and exact baseline | Use lookup-owned evidence; never create a missing type |
| 2 | Ownership and selected-operation qualification | Establish customer ownership and all affected preservation/date/naming rules |
| 3 | Owning execution workflow | Only after resource readiness may the owning Data Loader workflow evaluate its project, Run Book, artifact and approval requirements |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| RCR.TYPE | Existing fixed type and code-state evidence | Yes | CREATE and UPDATE | Verify | Authoritative Fusion configuration | find_rate_change_reason | Wrong type or incomplete lookup cannot establish identity | Implementation owner qualifies the exact reader; business owner supplies exact requested code | Exact code, displayed fields and coverage facts |
| RCR.BASELINE | Complete state and customer ownership | Yes | CREATE and UPDATE | Verify | Complete current parent/code/language readers; reconciled populated export only for changed non-validate preparation | read_rate_change_reason_baseline | Protect predefined/unknown provenance and all preserved fields | Agent acquires current baseline through selected owners; validate/all-no-op need no export. Do not ask customer to invent a technical contract | Parent/classification, customer status, exact child and preserved values |
| RCR.NATIVE_CONTRACT | Compatible task-native FSM sources and mapping | Conditional | Changed non-validate preparation | Verify | Genuine owner-acquired exact-task populated export, selected schema metadata and complete current programmatic reads | read_rate_change_reason_baseline | Native identity, schema, selected operation and preserved-state mapping must match the documented task contract before preview | Apply Native schema-source acquisition and native-fsm-contract.md; hold missing, failed, stale, incompatible or contradictory source evidence. No private service/model-source acquisition is a customer runtime input | Task/target/profile/release and source hashes; successful acquisition binding; exact parent, child headers/types/relationship and business-state reconciliation |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required evidence is current, complete and exact for the selected operation | Only the already selected owning read workflow; no prerequisite creation |
| Blocked | Missing technical reader, source or qualification contract | No dependent operation; preserve known facts and list unassessed dependent checks |
| Missing business input | The business identifier or requested change was not supplied | Request the missing input; do not classify a technical gap as customer error |
| No match or ambiguity | Complete authoritative read proves no exact identity, or returns conflicting identities | CREATE absence and UPDATE existence decisions require complete coverage; no arbitrary selection or automatic create |
