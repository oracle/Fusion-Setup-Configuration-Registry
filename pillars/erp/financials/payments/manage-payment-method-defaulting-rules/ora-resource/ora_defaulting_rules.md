# Payment Rule Defaults

Task: Manage Payment Method Defaulting Rules (IBY_MANAGE_PAYMENT_METHOD_DEFAULTING_RULES). Run Book owns inputs and orchestration. Data Loader owns validation/preview, approval and writes. These resources return task-rule results; they do not submit imports.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver | Source IDs |
|---|---|---|---|---|---|
| IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE.OperatorCode | EQ | New condition create with qualified equality semantics; never update an existing operator | No |  | SRC-CODE-20261030-006, SRC-RESOLVER-20261102-002 |

## UI and Import Comparison

| Situation | What Happens | Source IDs |
|---|---|---|
| Usage selectors | The reviewed usage default is ALL, but these headers are transient. Do not synthesize child state from the header or infer ALL/SPECIFY are Boolean. Qualify exact requested child representation. | SRC-CODE-20261030-005, SRC-CODE-20261030-007, SRC-RESOLVER-20261102-001 |
| Currency and location | UI defaults FOREIGN_AND_DOMESTIC and its commit preparation writes child conditions. That UI preparation is not part of the qualified FSM import contract. Do not apply a UI-only create default to the import. | SRC-CODE-20261030-003, SRC-CODE-20261030-012, SRC-CODE-20261030-013, SRC-RESOLVER-20261102-001 |
| Priority | Require explicit PaymentRulePriority. UI max+1 is not an import default; PriorityDsp is nonpersistent and cannot replace the stored priority. | SRC-CODE-20261030-001, SRC-CODE-20261030-003, SRC-RESOLVER-20261102-001 |
| Audit fields | Framework owns audit population; do not synthesize user identities/timestamps. Clear only under the task adapter audit policy and reconcile audit separately. | SRC-CODE-20261030-003, SRC-CODE-20261030-004, SRC-CODE-20261030-005, SRC-CODE-20261030-006 |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PMDR.DEFAULTS | step | 40 | apply_default | passed->PMDR.DESIGN;failed->PMDR.HANDLE_FAILURE | PMDR.REFERENCES | stop | Only the selected task and requested fields; return missing evidence for affected unresolved behavior |

<!-- E2E-DISCOVERY:PMDR-SDD-20261102-05 -->
## Deletion and end-date source boundary

The product has separately available deletion surfaces, including priority-renumbering and child-ownership effects. Their existence does not establish deletion through this task's FSM CSV/XML import or deletion by omission. A supported task-import deletion representation and its complete recovery behavior remain unqualified. No qualified end-date contract is established. Keep delete/end-date requests separate from create/update, report the exact missing contract, and do not invent an endpoint or claim the product is globally non-removable. Source IDs: SDD-14, SDD-15, SDD-02, SDD-09.

<!-- E2E-DISCOVERY:PMDR-AMOUNT-OWNER-20261104 -->
## Product clarification: amount-based authoring

Amount-based rule creation is unavailable through this task by UI, FSM import, service or REST. Do not author such rules or translate AMOUNT to PAYMENT_AMOUNT. Explain this limitation and stop before preparing an amount-based rule. Preserve all existing exported rows and ordinary field, reference, operator, ownership and lifecycle controls. Earlier source-only amount-authoring gaps are superseded by this product clarification for task scope; alias equivalence and global evaluator non-use are not asserted. Source: SRC-PRODUCT-LEAD-AMOUNT-20261104 (product clarification relayed by the developer, 4 November 2026).
