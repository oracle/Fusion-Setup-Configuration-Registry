# Payment Rule Design Enforcement

Task: Manage Payment Method Defaulting Rules (IBY_MANAGE_PAYMENT_METHOD_DEFAULTING_RULES). Run Book owns inputs and orchestration. Data Loader owns validation/preview, approval and writes. These resources return task-rule results; they do not submit imports.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::BuName, IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::LegalEntity, IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE.PaymentMethodCode, IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE.PaymentRuleName, IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE.PaymentRulePriority, IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::OperatorCode, IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::RuleConditionEntrySequence, IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::RuleConditionTypeCode, ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE::ApplicationShortName, ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE::PaymentMethodCode, ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE::PaymentRuleName, ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE::PaymentRulePriority -->
<!-- fscr-update-fields: IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::RuleConditionEntrySequence, ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE::PaymentRulePriority -->

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? | Source IDs |
|---|---|---|---|---|---|---|
| Existing rule condition scope change | Error |  | Request changes PAYER_ORG, PAYER_LE or PAY_PROC_TRXN_TYPE on existing rule | Explain that task import removes these elements. Preserve existing conditions; obtain another supported product workflow rather than report an ineffective change. | No automatic correction | SRC-CODE-20261030-001 |
| Existing operator change | Error |  | OperatorCode differs on an existing condition | Preserve existing operator. A metadata update flag does not override the qualified insert-only operator contract. | No | SRC-CODE-20261030-004, SRC-CODE-20261030-006, SRC-LOCAL-SEED-20261102-002 |
| Natural-key change | Error |  | Changed PaymentRuleName is presented as rename | Retain original selector. This route matches by name and may insert another rule; no qualified rename is offered. | No | SRC-CODE-20261030-001, SRC-CODE-20261030-003 |
| Condition identity | Error |  | Requested parent/type has multiple current children, or an absent update target would be guessed | Ask for unambiguous supported target; preserve unrelated duplicates and null ALL rows. Never delete or deduplicate as a convenience. | No | SRC-CODE-20261030-001, SRC-CODE-20261030-006 |
| New-rule condition identity | Error |  | Duplicate parent/type/operator/canonical-value identity, missing canonical reference evidence, or conflicting alias bindings | Distinct values in one condition family are permitted only beneath a new parent in this request. Bind each BU name or LE import identifier to its reviewed canonical ID and export label. This never broadens existing-rule update matching. | No inferred ID or alias | SRC-REVIEW-20261110-CONDITION-IDENTITY |
| Nested parent context | Error |  | Child-only package has no explicit matching parent row, or any dotted child name/method/priority disagrees with it | Include exactly one contextual parent copied from the fresh baseline with blank audit columns; preserve its business fields. Reuse an explicitly requested parent row without duplicating it. Reject contradictory context before writing a ZIP. | Exact contextual row only | SRC-REVIEW-20261110-CSV-PARENT |
| Nullable child sequence restoration | Error |  | Reverse design changes an originally null child entry sequence to an invented numeric default | Preserve explicit blank as null for RuleConditionEntrySequence only; qualify its forward and reverse persistence on an unambiguous unrestricted child. Never fill zero or one as a restoration default. | No inferred default | SRC-REVIEW-20261110-NULL-SEQUENCE |
| Source-unknown business field | Warning |  | An affected field has unresolved operation/value behavior and no eligible accepted validation choice | State exact field, gap and expected FSM failure surface. An explicit eligible candidate-bound application-validation choice may continue through active runtime; no blanket bypass or invented allowance. | Only the active governed choice | SRC-CODE-20261030-001 |
| Transient desired change | Error |  | Only a transient header changes while intended child effect is unproved | Do not report persisted success from header equality. Require source-qualified child mapping and fresh-export verification. | No inferred child synthesis | SRC-CODE-20261030-003, SRC-CODE-20261030-013, SRC-RESOLVER-20261102-001 |
| Reconciliation | Error |  | No fresh evidence proves requested state and unrelated-row preservation | Keep In Progress; compare exact requested persisted values, parent/child sets and residual state. Apply same restrictions to reverse updates. | No success inference | SRC-CODE-20261030-001, SRC-CODE-20261030-005, SRC-CODE-20261030-006 |
| End-date or physical delete | Error |  | No qualified task route exists for the requested lifecycle action | Report evidence unresolved for that operation. A separately available product deletion surface does not establish an FSM cleanup representation. | No invented delete or retirement | SRC-CODE-20261030-002, SRC-DEPENDENCY-20261102-005 |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PMDR.DESIGN | step | 50 | design_enforcement | passed->PMDR.HANDOFF;failed->PMDR.HANDLE_FAILURE | PMDR.DEFAULTS | stop | Only the selected task and requested fields; return missing evidence for affected unresolved behavior |

<!-- E2E-DISCOVERY:PMDR-AMOUNT-OWNER-20261104 -->
## Product clarification: amount-based authoring

Amount-based rule creation is unavailable through this task by UI, FSM import, service or REST. Do not author such rules or translate AMOUNT to PAYMENT_AMOUNT. Explain this limitation and stop before preparing an amount-based rule. Preserve all existing exported rows and ordinary field, reference, operator, ownership and lifecycle controls. Earlier source-only amount-authoring gaps are superseded by this product clarification for task scope; alias equivalence and global evaluator non-use are not asserted. Source: SRC-PRODUCT-LEAD-AMOUNT-20261104 (product clarification relayed by the developer, 4 November 2026).
