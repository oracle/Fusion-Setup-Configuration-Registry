# BSTC design enforcement

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_CASHFLOW_MAPPING_RULE::AccountingFlag, CE_CASHFLOW_MAPPING_RULE::ActiveFlag, CE_CASHFLOW_MAPPING_RULE::BankTrxType, CE_CASHFLOW_MAPPING_RULE::BuName, CE_CASHFLOW_MAPPING_RULE::Description, CE_CASHFLOW_MAPPING_RULE::GlCashSegments, CE_CASHFLOW_MAPPING_RULE::GlOffsetSegments, CE_CASHFLOW_MAPPING_RULE::LedgerName, CE_CASHFLOW_MAPPING_RULE::LegalEntityIdentifier, CE_CASHFLOW_MAPPING_RULE::RuleName, CE_CASHFLOW_MAPPING_RULE::SearchField, CE_CASHFLOW_MAPPING_RULE::SearchStringTxt, CE_CASHFLOW_MAPPING_RULE::StmtTrxType, CE_CASHFLOW_MAPPING_RULE::TrxCode -->
<!-- fscr-update-fields: CE_CASHFLOW_MAPPING_RULE::AccountingFlag, CE_CASHFLOW_MAPPING_RULE::ActiveFlag, CE_CASHFLOW_MAPPING_RULE::BankTrxType, CE_CASHFLOW_MAPPING_RULE::BuName, CE_CASHFLOW_MAPPING_RULE::Description, CE_CASHFLOW_MAPPING_RULE::GlCashSegments, CE_CASHFLOW_MAPPING_RULE::GlOffsetSegments, CE_CASHFLOW_MAPPING_RULE::LedgerName, CE_CASHFLOW_MAPPING_RULE::LegalEntityIdentifier, CE_CASHFLOW_MAPPING_RULE::SearchField, CE_CASHFLOW_MAPPING_RULE::SearchStringTxt, CE_CASHFLOW_MAPPING_RULE::StmtTrxType, CE_CASHFLOW_MAPPING_RULE::TrxCode -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope and baseline | Resolve requested rule names and operation/field contracts |
| 2 | Business intent | Review resulting criteria, accounting/active flags, legal entity and account context |
| 3 | Candidate | Prepare exact package with preserved unrelated state; route immutable preview and approval through active Run Book/Data Loader |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Rule request | Error |  | Unknown or ambiguous RuleName, unsupported rename, or conflicting rows | Clarify exact intended business identity | No automatic identity change |
| Criteria changes | Error |  | Missing all criteria or an incomplete search pair | Supply complete source-supported criteria | Only explicit reviewed correction |
| Account segments supplied/changed | Error | resolve_account_combination | Account/COA contract or physical positions unqualified; possible GL combination creation undisclosed | Resolve exact account design and disclose the possible creation effect before candidate approval | No silent account or ledger substitution |
| Subtype requested | Error | resolve_external_transaction_subtype | Applicable subtype contract unresolved | Qualify this field and its value before use | No inferred code |
| Any candidate | Error |  | Missing exact environment/executor/effective privileges, stale baseline, unresolved applicable contract, or missing immutable approval | Use active Run Book/Data Loader, exact-package validation and candidate-bound approval | No bypass |
| After import | Error |  | Process success without fresh state reconciliation, or uncertain/partial persistence | Verify exact requested effect and unchanged unrelated values before completion | No automatic retry |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_account_combination | Account changes | Verify exact existing account using selected COA, physical mapping and complete current lookup evidence; do not invoke a create-capable validator as a read-only check | ora_reference_lookups.md |
| resolve_external_transaction_subtype | Nonblank subtype changes | Block the affected candidate; preserve unrequested blank subtype from a fresh baseline without inventing membership validation | ora_reference_lookups.md |

## Operation Boundaries

Create/update operation evidence is distinct from field qualification. Supported fields listed in the markers remain source-backed; unresolved fields remain visible and can only enter a supported governed application-validation choice when its hard controls permit it. A registry-readiness override does not invent missing values, qualify a resolver or authorize a mutation. The rule definition is separate from account assignment and the process that creates transactions; neither is performed implicitly.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BSTC-DESIGN | step | 50 | design_enforcement | accepted->BSTC-HANDOFF;blocked->BSTC-ERROR | BSTC-DEFAULTS | stop | Selected BSTC task;apply only rules relevant to the requested operation and fields |

## Selected-build reference resolution boundary

BuName, TrxCode and LegalEntityIdentifier have source-confirmed import-time mappings (SRC-CODE-AMIMPL, SRC-CODE-BU-EO, SRC-CODE-TRXCODE-EO, SRC-CODE-LE-EO, SRC-CODE-MIGRATOR-BINARY). The helper returns null or the first row; known ambiguity stops the candidate. A null result leaves the corresponding internal XML identifier unchanged and does not explicitly reject in this branch. Do not infer that a successful import applied the requested reference: verify the exact portable reference in fresh persisted-state evidence. No public lookup endpoint, new field mutability, implicit clearing, reference creation or deployed parity is asserted. The separate read-only existing-account GL preflight is Confirmed; its underlying mutating FSM import and the nonblank subtype route remain Partial. Apply the candidate-specific prerequisite boundary in ora_dependency_readiness.md: verify existing GL accounts independently; preserve unrequested blank subtype and block nonblank subtype changes. No unresolved field permits bypassing identity, integrity or approval controls.

## Release scope

Nonblank TrxnSubtypeCode create/update/clearing is excluded from this skill release by explicit developer scope approval. Preserve unrequested blank values. This is not a claim that Oracle Fusion globally lacks subtype support; do not permit an application-validation override for this excluded field. Source: SRC-BSTC-BLANK-SCOPE-V365 (explicit developer release-scope decision).
