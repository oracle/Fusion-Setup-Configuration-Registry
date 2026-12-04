# Intercompany Transaction Type Design Enforcement

Apply Organizations' operation-selection, full-comparison, readiness and
task-owned disclosure pattern using transaction-type evidence. Retained
preflight checks remain mandatory. A pending native check is neither a passed
check nor permission to bypass Fusion validation.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Operation and processing choices | Resolve read/create/update intent and standard/multitier flow; preserve omitted update fields |
| 2 | Existing-object decision | Compare exact keys and requested fields; skip identical objects, block accidental upsert and require explicit update choice |
| 3 | Reference and shape readiness | Complete applicable conversion, translation and deployed DFF checks against transaction-type metadata |
| 4 | Import readiness and disclosure | Require complete task/package evidence and native enforcement applicability; disclose pending checks in business language |
| 5 | Core handoff | Use the live Data Loader workflow's own unchanged preview and approval; read/identical outcomes submit nothing |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create requested | Error | resolve_existing_intercompany_transaction_type | Existing match is differing/unreconciled, comparison is incomplete or absence evidence is stale/filtered | Report differences and request update/new-code choice. A proven identical definition is a skip, never a create | No silent update |
| Update, enable or disable requested | Error | resolve_existing_intercompany_transaction_type | Exact existing record or complete current baseline is missing, keys changed, omitted fields were blanked or existing values conflict | Prepare only explicit changes against the verified current record; retain unchanged values and disclose pending native eligibility | Only with explicit operation and fresh Core approval |
| Supported processing choices | Error | resolve_intercompany_processing_decisions | Choice is missing, contradictory or silently defaulted | Explain invoicing/direct-GL and manual-approval consequences; retain user choice and existing omitted update settings | No silent change |
| Import package | Error | resolve_intercompany_fsm_import_contract | XML/CSV mismatch, unrelated data rows, unverified target applicability, audit/default requiredness or unsupported technical value | Resolve exact evidence before preview; a structural package check alone is insufficient | Only a separately reviewed source correction |
| Standard/multitier separation | Error | resolve_intercompany_processing_decisions | Flow is contradictory or its physical master-flag encoding is unverified | A multitier-enabled type is unavailable for standard flow. Validate the requested flow in the selected template; no inferred blank/N conversion, feature toggle or agreement creation | Correct intent/encoding before preview |
| Conversion type supplied | Error | resolve_intercompany_conversion_type | Reference is unresolved, ambiguous, conflicting or excluded by the declared conversion-type contract | Resolve the requested reference before preview; do not silently substitute a different type | Correct input and revalidate before preview |
| Supplied DFFs or translations | Error | resolve_intercompany_fsm_import_contract | Supplied optional fields lack applicable deployed metadata/language validation or use unsupported CSV columns | Complete the owning DFF/translation resolver; missing optional input is not a blocker | Correct supported fields and revalidate |
| Existing-record native restrictions | Error | | Update eligibility is claimed passed from a LOV, applicable native enforcement is unestablished, or pending-usage disclosure is missing | Follow Existing-Record Comparison and ora_error_handling.md; Oracle restricts changes based on existing transaction status. A known unmet restriction blocks execution | No bypass of native validation |
| End-user responses | Error | | Internal placeholders/resolver names/raw registry details are shown, a technical gap is presented as missing business input, or pending checks are falsely passed | Explain the business validation and next owner; keep diagnostic details internal and preserve the blocked state | Correct disclosure before handoff |
| Task-owned native-check disclosure | Error | | Applicable notices/warning issues are missing or the task rewrites Core's approval preview | Display notices once before Core preview; record the same issues under the existing Task Hook contract | No separate approval for notices |
| Delete, code rename or conversion-rate maintenance | Error | | No supported operation contract exists | Stop the affected operation; CSV omission does not delete and disable is not an automatic substitute | Separate declared route required |
| Submission | Error | | Missing active project/Run Book binding, identity, privileges, supported live action or Task Hook approval | Follow core.data-loader without a duplicate approval gate | No shortcut |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_intercompany_transaction_type_by_code | Before create/update and explicitly requested reads/verification | Complete identity and exposed comparison evidence | ora_reference_lookups.md |
| resolve_intercompany_fsm_import_contract | Every import | Member/header/schema and target-applicability evidence | ora_reference_lookups.md |
| resolve_intercompany_processing_decisions | Before flag mapping and design evaluation | Explicit supported business decisions | ora_reference_lookups.md |
| resolve_intercompany_conversion_type | Conversion type supplied | Verified conversion-type reference evidence | ora_reference_lookups.md |
| find_intercompany_transaction_type_by_name | Name-only existing selection | Unambiguous exact existing code/identity | ora_reference_lookups.md |
| find_intercompany_transaction_type_by_id | Existing ID supplied | Verified code/ID agreement | ora_reference_lookups.md |
| resolve_existing_intercompany_transaction_type | Existing match or update/comparison | Complete current definition, requested differences and operation decision | ora_reference_lookups.md |
| resolve_intercompany_flexfield_metadata | DFF context/segment supplied | Applicable deployed segment constraints and supplied-value validation | ora_reference_lookups.md |
| resolve_intercompany_translation_contract | Translation rows supplied | Supported languages and parent-qualified unique child keys | ora_reference_lookups.md |

## Import Readiness Record

| Required Record Field | Gate |
|---|---|
| Task, environment, release applicability and Run Book | Match the selected source, target and active Core task binding |
| CSV/XML contract and candidate scope | Enumerate original members, columns and relationship keys; retain all headers and only requested rows |
| Operation, code and business-field differences | Each code has an explicit create/update/identical-skip decision; no blind upsert or key rename |
| Input, retained and defaulted values | Trace every applicable prepared value to explicit input, supported default, verified target baseline or owning resolver; generated fields are not missing customer input |
| Optional-field evidence | Conversion, deployed DFF and translation checks apply only to supplied/changed fields; preserved update fields retain authoritative provenance |
| Native validation status | List applicable pending checks and task warning issues separately from completed FSCR checks; unestablished enforcement or known failed eligibility blocks live execution |
| Approval | Core owns the exact captured load, preview and approval. Material target/source/operation changes invalidate previous approval |
| No-op and reads | Return only supported observed facts or verified identical-object skip; no package submission or mutation approval request |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICT_DESIGN | step | 50 | design_enforcement | success->ICT_HANDOFF;failure->ICT_ISSUES | ICT_DEFAULTS | stop | Enforce explicit operation/flow, full comparison and conditional reference readiness; require pending-native-check disclosure before any Core import preview |

## Sources

- [Oracle 26D transaction types](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/intercompany-transaction-types.html): processing choices, update restrictions and standard/multitier separation.
- [Oracle 26D FSM update rules](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/key-information-about-setup-data-export-and-import-processes.html): imports can update existing records; create intent needs duplicate protection.
- [Organizations design/disclosure model](../../manage-intercompany-organizations/ora-resource/ora_design_enforcement.md): developer-selected parity pattern; transaction-specific restrictions and fields remain owned here.
