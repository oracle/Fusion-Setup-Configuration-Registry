# Standard Cost Collection Flexfield Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Manage Project Costing Value Sets | Complete and verify the value set before segment use. Refer the exact missing or incompatible value set to its setup owner. |
| 2 | Available user-defined storage | Choose an eligible unused attribute in the intended context. Hold if none exists; do not reuse a seeded project attribute. |
| 3 | Corresponding PJC_All segment | If creating in another source context and Project Costing visibility is requested, include its PJC_All counterpart in the same approved plan. A PJC_All-only create does not require a second or pre-existing copy. |
| 4 | Earlier controlling segment | Verify enabled state and earlier sequence before changing the dependent value set. |
| 5 | Deployment and session refresh | Use the confirmed targeted DFF API, verify DEPLOYED and diagnostics; runtime transaction entry needs a separately declared adapter and session refresh when applicable. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| SCCF.CURRENT | Exact current costing parent | Yes | Every current-state request | Lookup | Declared current native task export | find_standard_cost_collection_baseline | Resolve the parent and preserve baseline | Exact identity required; export absence is not full registration absence | Current parent and exported child baseline |
| SCCF.EXISTING | Existing user-defined row eligibility | Yes for existing-row change | Configure an unused existing placeholder or update a named existing customer field without changing keys, allocation, identifier or sequence | Lookup | Current exact-task export and Existing Slot Eligibility procedure | resolve_standard_cost_collection_existing_slot | Verify the supported operation against positive current rows rather than requiring an unrelated hidden inventory | Preserve the allocated row; missing/seeded/customized-unused/ambiguous candidates block. Do not claim full registration/protection coverage or ProtectedFlag N | Exact current selected identity, retained allocation, operation_scope and evidence limits |
| SCCF.DEP1 | Manage Project Costing Value Sets | Yes when applicable | A selected segment references a value set whose complete current compatibility evidence is not yet retained for this run | Lookup | Owning value-set exact-code live definition read | find_standard_cost_collection_value_set | A stored assignment alone does not verify current compatibility | Verify the existing set; refer missing or incompatible setup to its owner. Do not create or substitute it automatically | Current matching value-set definition and compatibility provenance |
| SCCF.DEP2 | New user-defined storage allocation | Yes when applicable | A genuinely absent row, new ColumnName allocation or registration/storage reassignment is requested | Blocked | Separately documented target-verifiable registration and availability source, plus current assignments |  | An existing allocated-row update does not perform this operation; absent rows do not prove free storage | Require verified available registered storage before this branch. Do not hold a resolved existing-row update for a new-allocation inventory or reuse seeded attributes | Verified new-allocation evidence, or precise missing source/branch blocker |
| SCCF.DEP3 | Corresponding PJC_All segment | Conditional | A source-context field needs Project Costing visibility and neither existing matching PJC_All state nor its creation is included in the plan. | Blocked | Exact-context native inspection and requested plan |  | A required counterpart must be preserved or planned, not necessarily pre-existing | Include the counterpart in the same approved plan. A PJC_All-only create is not missing a second copy and does not trigger this blocker. | Exact selected contexts and counterpart plan |
| SCCF.DEP4 | Earlier controlling segment | Conditional | A value set binds to a segment whose enabled state or earlier sequence has not been verified. | Blocked | Exact-context current assignments and verified value-set references |  | Missing or incompatible reference/order evidence blocks only the dependent branch | Already verified enabled controlling segments in valid order satisfy the prerequisite. Do not stop a format-only text slot merely because other value sets support bindings. | Controlling identity, enabled state and order evidence |
| SCCF.DEP5 | Targeted deployment route | Yes | Configuration or API deployment is requested | Satisfied | core.fusion-api.apps-common.descriptive-flexfields confirmed exact-target contract |  | The supported API is available as a route; actual authorization and success are later execution gates | Preview and approve exact target/payload, then verify DEPLOYED. Pending deployment is not a missing prerequisite that prevents creating its configuration. Additional transaction testing uses a declared adapter. | Selected API route; actual deployment receipt supplied after execution |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable prerequisite already has fresh declared evidence | Read-only lookup may proceed; no creation |
| Lookup | Exact eligible baseline is required | Yes through find_standard_cost_collection_baseline; no creation |
| Blocked | Applicable current reference/registration state or execution route is unavailable | No dependent execution; separate owning task may resolve within its own approval flow |
| Not Applicable | Conditional feature/child setup is not requested | No additional work |

## Reference Verification Requirements

| Information to Verify | Required Evidence | Result |
|---|---|---|
| Project Costing Details | Exact-task completed export for PROJECTS_STD_COST_COLLECTION / 10036; Native ZIP Inspection and the named operation-scoped existing-row resolver. | Require one positive exact parent. No result is unresolved scope/export eligibility, not proven missing registration; conflicting results block. New registration remains a separate unsupported-evidence branch. |
| Existing context and segment | Current exact-task export and branch-specific joins for ContextCode and SegmentCode under the fixed parent. | Read current ColumnName, labels, flags, default and value set. One match permits comparison; missing record selects only the explicitly requested create branch; ambiguity blocks. |
| ValueSetCode | Manage Project Costing Value Sets: exact code and complete matching results. | Confirm validation type, storage compatibility and enabled applicable values. Missing, incompatible or unavailable evidence blocks dependent segment changes. |
| ColumnName | For an existing-row update, the resolver's exact current positive allocation, unchanged keys and documented user-defined character family. New allocation requires separate registered availability evidence. | Preserve an existing assignment in place. Do not treat it as unallocated or infer a new column from a sample header. |
| Protected/excluded rows | Existing Slot Eligibility for a constrained existing user-defined update; no hidden inventory claim. Any branch relying on absent or newly allocated rows needs separate verifiable evidence. | Keep effective Fusion protection/authorization validation at execution. Do not fabricate flags, modify hidden rows or make their full inventory a prerequisite for a positive supported-row update. |
| Dependent segment or parameter | Segment order and enabled parameters for the exact flexfield/context. | Confirm referenced segment exists, is enabled and precedes the dependent field; confirm parameter storage compatibility. Failed lookup and an actual missing reference are different outcomes. |
| Deployment | Confirmed exact-target common DFF deployment/status API; a separately requested transaction test uses its declared API adapter. | Import alone is insufficient. Verify API DEPLOYED and exact configuration. Transaction behavior is an additional stage, not a precondition of setup/deployment completion. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SCCF.DEPENDENCIES | decision | 4 | resolve_dependency | ready->SCCF.DESIGN;blocked->SCCF.ISSUES | SCCF.DEFAULTS | stop | Evaluate conditional registration, value-set, parameter, reporting and execution dependencies; no speculative creation |
