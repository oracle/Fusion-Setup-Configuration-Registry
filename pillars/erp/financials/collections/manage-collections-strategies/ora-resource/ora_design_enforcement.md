# Manage Collections Strategies design rules

Bind `resolvedScope.strategyReferenceVerification` and its source identities
into the normalized design before preview. Re-run the same guard at adapter
normalization/build and independent candidate validation. A supplied status or
override cannot substitute for bound native reference sources. Current-source
verification does not approve a prerequisite or the parent candidate. Never
rebind old evidence silently after a prerequisite changes the target state.
The selected Core still owns immutable preview, approval and one submission;
do not add a task-local transport or perform post-approval source refreshes
within that immutable submission. Material changes require a fresh candidate
and the prescribed approvals. Keep raw sources only where the selected workflow
permits them; this task uses no memory-session recovery mechanism.

Keep ordered strategy treatment distinct from dunning. Setup import and operational progression are separate acceptance outcomes.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Normalize design | Record explicit operation, exact natural keys, parent ownership and applicable scope. |
| 2 | Check ordering and references | Preserve selected tasks/timing references, scores, segment and transaction context. |
| 3 | Check preservation and lifecycle | Require full fresh-baseline preservation and source-supported field behavior. |
| 4 | Review then execute | Use separate business-design confirmation and the active core approval for one immutable artifact. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Group/template identities | Blocking |  | Duplicate create, missing update target, ambiguous key, or identity-changing rename/reparent request | Check exact group/template keys against fresh target state; explicit create/update intent must not silently become upsert | No silent intent change |
| Ordered task links | Blocking | resolve_strategy_task | Missing reference/order, ambiguous progression, or requested move that changes the matching key | WorkItemOrder is part of link AltKey. Treat a different task/order/segment as a different identity; omitted original links are not deleted. A confirmed missing reusable task returns the declared owner handoff; parent approval cannot authorize its creation | No automatic prerequisite create, reorder or delete |
| Known source domains | Blocking |  | Unknown requested code/meaning or an unqualified feature-dependent category | Source choices: N/No and Y/Yes; levels 10/Customer,20/Account,30/Site,40/Delinquency with UI excluding40. DELINQUENT is the base category; PREDELINQUENT requires ORA_STRATEGY_ASSIGNMENT_MATRIX; CURRENT requires IEX_EXTERNAL_STR_TASK_INT. Preserve source/UI/import authority distinctions and verify requested applicability | No invented default/code or silent label mapping |
| Dates, scores and timing | Blocking |  | Invalid/reversed dates, malformed values, omitted material threshold choice, or request to change reusable-task timing/conditions through this task | Validate strict types and explicit business relationships. UI date checks are design corroboration, not a claimed service validator. Do not invent a score range or timing operation | No silent date/threshold adjustment |
| Updates and bulk/mixed operations | Blocking |  | No-op, conflicting operations for one identity, stale baseline, invalid bulk row or preservation mismatch | Preflight the complete request before any submission; preserve every omitted writable value and unrelated row. Atomic preflight is not transactional rollback | No partial submission or automatic retry |
| Read-only and context fields | Blocking |  | Customer request to set audit/derived technical context or author object-filter SQL outside this task boundary | Preserve/recompute source-owned projections and context. Direct target-scoped scalar fields require explicit reviewed values; do not infer name-to-ID mappings or transfer foreign-pod IDs | No audit/identity/reference override |
| Lifecycle/cleanup | Blocking |  | Delete, implicit replacement, unsupported cleanup or assignment/instance operation | Group/template disable/end-date is a field update; physical removal, assignment restoration and generated-instance handling need their owning supported workflow and approval | No automatic destructive cleanup |

## Source and execution boundary

Source contracts: exact-task FSM metadata/template, task import AM/VO/EO, declared view links, migration helper and ADF XML/entity lifecycle. Source-level support is distinct from a successful live import. Run Book and the selected Data Loader own processing, approval and writes. These rules do not create a separate execution route.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| STRATEGY_CHECK_DESIGN | step | 50 | design_enforcement | pass->STRATEGY_EXECUTION_BOUNDARY;missing->STRATEGY_RETURN_ISSUES;failed->STRATEGY_RETURN_ISSUES | STRATEGY_APPLY_DEFAULTS | stop | When this task is selected |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_strategy_task | Work-item links selected | Existing reusable task identity | ora_reference_lookups.md |

## Aggregate transport and translation safeguards

Include explicitly reviewed parent rows for every selected child, using
fresh-baseline preservation updates for unchanged parents. Do not silently add
extra rows. Bind segment children to the complete group/template/segment tuple;
identical display text under different templates is not one parent identity.
Regular segment `StrategySegmentTypeValue` derives from resolved `TrxName`;
the other-segment value and its child context are SQL-NULL projections and
serialize blank. Reject a supplied nonblank other-segment context.

Translation primary identity is parent ID plus language, while the import
alternate key is globally language plus translated strategy name. Reject
cross-parent alternate-key collisions. Translated-name updates are outside
this implementation until their effective export-language/base-name effect is
qualified. This restriction does not claim that the product setter is read-only.

Require integral Long ordered positions of at most 18 digits. Positive
`WorkItemOrder` and one task per selected parent/order are explicit ordered
treatment design policies; no native minimum validator is inferred. Serialize
task links in numeric order within their complete parent context.
