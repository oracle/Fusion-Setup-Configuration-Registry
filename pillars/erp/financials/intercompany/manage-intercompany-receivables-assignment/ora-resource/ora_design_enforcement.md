# Receivables Assignment Design Gates

Oracle 26D describes a mapping from an Intercompany type and Receivables BU to
the Receivables transaction type and memo line. Reversal credit-memo selection
applies to invoicing-enabled types. The standard choice relates the reversal
credit memo to its original invoice. Physical keys and enforcement remain
task-specific facts verified from assignment source; see
../references/assignment-source-evidence.md. The 2026-11-17 developer decision
delegates remaining native eligibility to Fusion import with disclosure.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Existing-definition decision | Resolve exact scope, operation and complete comparison |
| 2 | Reference applicability | Complete retained exact-identity lookups; record remaining delegated native eligibility as pending |
| 3 | Task readiness | All retained rules must pass and applicable native-check notices must be recorded and displayed; no failed retained check becomes a warning |
| 4 | Core handoff | Use Core's unchanged preview/approval once; no task-local submitter |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create/update | Error | resolve_icra_assignment | Ambiguous key, incomplete baseline, differing create collision or undocumented update behavior | Resolve explicit intent; skip only proven equivalent definitions | No silent upsert |
| References supplied | Error | resolve_icra_receivables_references | Failed/ambiguous retained identity or selected set lookup, conflicting known scope or missing pending-native disclosure | Resolve exact references and disclose remaining native eligibility; no additional adapter for explicitly delegated predicates | Separate owner workflow |
| Reversal option supplied | Error | resolve_icra_transaction_type | Invoicing applicability unverified | Establish task-specific applicability before preview | No automatic change to transaction type |
| Native package | Error | resolve_icra_package_contract | Wrong/incompatible package, missing complete baseline, unsupported explicit clear, key rename or unverified physical mapping | Use Supported Preparation Contract; native operation eligibility remains pending until import | No trial import or guessed headers |
| Delegated native checks | Error | | Missing applicable warning issues, absent business disclosure, false native-pass claim or altered Core preview | Record validation_deferred_to_import warnings and display each applicable notice before the unchanged Core preview; normal Core approval only | Correct disclosure before preview |
| Deletion or key rename | Error | | No declared operation contract | Stop without treating CSV omission as deletion | Separate supported route required |
| Create finds differing definition | Error | resolve_icra_assignment | Existing mapping differs from requested values | Show business differences and require explicit update intent | No automatic upsert |
| Update finds no definition | Error | resolve_icra_assignment | Complete target lookup proves assignment missing | Request explicit operation correction; never create as fallback | No automatic create |
| Equivalent definition | Error | resolve_icra_assignment | Requested values or comparison coverage incomplete | No-op requires proven identity and complete requested-definition equivalence | No approximate skip |
| Bulk preparation | Error | resolve_icra_package_contract | Conflicting rows, unrelated baseline rows or unsupported field mapping | Prepare only explicit scope after contracts pass; corrections require a new Core preflight and Task Hook validation | No silent subset |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_icra_assignment | Existing record or create collision check | Complete target export, exact type/BU identity, retained business values, freshness and coverage | ora_reference_lookups.md |
| resolve_icra_receivables_references | Assignment input | Exact AR name/set identities, verified negative name/scope and retained BU/set checks; pending native eligibility classified separately | ora_reference_lookups.md |
| resolve_icra_transaction_type | Type applicability | Exact code/ID, EnabledFlag and applicable AllowInvoicingFlag | ora_reference_lookups.md |
| resolve_icra_package_contract | Import | Exact members, ordered headers, XML name/type mapping and source provenance; native operation checks remain separate | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICRA_DESIGN | step | 50 | design_enforcement | success->ICRA_HANDOFF;failure->ICRA_ISSUES | ICRA_DEFAULTS | stop | Enforce supported assignment operation, references and native readiness without inferred authority |
