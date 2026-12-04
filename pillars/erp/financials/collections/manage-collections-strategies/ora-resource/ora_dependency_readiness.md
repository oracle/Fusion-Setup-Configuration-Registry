# Manage Collections Strategies prerequisites

## Binding and freshness gate

Use the exact current-source binding in ora_reference_lookups.md for every
selected link/ordinary segment before candidate preparation. The adapter checks
the selected names/composite set identity against actual source CSV rows. An
old source receipt, generic prerequisite status or parent approval cannot clear
this gate. Distinguish current evidence within the declared authorized scope
from tenant-wide visibility, which is not inferred. No import is attempted to
discover an already-known missing or invalid reference.

When any selected reference is missing/ambiguous/ineligible or its evidence is
wrong-set, stale, denied or unavailable, stop the complete affected batch before
generation. A separate user-approved split requires a new normalized scope and
normal candidate gates. Source-based absence only proposes prerequisite work;
the exact owning skill still controls its inputs, approval, creation and read-back.
After owner completion refresh the original parent baseline and affected source
exports, rebind the retained original request, and rerun validation. Neither
initiation nor an old success label is completion. No receipt is permission to
create a missing set, transaction type or reusable task.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Reusable strategy tasks | Resolve exact valid existing definitions before links. A confirmed missing task blocks the affected strategy candidate and returns the conditional owner handoff declared in SKILL.md; never create it implicitly. |
| 2 | Selected scores/segments/transaction context | Retain explicit values and selected branch prerequisites. A source field is not proof of a configured target value. |
| 3 | Group, templates and child links | Bind every child to the selected parent and requested order; preserve omitted rows. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| STRATEGY-TASK | Reusable task | Conditional | Work-item link selected | Verify | Current target evidence under the selected workflow; source-proven native name resolution is not absence proof | resolve_strategy_task | Task definitions belong to Manage Collections Strategy Tasks, ORA_IEX_MANAGE_COLLECTIONS_STRATEGY_TASKS, skill erp.financials.collections.manage-collections-strategy-tasks | Reuse exact valid existing tasks. For confirmed absence, return the owner handoff and missing business choices; creation requires its own authority, design and execution gates. Unavailable owner/evidence blocks only the affected request | Resolved task Name and internal reference; or exact unresolved prerequisite and owner |
| STRATEGY-SET | Reference-data set | Conditional | Transaction-type segment selected | Verify | Selected target set identity | resolve_reference_data_set | Transaction lookup includes set context | Use exact SetCode for the requested transaction type | SetId for transaction resolution |
| STRATEGY-TRX | Transaction type | Conditional | Transaction-type segment selected | Verify | Selected target transaction identity | resolve_transaction_type | Names alone are not cross-set identities | Resolve transaction name with its exact set | Internal segment value |

## Source and execution boundary

Source contracts: exact-task FSM metadata/template, task import AM/VO/EO, declared view links, migration helper and ADF XML/entity lifecycle. Source-level support is distinct from a successful live import. Run Book and the selected Data Loader own processing, approval and writes. These rules do not create a separate execution route.

## Dependency outcomes

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Every selected reusable task resolves exactly once with current same-target evidence and applicable validity | Continue only this task's validation; no prerequisite write |
| Confirmed missing | Complete authoritative evidence establishes an exact task is absent | Block affected candidate; return the SKILL.md owner handoff to project orchestration, not a create action |
| Ambiguous or unverified | Multiple matches, incomplete visibility, stale source, unavailable or unauthorized read | Stop for exact evidence/identity resolution; do not infer absence or propose speculative creation |
| Handoff unavailable | Exact owning skill is absent, disabled, ambiguous or incompatible with the selected release | Keep the missing-task request blocked; identify owner and availability requirement, with no alternate write route |
| Prerequisite outcome incomplete | Creation was declined, failed, partially persisted or has unknown outcome | Keep the parent blocked; retain actual recovery identity under the selected core policy |

This node evaluates only Strategies dependency readiness. It does not submit
the prerequisite or encode cross-task sequencing. The owning project workflow
uses the handoff contract in SKILL.md. Existing valid tasks and requests with
no selected work-item links do not require prerequisite creation. Resume
readiness requires fresh same-target proof of exact task identity and
applicable validity; initiation or an old success label is insufficient.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| STRATEGY_CHECK_DEPENDENCIES | step | 30 | resolve_dependency | pass->STRATEGY_APPLY_DEFAULTS;missing->STRATEGY_RETURN_ISSUES;failed->STRATEGY_RETURN_ISSUES | STRATEGY_RESOLVE_REFERENCES | stop | When this task is selected |
