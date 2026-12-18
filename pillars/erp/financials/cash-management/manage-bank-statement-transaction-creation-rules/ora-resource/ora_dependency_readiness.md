# BSTC dependency readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Task and executor | Confirm exact rule task, environment and effective entitlements before routed export or candidate handoff |
| 2 | Requested references | Identify the intended existing legal entity, BU, transaction code and ledger only where the design uses them |
| 3 | Account resolution | Qualify physical segment positions and possible GL combination creation before approving account changes |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| bstc_legal_entity | Legal entity | Conditional | Create or explicitly changed LegalEntityIdentifier | Verify | Selected target environment; optional read-only evidence and source-reviewed FSM hook | find_legal_entity_by_identifier | Primary EO LegalEntityId is non-null | Provide intended existing legal entity identifier; no implicit owner creation | LegalEntityIdentifier |
| bstc_ledger | Ledger/COA | Conditional | Account segments supplied or changed | Verify | Selected target environment plus intended legal-entity context | find_ledger_by_name | Account segment resolution uses COA | Provide exact ledger and verify legal-entity association | LedgerName; verification context only |
| bstc_bu | Business unit | Conditional | BuName supplied or changed | Verify | Selected-build import lookup source-confirmed; target values and persistence require verification | resolve_business_unit | Import uses BuAltKeyByName with Name and tenant EnterpriseId | Do not invent tenant EnterpriseId or create a BU | BuName; internal BusinessUnitId only on match |
| bstc_code | Statement transaction code | Conditional | TrxCode supplied or changed | Verify | Selected-build import lookup source-confirmed; target values and persistence require verification | resolve_statement_transaction_code | Declared alternate key has TrxCode only; UI type filter is a separate concern | Qualify code and statement type compatibility | TrxCode; internal TrxCodeId only on match |
| bstc_account | Account combinations | Conditional | GlCashSegments or GlOffsetSegments supplied or changed | Verify | Fresh selected COA metadata, physical mapping and complete visible existing-account evidence | resolve_account_combination | Import can create missing combinations and does not guarantee complete error propagation | Require one existing enabled posting-allowed active non-summary match per exact account; stop missing or ambiguous matches. Disclose underlying creation risk. No account creation is authorized | Exact selected LedgerName/COA, physical segment mapping and current unique-existing-account evidence bound to the requested fields |
| bstc_subtype | External transaction subtype | Conditional | Nonblank subtype introduced, changed or cleared | Blocked for nonblank changes | Source confirms UI choice and optional scalar; import applicability remains unresolved | resolve_external_transaction_subtype | UI membership does not establish import validation | Preserve an existing blank subtype from a fresh baseline; do not introduce, clear or infer a subtype. Nonblank requests remain blocked | Fresh baseline proving blank subtype plus explicit preservation; otherwise stop the affected candidate |

## Candidate-specific prerequisite boundary

Apply prerequisite checks to the requested operation and fields. A Partial resolver is not a universal claim that unrelated updates are unsupported. Account changes require independently qualified existing accounts and the exact candidate's normal approval. Unrequested blank subtypes are preserved; nonblank subtype changes remain blocked. Never mark a prerequisite satisfied from this guidance alone: bind actual current evidence to its entity, field and resolver. Preserve task/package integrity, immutable preview, environment authorization, candidate-specific approval, single submission, diagnostics and fresh-export reconciliation. Sources: SRC-CODE-GL-BULK, SRC-CODE-AMIMPL, SRC-CODE-EO, SRC-CODE-EOIMPL, SRC-CODE-UIVO.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Exact applicable reference and its current context qualified | Only a selected supported read-only lookup; no prerequisite creation |
| Missing | Absent, ambiguous or unresolved reference | Stop affected behavior; do not invent a resolver |
| Source-confirmed import validation | Bounded EO domain or complete reviewed import contract | Only through approved Run Book/Data Loader import; not a preflight call |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BSTC-DEPENDENCIES | step | 20 | resolve_dependency | ready->BSTC-REFERENCE;missing->BSTC-ERROR | BSTC-INPUT | stop | Selected BSTC task;apply only rules relevant to the requested operation and fields |

## Release scope

Nonblank TrxnSubtypeCode create/update/clearing is excluded from this skill release by explicit developer scope approval. Preserve unrequested blank values. This is not a claim that Oracle Fusion globally lacks subtype support; do not permit an application-validation override for this excluded field. Source: SRC-BSTC-BLANK-SCOPE-V365 (explicit developer release-scope decision).
