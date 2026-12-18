# Subledger Journal Entry Rule Sets: Design checks

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Compatibility | Check all affected assignments. |
| 2 | Preview | Return the scoped delta to the invoking workflow. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Header accounting date | Blocking | resolve_header_source | Required accounting date is missing or incompatible. | Verify the effective header assignment. Read the existing header child before changing its source. No direct child create or delete. | No |
| Line compatibility | Blocking | resolve_journal_line_rule | Line rule conflicts with the owning application, event scope or side. | Resolve the exact eligible line. Evaluate the intended debit and credit treatment. | No |
| Account assignment | Blocking | resolve_account_rule | Account rule conflicts with the target COA, segment or line. | Validate rule scope and source compatibility before assigning. | No |
| Reference attachment | Blocking | resolve_supporting_reference | Selected reference lacks compatible source or event assignment. | Use the exact verified definition. Resolve missing setup through its owning skill. | No |
| Existing definition | Blocking | find_journal_rule_set | Predefined definition would be overwritten or an omitted child would be removed. | Copy predefined rules for customization. Preserve unrelated children. Require an explicit removal delta. | No |
| Required header attributes | Blocking | resolve_header_attribute | Required header assignment is missing, duplicated or has the wrong level or datatype. | Verify the configured event-class requirements and the effective header state. A draft and an accounting-ready rule set are separate outcomes. | No |
| Accounting Date source | Blocking | resolve_header_source | For GL_DATE, SourceCode is XLA_NEXT_DAY, XLA_MPA_GL_DATE, XLA_LAST_DAY_NEXT_GL_PERIOD, XLA_GL_PERIOD_LAST_DAY, XLA_GL_PERIOD_FIRST_DAY, XLA_FISCAL_YEAR_LAST_DAY, XLA_FISCAL_YEAR_FIRST_DAY or XLA_FIRST_DAY_NEXT_GL_PERIOD. | Select an eligible date source from the configured event class. | No |
| Explicit description | Blocking | resolve_description_rule | The rule is disabled, out of application or context, or incompatible with the event or transaction COA. | Verify header or line eligibility and event source usage. | No |
| Journal line uniqueness and side | Blocking | resolve_journal_line_rule | Duplicate code/type/side, incompatible natural side, or more than one OFFSET or unverified split-transaction eligibility. | Apply the target's permitted side mapping. Verify ordinary debit/credit, gain/loss including eligible combined side, and offset independently. | No |
| Inherited line description | Blocking | resolve_journal_line_rule | InheritDescriptionFlag is true with an explicit description pair, or the line rule lacks compatible SAME_ENTRY or PRIOR_ENTRY business flow. | Choose inherited or explicit description. Clear the explicit pair when switching to inheritance. | No |
| Account combination and segment | Blocking | resolve_account_rule | ALL is paired with a segment-only output, a segment is invalid for the accounting COA, a required combination is missing for operational readiness, or one line has conflicting assignments for a segment. | Check exact account rule output mode, COA, event-source availability, segment and line side. Apply activation-specific requirements only to the relevant user-created lines. | No |
| Inherited account rule | Blocking | resolve_journal_line_rule | InheritAccountRuleFlag is true with any explicit account-rule key, or business-flow eligibility is unresolved. A non-inherited assignment lacks an explicit rule tuple. | Retain the intended segment and use only one valid branch. Respect existing prior-entry restrictions on explicit assignments. | No |
| Supporting reference uniqueness | Blocking | resolve_supporting_reference | Duplicate code/type under one line or proposed copy of a shared/read-only display reference. | Preserve only owned assignments and verify each source in the JERS event context. | No |
| Supporting reference capacity | Blocking | resolve_supporting_reference | Projected assignments exceed 30 balancing or 30 nonbalancing in any affected Fusion journal-line-rule scope. | Apply all proposed changes to the complete scoped assignments. Count each balance mode separately using the verified BalancingFlag. | No |
| Delete or restricted edit | Blocking | find_accounting_method_usage | Current ownership, lock, state or accounting-method usage is incompatible or unverified. | Read current JERS status and associated method assignments before destructive or usage-sensitive changes. Never write lifecycle flags to simulate a transition. | No |
| Rule-set inheritance or lifecycle action | Blocking | verify_jers_contract | No deployed and routed capability, or inheritance references self, cycles, multiple sources or incompatible rule-set scope. | Route only through a separately supported operation. Resolve both exact identities and prove the relevant chain before any inheritance change. | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_header_source | Header source changes | Exact eligible source | ora_reference_lookups.md |
| resolve_journal_line_rule | Line assignments | Exact line and eligible side | ora_reference_lookups.md |
| resolve_account_rule | Account assignments | Exact rule, COA and segment | ora_reference_lookups.md |
| resolve_supporting_reference | Reference assignments | Exact reference and event/source eligibility | ora_reference_lookups.md |
| find_journal_rule_set | Existing rule-set mutation | Current parent and complete affected children | ora_reference_lookups.md |
| resolve_header_attribute | Header requiredness or default verification | Attribute level, datatype, requiredness and event/child evidence | ora_reference_lookups.md |
| resolve_description_rule | Explicit description assignment | Eligible exact rule and applicable event sources | ora_reference_lookups.md |
| find_accounting_method_usage | Delete or usage-sensitive edit | Complete assignment usage and method COA | ora_reference_lookups.md |
| verify_jers_contract | Requested operation or model-only capability | Deployed metadata and selected workflow capability | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JERS.ENFORCE_DESIGN | step | 50 | design_enforcement | passed->JERS.HANDOFF_GATE;blocked->JERS.HANDLE_ERROR | JERS.APPLY_DEFAULTS | stop | Check business rules before preview |
